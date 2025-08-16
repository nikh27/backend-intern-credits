from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import sessionmaker
from sqlalchemy import func
from datetime import datetime
from .database import engine
from . import models

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def add_daily_credits():
    db = SessionLocal()
    try:
        db.query(models.Credit).update(
            {
                models.Credit.credits: models.Credit.credits + 5,
                models.Credit.last_update: func.now()
            }
        )
        db.commit()
        print(f"[{datetime.utcnow()}] Added 5 credits to all users")
    except Exception as e:
        db.rollback()
        print("Error adding daily credits:", e)
    finally:
        db.close()

scheduler = BackgroundScheduler(timezone="UTC")
scheduler.add_job(add_daily_credits, "cron", hour=0, minute=0)