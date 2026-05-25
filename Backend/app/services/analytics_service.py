from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import Counter
import re

from app.database.models import Prediction
from app.core.logger import logger

class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_sentiment_distribution(self, start_date: datetime, end_date: datetime) -> Dict:
        """Get sentiment distribution for date range"""
        try:
            results = self.db.query(
                Prediction.sentiment,
                func.count(Prediction.id).label('count')
            ).filter(
                and_(
                    Prediction.created_at >= start_date,
                    Prediction.created_at <= end_date
                )
            ).group_by(Prediction.sentiment).all()
            
            distribution = {
                'positive': 0,
                'negative': 0,
                'neutral': 0,
                'total': 0
            }
            
            for sentiment, count in results:
                distribution[sentiment] = count
                distribution['total'] += count
            
            return distribution
            
        except Exception as e:
            logger.error(f"Failed to get distribution: {str(e)}")
            return {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0}
    
    def get_confidence_statistics(self, start_date: datetime, end_date: datetime) -> Dict:
        """Get confidence score statistics"""
        try:
            result = self.db.query(
                func.avg(Prediction.confidence).label('avg'),
                func.min(Prediction.confidence).label('min'),
                func.max(Prediction.confidence).label('max')
            ).filter(
                and_(
                    Prediction.created_at >= start_date,
                    Prediction.created_at <= end_date
                )
            ).first()
            
            return {
                'avg_confidence': float(result.avg) if result.avg else 0,
                'min_confidence': float(result.min) if result.min else 0,
                'max_confidence': float(result.max) if result.max else 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get confidence stats: {str(e)}")
            return {'avg_confidence': 0, 'min_confidence': 0, 'max_confidence': 0}
    
    def get_daily_trends(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get daily sentiment trends"""
        try:
            # Get results grouped by date and sentiment
            results = self.db.query(
                func.date(Prediction.created_at).label('date'),
                Prediction.sentiment,
                func.count(Prediction.id).label('count')
            ).filter(
                and_(
                    Prediction.created_at >= start_date,
                    Prediction.created_at <= end_date
                )
            ).group_by(
                func.date(Prediction.created_at),
                Prediction.sentiment
            ).order_by('date').all()
            
            # Organize by date
            trends_dict = {}
            for date, sentiment, count in results:
                if date not in trends_dict:
                    trends_dict[date] = {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0}
                trends_dict[date][sentiment] = count
                trends_dict[date]['total'] += count
            
            # Convert to list
            trends = [
                {
                    'date': date,
                    'positive': data['positive'],
                    'negative': data['negative'],
                    'neutral': data['neutral'],
                    'total': data['total']
                }
                for date, data in sorted(trends_dict.items())
            ]
            
            return trends
            
        except Exception as e:
            logger.error(f"Failed to get daily trends: {str(e)}")
            return []
    
    def get_top_keywords(self, limit: int = 20) -> Dict[str, int]:
        """Extract top keywords from predictions"""
        try:
            # Get recent predictions
            predictions = self.db.query(Prediction.text).order_by(
                Prediction.created_at.desc()
            ).limit(500).all()
            
            # Simple keyword extraction
            words = []
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                         'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being'}
            
            for (text,) in predictions:
                # Clean and split
                cleaned = re.sub(r'[^a-zA-Z\s]', '', text.lower())
                tokens = cleaned.split()
                
                # Filter stopwords and short words
                words.extend([w for w in tokens if w not in stop_words and len(w) > 2])
            
            # Count frequencies
            word_counts = Counter(words)
            
            # Return top keywords
            return dict(word_counts.most_common(limit))
            
        except Exception as e:
            logger.error(f"Failed to get top keywords: {str(e)}")
            return {}
    
    def get_summary_stats(self) -> Dict:
        """Get quick summary statistics"""
        try:
            total = self.db.query(func.count(Prediction.id)).scalar()
            avg_confidence = self.db.query(func.avg(Prediction.confidence)).scalar()
            avg_response_time = self.db.query(func.avg(Prediction.response_time_ms)).scalar()
            
            # Last 7 days count
            week_ago = datetime.now() - timedelta(days=7)
            last_week_count = self.db.query(func.count(Prediction.id)).filter(
                Prediction.created_at >= week_ago
            ).scalar()
            
            return {
                'total_predictions': total or 0,
                'avg_confidence': float(avg_confidence) if avg_confidence else 0,
                'avg_response_time_ms': float(avg_response_time) if avg_response_time else 0,
                'predictions_last_7_days': last_week_count or 0
            }
            
        except Exception as e:
            logger.error(f"Failed to get summary stats: {str(e)}")
            return {
                'total_predictions': 0,
                'avg_confidence': 0,
                'avg_response_time_ms': 0,
                'predictions_last_7_days': 0
            }