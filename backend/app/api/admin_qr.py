from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.qrcode import QRRecord  # <-- Use existing model
from datetime import datetime

router = APIRouter()

@router.get("/admin/qrcodes")
def list_qr_codes(
    db: Session = Depends(get_db)
):
    qr_codes = db.query(QRRecord).all()

    result = []
    for qr in qr_codes:
        result.append({
            "qr_number": qr.code,
            "printed": qr.is_printed,
            "activated": qr.is_activated,
            "activation_date": qr.activation_date,
            "mobile_number": qr.mobile_number,
            "created_at": qr.created_at
        })

    return result
