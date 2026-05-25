# app/api/routes/predict.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict

router = APIRouter()

class PredictionRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)

class PredictionResponse(BaseModel):
    text: str
    sentiment: str
    confidence: float
    probabilities: Dict[str, float]

@router.post("/", response_model=PredictionResponse)
async def predict_sentiment(request: PredictionRequest):
    """
    Predict sentiment from input text
    """
    # Simple rule-based sentiment for testing
    text_lower = request.text.lower()
    
    positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'best', 'love', 'awesome']
    negative_words = ['bad', 'terrible', 'awful', 'worst', 'hate', 'poor', 'horrible']
    
    positive_count = sum(word in text_lower for word in positive_words)
    negative_count = sum(word in text_lower for word in negative_words)
    
    if positive_count > negative_count:
        sentiment = "positive"
        confidence = 0.85
        probabilities = {"positive": 0.85, "neutral": 0.10, "negative": 0.05}
    elif negative_count > positive_count:
        sentiment = "negative"
        confidence = 0.85
        probabilities = {"positive": 0.05, "neutral": 0.10, "negative": 0.85}
    else:
        sentiment = "neutral"
        confidence = 0.70
        probabilities = {"positive": 0.20, "neutral": 0.70, "negative": 0.10}
    
    return PredictionResponse(
        text=request.text[:100],
        sentiment=sentiment,
        confidence=confidence,
        probabilities=probabilities
    )