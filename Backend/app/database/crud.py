from sqlalchemy.orm import Session
from app.database import models

def create_history(db: Session, text: str, sentiment: str, confidence: float):
    history = models.SentimentHistory(
        text=text,
        sentiment=sentiment,
        confidence=confidence
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return history

def get_history(db: Session):
    return db.query(models.SentimentHistory).all()