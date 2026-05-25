from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from typing import List, Optional, Tuple
from datetime import datetime

from app.database.models import Prediction
from app.database.schemas import PredictionCreate
from app.core.logger import logger

class HistoryService:
    def __init__(self, db: Session):
        self.db = db
    
    def save_prediction(self, text: str, sentiment: str, confidence: float, 
                       probabilities: dict, response_time_ms: float, user_id: Optional[int] = None):
        """Save prediction to database"""
        try:
            prediction = Prediction(
                text=text[:500],  # Truncate if too long
                sentiment=sentiment,
                confidence=confidence,
                probabilities=probabilities,
                response_time_ms=response_time_ms,
                user_id=user_id
            )
            
            self.db.add(prediction)
            self.db.commit()
            self.db.refresh(prediction)
            
            logger.info(f"Prediction saved: ID={prediction.id}, Sentiment={sentiment}")
            return prediction
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to save prediction: {str(e)}")
            raise
    
    def get_history(self, page: int = 1, per_page: int = 20, 
                   sentiment: Optional[str] = None,
                   start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None) -> Tuple[List[dict], int]:
        """Get paginated history with filters"""
        try:
            query = self.db.query(Prediction)
            
            # Apply filters
            if sentiment:
                query = query.filter(Prediction.sentiment == sentiment)
            
            if start_date:
                query = query.filter(Prediction.created_at >= start_date)
            
            if end_date:
                query = query.filter(Prediction.created_at <= end_date)
            
            # Get total count
            total = query.count()
            
            # Apply pagination and order
            offset = (page - 1) * per_page
            predictions = query.order_by(desc(Prediction.created_at))\
                              .offset(offset).limit(per_page).all()
            
            # Convert to dict
            items = [
                {
                    'id': p.id,
                    'text': p.text[:100] + "..." if len(p.text) > 100 else p.text,
                    'sentiment': p.sentiment,
                    'confidence': p.confidence,
                    'timestamp': p.created_at,
                    'user_id': p.user_id
                }
                for p in predictions
            ]
            
            return items, total
            
        except Exception as e:
            logger.error(f"Failed to fetch history: {str(e)}")
            raise
    
    def delete_prediction(self, prediction_id: int) -> bool:
        """Delete a prediction"""
        try:
            prediction = self.db.query(Prediction).filter(Prediction.id == prediction_id).first()
            if prediction:
                self.db.delete(prediction)
                self.db.commit()
                logger.info(f"Prediction deleted: ID={prediction_id}")
                return True
            return False
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete prediction: {str(e)}")
            raise