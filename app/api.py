from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Record, ErrorRecord

router = APIRouter()

@router.get("/")
def root():
    return {
        "message": "ETL Pipeline API is running"
    }

@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    loaded = db.query(Record).count()
    errors = db.query(ErrorRecord).count()

    return {
        "loaded_records": loaded,
        "error_records": errors
    }

@router.get("/records")
def get_records(db: Session = Depends(get_db)):

    records = db.query(Record).all()

    return [
        {
            "id": r.id,
            "name": r.name,
            "email": r.email,
            "updated_at": r.updated_at
        }
        for r in records
    ]

@router.get("/errors")
def get_errors(db: Session = Depends(get_db)):

    errors = db.query(ErrorRecord).all()

    return [
        {
            "id": e.id,
            "payload": e.payload,
            "reason": e.reason,
            "created_at": e.created_at
        }
        for e in errors
    ]