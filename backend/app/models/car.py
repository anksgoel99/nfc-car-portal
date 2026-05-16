from app.db.session import Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

class Car(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # Link to User
    car_number = Column(String, unique=True, index=True)  # Example: HR26DK8337
    model = Column(String, nullable=True)
    year = Column(Integer, nullable=True)
    created_at = Column(String, default=datetime.utcnow)
