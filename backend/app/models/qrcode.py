from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime
from app.db.session import Base
from datetime import datetime

class QRRecord(Base):
    __tablename__ = "qrrecords"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True)       # QR Code Number
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)   # Link to user
    is_activated = Column(Boolean, default=False)
    is_printed = Column(Boolean, default=False)
    activation_date = Column(DateTime, nullable=True)    # <-- New
    mobile_number = Column(String, nullable=True)        # <-- New
    car_id = Column(Integer, ForeignKey("cars.id"), nullable=True)  # <-- New
    created_at = Column(DateTime, default=datetime.utcnow)

      # 🔥 NEW fields
    activation_payment_status = Column(String, default="pending")  # 'pending' or 'paid'
    activation_payment_id = Column(String, nullable=True)