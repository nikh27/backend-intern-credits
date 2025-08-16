from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from . import models
from .schema import CreditChangeRequest, SchemaUpdateRequest
from .database import engine, get_db
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from .schedular import scheduler

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Credit Management API")

# Start the scheduler
@app.on_event("startup")
def start_scheduler():
    scheduler.start()

@app.get("/api/credits/{user_id}")
def get_user_credits(user_id: int, db: Session = Depends(get_db)):
    credit_entry = db.query(models.Credit).filter(models.Credit.user_id == user_id).first()
    
    if not credit_entry:
        raise HTTPException(status_code=404, detail="User credits not found")
    
    return {
        "user_id": credit_entry.user_id,
        "credits": credit_entry.credits,
        "last_update": credit_entry.last_update
    }


@app.post("/api/credits/{user_id}/add")
def add_credits(user_id: int, request: CreditChangeRequest, db: Session = Depends(get_db)):
    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    credit_entry = db.query(models.Credit).filter(models.Credit.user_id == user_id).first()
    if not credit_entry:
        raise HTTPException(status_code=404, detail="User credits not found")

    credit_entry.credits += request.amount
    db.commit()
    db.refresh(credit_entry)

    return {"message": f"{request.amount} credits added", "credits": credit_entry.credits}

@app.post("/api/credits/{user_id}/deduct")
def deduct_credits(user_id: int, request: CreditChangeRequest, db: Session = Depends(get_db)):
    if request.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    credit_entry = db.query(models.Credit).filter(models.Credit.user_id == user_id).first()
    if not credit_entry:
        raise HTTPException(status_code=404, detail="User credits not found")

    if credit_entry.credits < request.amount:
        raise HTTPException(status_code=400, detail="Insufficient credits")

    credit_entry.credits -= request.amount
    db.commit()
    db.refresh(credit_entry)

    return {"message": f"{request.amount} credits deducted", "credits": credit_entry.credits}


@app.patch("/api/credits/{user_id}/reset")
def reset_credits(user_id: int, db: Session = Depends(get_db)):
    credit_entry = db.query(models.Credit).filter(models.Credit.user_id == user_id).first()
    if not credit_entry:
        raise HTTPException(status_code=404, detail="User credits not found")

    credit_entry.credits = 0
    db.commit()
    db.refresh(credit_entry)

    return {"message": "Credits reset to zero", "credits": credit_entry.credits}


@app.post("/api/schema/update")
def update_schema(request: SchemaUpdateRequest, db: Session = Depends(get_db)):
    try:
        db.execute(text(request.sql))  # <-- wrap with text()
        db.commit()
        return {"message": "Schema updated successfully"}
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Schema update failed: {str(e)}")