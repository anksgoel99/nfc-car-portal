from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.notification import Notification
from app.dependencies.auth import get_current_user
from datetime import datetime

router = APIRouter()

# 🔹 Internal Helper Function: Create Notification
def create_notification(db: Session, user_id: int, title: str, message: str, type_: str = "info"):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=type_,
        is_read=False,
        created_at=datetime.utcnow()
    )
    db.add(notification)
    db.commit()

# 🔹 List Notifications for User
@router.get("/notifications")
def list_notifications(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    notifications = db.query(Notification).filter(
        Notification.user_id == user_id
    ).order_by(Notification.created_at.desc()).all()
    return notifications

# 🔹 Unread Count for Bell Icon 🔔
@router.get("/notifications/unread-count")
def unread_count(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    count = db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False
    ).count()
    return {"unread_count": count}

# 🔹 Mark a Notification as Read
@router.post("/notifications/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == user_id
    ).first()

    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    notification.is_read = True
    db.commit()

    return {"message": "Notification marked as read"}
