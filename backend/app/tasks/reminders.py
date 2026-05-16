from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.document import UserDocument
from app.models.user import User
from app.models.reminder_log import ReminderLog
from app.api.v1.notifications import create_notification
from app.core.logger import logger
from datetime import datetime, timedelta

def send_sms(phone, message):
    print(f"Sending SMS to {phone}: {message}")
    # 🔥 Replace with actual SMS API integration here.

def send_reminders():
    logger.info("Starting reminder job...")
    db: Session = SessionLocal()

    today = datetime.utcnow().date()

    for days_before in [30, 7, 1]:
        reminder_date = today + timedelta(days=days_before)

        expiring_docs = db.query(UserDocument).filter(
            UserDocument.expiry_date == reminder_date
        ).all()

        for doc in expiring_docs:
            user = db.query(User).filter(User.id == doc.user_id).first()
            if not user:
                continue

            phone = user.phone
            message = f"Reminder: Your {doc.doc_type} is expiring on {doc.expiry_date.strftime('%d %b %Y')}. Please renew it to avoid penalty."

            try:
                send_sms(phone, message)

                # ✅ Create in-app notification
                create_notification(
                    db,
                    user_id=user.id,
                    title="Document Expiry Reminder",
                    message=message,
                    type_="reminder"
                )

                # ✅ Log success
                reminder_log = ReminderLog(
                    user_id=user.id,
                    document_id=doc.id,
                    doc_type=doc.doc_type,
                    phone=phone,
                    expiry_date=doc.expiry_date,
                    reminder_type=f"{days_before}_days",
                    status="sent",
                    message=message
                )
                logger.info(f"Reminder and notification sent to {phone} for {doc.doc_type} expiring on {doc.expiry_date}")

            except Exception as e:
                # ✅ Log failure
                reminder_log = ReminderLog(
                    user_id=user.id,
                    document_id=doc.id,
                    doc_type=doc.doc_type,
                    phone=phone,
                    expiry_date=doc.expiry_date,
                    reminder_type=f"{days_before}_days",
                    status="failed",
                    message=str(e)
                )
                logger.error(f"Failed to send reminder to {phone}: {str(e)}")

            db.add(reminder_log)

    db.commit()
    db.close()
    logger.info("Reminder job finished.")
