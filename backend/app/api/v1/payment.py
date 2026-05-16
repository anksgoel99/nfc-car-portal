from fastapi import APIRouter, Depends, HTTPException, Form, Request
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.qrcode import QRRecord
from app.core.logger import logger
from app.dependencies.auth import get_current_user
from datetime import datetime

router = APIRouter()

# 🔹 1. Initiate Activation Payment
@router.post("/initiate-activation-payment")
def initiate_activation_payment(
    qr_number: str = Form(...),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)  # Secure: user must be logged in
):
    logger.info(f"Initiate Activation Payment requested for qr_number={qr_number}, user_id={user_id}")

    qr = db.query(QRRecord).filter(QRRecord.code == qr_number).first()

    if not qr:
        logger.warning(f"QR Code not found for payment initiation: qr_number={qr_number}")
        raise HTTPException(status_code=404, detail="QR Code not found")
    
    if qr.activation_payment_status == "paid":
        logger.warning(f"Activation payment already done for qr_number={qr_number}")
        raise HTTPException(status_code=400, detail="Payment already completed for this QR Code")

    # 🚀 Integrate Razorpay/Stripe payment creation here
    # Mock Payment Details (replace this with real payment gateway call)
    payment_id = "pay_mock123"  # This should come from real payment gateway
    payment_link = f"https://mockpaymentgateway.com/pay/{payment_id}"

    # Save payment_id temporarily
    qr.activation_payment_id = payment_id
    db.commit()

    logger.info(f"Payment link generated for qr_number={qr_number}, payment_id={payment_id}")

    return {"payment_link": payment_link}

# 🔹 2. Webhook to Confirm Payment (optional for real Razorpay/Stripe integration)
@router.post("/payment-webhook")
async def payment_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.json()
    
    # Example payload structure (this varies based on payment gateway)
    payment_id = payload.get("payment_id")
    qr_number = payload.get("qr_number")
    payment_status = payload.get("status")

    logger.info(f"Payment Webhook received: payment_id={payment_id}, qr_number={qr_number}, status={payment_status}")

    qr = db.query(QRRecord).filter(QRRecord.code == qr_number).first()

    if not qr:
        logger.warning(f"QR Code not found for webhook update: qr_number={qr_number}")
        raise HTTPException(status_code=404, detail="QR Code not found")

    # Validate Payment ID
    if qr.activation_payment_id != payment_id:
        logger.warning(f"Payment ID mismatch for qr_number={qr_number}")
        raise HTTPException(status_code=400, detail="Payment ID mismatch")

    if payment_status != "SUCCESS":
        logger.warning(f"Payment status not successful: status={payment_status}")
        raise HTTPException(status_code=400, detail="Payment not successful")

    # Update Payment Status
    qr.activation_payment_status = "paid"
    db.commit()

    logger.info(f"QR Code Payment Status Updated to PAID: qr_number={qr_number}")

    return {"message": "Payment verified successfully"}
