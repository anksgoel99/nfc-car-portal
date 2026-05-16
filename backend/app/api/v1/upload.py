from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Literal, Optional
import os
from datetime import datetime
from app.db.session import get_db
from app.models.document import UserDocument
from app.dependencies.auth import get_current_user
from app.schemas.document import DocumentOut
from fastapi.responses import FileResponse
from app.core.logger import logger

router = APIRouter()

UPLOAD_DIR = "uploads/documents"

# 🔹 Upload document with type validation
@router.post("/upload-document")
async def upload_document(
    doc_type: Literal["RC", "PUC", "INSURANCE"] = Form(...),
    expiry_date: Optional[datetime] = Form(None),  # <-- New expiry_date field
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    logger.info(f"User {user_id} uploading document type={doc_type}")

    if file.content_type not in ["application/pdf", "image/jpeg", "image/png"]:
        logger.warning(f"Invalid file type: {file.content_type}")
        raise HTTPException(status_code=400, detail="Unsupported file type")

    # 🔥 Validation: PUC and INSURANCE must have expiry_date
    if doc_type in ["PUC", "INSURANCE"] and not expiry_date:
        logger.warning(f"Expiry date missing for {doc_type}")
        raise HTTPException(status_code=400, detail="Expiry date is required for PUC and Insurance")

    filename = f"{user_id}_{int(datetime.utcnow().timestamp())}_{file.filename}"
    user_upload_dir = os.path.join(UPLOAD_DIR, str(user_id))
    os.makedirs(user_upload_dir, exist_ok=True)
    file_path = os.path.join(user_upload_dir, filename)

    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        logger.info(f"File saved to {file_path}")
    except Exception as e:
        logger.error(f"File save error: {e}")
        raise HTTPException(status_code=500, detail="Failed to save file")

    # Delete old document of the same type if exists
    old_doc = db.query(UserDocument).filter(
        UserDocument.user_id == user_id,
        UserDocument.doc_type == doc_type
    ).first()
    if old_doc:
        if old_doc.file_path and os.path.exists(old_doc.file_path):
            os.remove(old_doc.file_path)
            logger.info(f"Deleted old file: {old_doc.file_path}")
        db.delete(old_doc)
        db.commit()
        logger.info(f"Deleted old document record for user_id={user_id}, doc_type={doc_type}")

    # Save new document
    doc = UserDocument(
        user_id=user_id,
        doc_type=doc_type,
        filename=file.filename,
        file_path=file_path,
        expiry_date=expiry_date
    )

    db.add(doc)
    db.commit()
    logger.info(f"Document record added to DB for user_id={user_id}, doc_type={doc_type}")

    return {"message": "Document uploaded successfully"}

# 🔹 List all uploaded documents for current user
@router.get("/documents", response_model=list[DocumentOut])
def list_documents(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    logger.info(f"Fetching documents for user_id={user_id}")
    documents = db.query(UserDocument).filter(UserDocument.user_id == user_id).all()
    return documents

# 🔹 Delete a document by ID
@router.delete("/document/{doc_id}")
def delete_document(
    doc_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    document = db.query(UserDocument).filter(
        UserDocument.id == doc_id,
        UserDocument.user_id == user_id
    ).first()

    if not document:
        logger.warning(f"Delete failed: Document {doc_id} not found for user {user_id}")
        raise HTTPException(status_code=404, detail="Document not found")

    if document.file_path and os.path.exists(document.file_path):
        os.remove(document.file_path)
        logger.info(f"Deleted file: {document.file_path}")
    else:
        logger.warning(f"File not found on disk: {document.file_path}")

    db.delete(document)
    db.commit()
    logger.info(f"Document {doc_id} deleted from DB for user {user_id}")

    return {"message": "Document deleted successfully"}

# 🔹 Download/view a document by ID
@router.get("/document/{doc_id}")
def get_document(
    doc_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    document = db.query(UserDocument).filter(
        UserDocument.id == doc_id,
        UserDocument.user_id == user_id
    ).first()

    if not document:
        logger.warning(f"Document {doc_id} not found for user {user_id}")
        raise HTTPException(status_code=404, detail="Document not found")

    if not os.path.exists(document.file_path):
        logger.error(f"File missing on disk: {document.file_path}")
        raise HTTPException(status_code=410, detail="File no longer exists on server")

    logger.info(f"Serving document {doc_id} for user {user_id}")
    return FileResponse(
        path=document.file_path,
        filename=document.filename,
        media_type="application/octet-stream"
    )

