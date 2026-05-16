from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
from app.db.session import Base

class ReminderLog(Base):
    __tablename__ = "reminder_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    document_id = Column(Integer, ForeignKey("user_documents.id"))
    doc_type = Column(String)
    phone = Column(String)
    reminder_date = Column(DateTime, default=datetime.utcnow)
    expiry_date = Column(DateTime)
    reminder_type = Column(String)  # "30_days", "7_days", "1_day"

    status = Column(String)  # "sent", "failed"
    message = Column(String)
