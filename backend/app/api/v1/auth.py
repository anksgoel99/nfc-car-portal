from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.auth import SendOTPRequest, VerifyOTPRequest, TokenResponse
from app.db.session import get_db
from app.models.user import User
from app.utils.jwt import create_access_token
from app.dependencies.auth import get_current_user
from app.core.logger import logger

router = APIRouter()
otp_store = {}  # In-memory store: phone -> otp

@router.post("/send-otp")
def send_otp(data: SendOTPRequest):
    otp = "1234"  # Replace with real OTP generator logic later
    otp_store[data.phone] = otp

    logger.info(f"OTP sent to phone={data.phone}: {otp}")
    return {"message": "OTP sent"}

@router.post("/verify-otp", response_model=TokenResponse)
def verify_otp(data: VerifyOTPRequest, db: Session = Depends(get_db)):
    logger.info(f"Verifying OTP for phone={data.phone}")

    if otp_store.get(data.phone) != data.otp:
        logger.warning(f"Invalid OTP attempt for phone={data.phone}")
        raise HTTPException(status_code=400, detail="Invalid OTP")

    # Check if user exists, create if not
    user = db.query(User).filter(User.phone == data.phone).first()
    if not user:
        user = User(phone=data.phone, is_active=True)
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"New user created via OTP: user_id={user.id}, phone={user.phone}")
    else:
        logger.info(f"Existing user authenticated: user_id={user.id}, phone={user.phone}")

    # Generate JWT token with user.id
    access_token = create_access_token(data={"sub": str(user.id)})
    logger.info(f"JWT token generated for user_id={user.id}")

    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me")
def get_my_profile(user_id: str = Depends(get_current_user)):
    logger.info(f"User /me profile accessed: user_id={user_id}")
    return {"message": f"Hello, user {user_id} 👋"}
