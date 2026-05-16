from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.logger import logger

router = APIRouter()

@router.get("/{code}")
def activate(code: str):
    logger.info(f"QR scan initiated for code: {code}")
    return {"message": f"Activate profile for QR code: {code}"}

@router.post("/")
def complete_activation(data: UserCreate, db: Session = Depends(get_db)):
    logger.info(f"Received user activation for car_number={data.car_number}, phone={data.phone}")
    
    existing_user = db.query(User).filter(User.car_number == data.car_number.upper()).first()
    if existing_user:
        logger.warning(f"Duplicate activation attempt: car_number={data.car_number}")
        raise HTTPException(status_code=400, detail="User with this car number already exists")

    user = User(
        name=data.name,
        phone=data.phone,
        car_number=data.car_number.upper(),
        pin=data.pin
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    logger.info(f"User created successfully: id={user.id}, car_number={user.car_number}")
    return {"message": "User profile created successfully", "user_id": user.id}

