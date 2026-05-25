from sqlalchemy import Column, Integer, String, Float
from app.database.db import Base

class SentimentHistory(Base):
    __tablename__ = "sentiment_history"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(String)
    sentiment = Column(String)
    confidence = Column(Float)