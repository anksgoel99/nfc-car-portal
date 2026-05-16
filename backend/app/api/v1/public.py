from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from starlette.responses import RedirectResponse
from app.db.session import get_db
from app.models.qrcode import QRRecord
from app.models.car import Car
from app.models.user import User
from app.models.document import UserDocument
from app.core.logger import logger  # 🔥 Your Logger
from app.dependencies.auth import get_current_user 
from datetime import datetime

router = APIRouter()

# 🔹 1. QR Code Scan and Dynamic Redirect API
@router.get("/q/{qr_number}")
def scan_qr_code(
    qr_number: str,
    db: Session = Depends(get_db)
):
    logger.info(f"QR Scan Request Received: qr_number={qr_number}")
    
    qr = db.query(QRRecord).filter(QRRecord.code == qr_number).first()

    if not qr:
        logger.warning(f"QR Code not found: qr_number={qr_number}")
        raise HTTPException(status_code=404, detail="QR Code not found")

    if not qr.is_activated:
        logger.info(f"QR Code not activated yet: qr_number={qr_number}")
        return RedirectResponse(url=f"https://yourdomain.com/activate-qr?qr={qr_number}")

    if qr.activation_date:
        days_since_activation = (datetime.utcnow() - qr.activation_date).days
        logger.info(f"QR Code Activation Days: {days_since_activation} days for qr_number={qr_number}")
        if days_since_activation > 365:
            logger.info(f"QR Code expired, redirecting to renewal: qr_number={qr_number}")
            return RedirectResponse(url=f"https://yourdomain.com/renew-qr?qr={qr_number}")

    logger.info(f"QR Code valid, redirecting to car profile: car_id={qr.car_id}")
    return RedirectResponse(url=f"https://yourdomain.com/car/{qr.car_id}")


# 🔹 2. Public Car Profile API
@router.get("/car/{car_id}")
def get_car_profile(
    car_id: int,
    db: Session = Depends(get_db)
):
    logger.info(f"Public Car Profile Request: car_id={car_id}")
    
    car = db.query(Car).filter(Car.id == car_id).first()

    if not car:
        logger.warning(f"Car not found: car_id={car_id}")
        raise HTTPException(status_code=404, detail="Car not found")

    documents = db.query(UserDocument).filter(UserDocument.user_id == car.user_id).all()

    document_list = [
        {
            "doc_type": doc.doc_type,
            "expiry_date": doc.expiry_date,
            "download_url": f"https://yourdomain.com/api/v1/document/{doc.id}"
        }
        for doc in documents
    ]

    logger.info(f"Car Profile Served: car_id={car.id}, total_documents={len(document_list)}")
    
    return {
        "car_number": car.car_number,
        "model": car.model,
        "year": car.year,
        "documents": document_list
    }
# 🔹 Secure Activation API (requires Bearer Token)
@router.post("/activate-qr")
def activate_qr(
    qr_number: str = Form(...),
    car_number: str = Form(...),
    model: str = Form(...),
    year: int = Form(...),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)  # <-- Authenticated user
):
    logger.info(f"QR Activation Request Received: qr_number={qr_number} by user_id={user_id}")

    qr = db.query(QRRecord).filter(QRRecord.code == qr_number).first()

    if not qr:
        logger.warning(f"QR Code not found for activation: qr_number={qr_number}")
        raise HTTPException(status_code=404, detail="QR Code not found")

    if qr.is_activated:
        logger.warning(f"QR Code already activated: qr_number={qr_number}")
        raise HTTPException(status_code=400, detail="QR Code already activated")

    # Create new Car record
    car = Car(
        user_id=user_id,  # Link Car to User
        car_number=car_number.upper(),
        model=model,
        year=year
    )
    db.add(car)
    db.commit()
    db.refresh(car)

    # Update QR Record
    user = db.query(User).filter(User.id == user_id).first()

    qr.car_id = car.id
    qr.mobile_number = user.phone
    qr.is_activated = True
    qr.activation_date = datetime.utcnow()

    db.commit()

    logger.info(f"QR Code Activated: qr_number={qr_number}, car_id={car.id}, user_id={user_id}")

    return {"message": "QR Code activated successfully!", "car_id": car.id}

# 🔹 Renew QR Code API
@router.post("/renew-qr")
def renew_qr(
    qr_number: str = Form(...),
    db: Session = Depends(get_db)
):
    logger.info(f"QR Renewal Request Received: qr_number={qr_number}")

    qr = db.query(QRRecord).filter(QRRecord.code == qr_number).first()

    if not qr:
        logger.warning(f"QR Code not found for renewal: qr_number={qr_number}")
        raise HTTPException(status_code=404, detail="QR Code not found")

    if not qr.is_activated:
        logger.warning(f"QR Code not activated yet, cannot renew: qr_number={qr_number}")
        raise HTTPException(status_code=400, detail="QR Code not activated yet")

    # Update activation_date to today
    qr.activation_date = datetime.utcnow()

    db.commit()

    logger.info(f"QR Code Renewed: qr_number={qr_number}")

    return {"message": "QR Code renewed successfully!"}
