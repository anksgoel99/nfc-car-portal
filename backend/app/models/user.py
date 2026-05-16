from app.db.session import Base
from sqlalchemy import Column, Integer, String, Boolean, JSON
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False) 
    phone = Column(String, unique=True, index=True)
    is_active = Column(Boolean, default=True)
    car_number = Column(String, unique=True, index=True)
    
    pin = Column(String(4), nullable=True)  # 4-digit PIN
    trusted_devices = Column(JSON, default=[])  # List of trusted device UUIDs
    documents = relationship("UserDocument", back_populates="user", cascade="all, delete")
