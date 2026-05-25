from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.db import SessionLocal
from app.database.models import SentimentHistory

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def stats(db: Session = Depends(get_db)):

    positive = db.query(SentimentHistory).filter(
        SentimentHistory.sentiment == "Positive"
    ).count()

    negative = db.query(SentimentHistory).filter(
        SentimentHistory.sentiment == "Negative"
    ).count()

    neutral = db.query(SentimentHistory).filter(
        SentimentHistory.sentiment == "Neutral"
    ).count()

    total = positive + negative + neutral

    return {
        "positive": positive,
        "negative": negative,
        "neutral": neutral,
        "total": total
    }