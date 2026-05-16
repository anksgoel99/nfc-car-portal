from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from pydantic import BaseModel
from app.core.logger import logger
import uuid

router = APIRouter()

# --- Request and Response Models ---

class VerifyPINRequest(BaseModel):
    car_number: str
    pin: str
    trust_device: bool = False

class VerifyPINResponse(BaseModel):
    success: bool
    trusted_token: str = None


# --- Endpoint 1: Verify PIN and Trust Device ---
@router.post("/verify-pin", response_model=VerifyPINResponse)
def verify_pin(data: VerifyPINRequest, db: Session = Depends(get_db)):
    logger.info(f"Verifying PIN for car_number={data.car_number}")
    
    user = db.query(User).filter(User.car_number == data.car_number.upper()).first()
    if not user:
        logger.warning(f"PIN verification failed: user not found for car_number={data.car_number}")
        raise HTTPException(status_code=404, detail="User not found")

    if user.pin != data.pin:
        logger.warning(f"Invalid PIN attempt for car_number={data.car_number}")
        raise HTTPException(status_code=403, detail="Invalid PIN")

    if data.trust_device:
        new_token = str(uuid.uuid4())
        logger.info(f"Trusted device token issued for car_number={data.car_number}: {new_token}")
        current_tokens = user.trusted_devices or []
        current_tokens.append(new_token)
        user.trusted_devices = current_tokens
        db.commit()
        return VerifyPINResponse(success=True, trusted_token=new_token)

    logger.info(f"PIN verified successfully for car_number={data.car_number}")
    return VerifyPINResponse(success=True)


# --- Endpoint 2: View Profile by Trusted Token ---
@router.get("/view")
def view_profile(
    car_number: str = Query(...),
    token: str = Query(None),
    db: Session = Depends(get_db)
):
    logger.info(f"Profile view requested for car_number={car_number}")

    user = db.query(User).filter(User.car_number == car_number.upper()).first()
    if not user:
        logger.warning(f"Profile access denied: user not found for car_number={car_number}")
        raise HTTPException(status_code=404, detail="User not found")

    if token and token in (user.trusted_devices or []):
        logger.info(f"Trusted token accepted for car_number={car_number}")
        return {
            "car_number": user.car_number,
            "phone": user.phone,
            # Add any other public car document/profile fields here
        }

    logger.warning(f"Access denied for car_number={car_number}: invalid or missing token")
    raise HTTPException(status_code=403, detail="Access Denied. PIN Required.")