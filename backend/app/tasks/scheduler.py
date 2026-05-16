from apscheduler.schedulers.background import BackgroundScheduler
from app.tasks.reminders import send_reminders
from app.core.logger import logger

scheduler = BackgroundScheduler()

def start_scheduler():
    try:
        logger.info("Starting APScheduler...")
        # 🔹 Register Jobs
        scheduler.add_job(send_reminders, 'cron', hour=9)  # Daily at 9 AM UTC
        scheduler.start()
        logger.info("Scheduler started successfully.")
    except Exception as e:
        logger.error(f"Failed to start scheduler: {e}")
