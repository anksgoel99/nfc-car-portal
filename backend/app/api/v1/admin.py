from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.dependencies.auth import get_current_user
from app.core.logger import logger

router = APIRouter()

@router.get("/profile/{car_number}")
def get_profile_by_car_number(
    car_number: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user)
):
    logger.info(f"Admin requested profile lookup for car_number={car_number} by user_id={user_id}")

    user = db.query(User).filter(User.car_number == car_number.upper()).first()
    if not user:
        logger.warning(f"No user found for car_number={car_number}")
        raise HTTPException(status_code=404, detail="User with this car number not found")
    
    logger.info(f"Returning profile for user_id={user.id}, car_number={user.car_number}")
    return {
        "id": user.id,
        "phone": user.phone,
        "car_number": user.car_number
    }