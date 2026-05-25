# app/services/sentiment_service.py

from typing import Dict, List, Optional
import re
import pickle
import numpy as np
from app.core.config import settings
from app.core.logger import logger

class TextPreprocessor:
    """Text preprocessing pipeline without NLTK dependencies"""
    
    def __init__(self):
        # Define custom stopwords list (common English stopwords)
        self.stop_words = {
            'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours',
            'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself', 'it', 'its', 'itself',
            'they', 'them', 'their', 'theirs', 'themselves', 'a', 'an', 'and', 'or', 'but', 'if',
            'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'without', 'after',
            'upon', 'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below',
            'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again',
            'further', 'then', 'once', 'here', 'there', 'all', 'any', 'both', 'each', 'few',
            'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same',
            'than', 'that', 'then', 'these', 'those', 'was', 'were', 'be', 'been', 'being', 'is',
            'am', 'are', 'do', 'does', 'did', 'doing', 'will', 'would', 'should', 'could', 'may',
            'might', 'must', 'has', 'have', 'having', 'very', 'just', 'don', 'dont', 'can', 'cannot'
        }
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)
        
        # Remove special characters and digits
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """Remove stop words using custom list"""
        return [token for token in tokens if token not in self.stop_words and len(token) > 2]
    
    def simple_stem(self, token: str) -> str:
        """Simple stemming without NLTK"""
        # Remove common suffixes
        suffixes = ['ing', 'ed', 'es', 's', 'ly', 'ment', 'tion', 'ness', 'ing', 'ed']
        for suffix in suffixes:
            if token.endswith(suffix) and len(token) > len(suffix) + 2:
                token = token[:-len(suffix)]
                break
        return token
    
    def preprocess(self, text: str) -> str:
        """Complete preprocessing pipeline"""
        try:
            if not text:
                return "empty"
            
            # Clean text
            cleaned = self.clean_text(text)
            
            if not cleaned:
                return "empty"
            
            # Tokenize (simple split)
            tokens = cleaned.split()
            
            # Remove stopwords
            tokens = self.remove_stopwords(tokens)
            
            if not tokens:
                return "empty"
            
            # Apply simple stemming
            tokens = [self.simple_stem(token) for token in tokens]
            
            # Join tokens
            processed = ' '.join(tokens)
            
            return processed if processed else "empty"
            
        except Exception as e:
            logger.error(f"Preprocessing error: {str(e)}")
            return text

class SentimentService:
    """Sentiment prediction service with rule-based fallback"""
    
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.model = None
        self.vectorizer = None
        self.label_encoder = None
        self.load_models()
    
    def load_models(self):
        """Load pre-trained models if they exist"""
        try:
            import os
            # Check if model files exist
            if os.path.exists(settings.MODEL_PATH) and os.path.exists(settings.VECTORIZER_PATH):
                with open(settings.MODEL_PATH, 'rb') as f:
                    self.model = pickle.load(f)
                
                with open(settings.VECTORIZER_PATH, 'rb') as f:
                    self.vectorizer = pickle.load(f)
                
                with open(settings.LABEL_ENCODER_PATH, 'rb') as f:
                    self.label_encoder = pickle.load(f)
                    
                logger.info("ML models loaded successfully")
            else:
                logger.warning("Model files not found. Using rule-based fallback.")
                self.model = None
                
        except Exception as e:
            logger.error(f"Failed to load models: {str(e)}")
            self.model = None
    
    def predict_rule_based(self, text: str) -> Dict[str, any]:
        """Enhanced rule-based sentiment analysis as fallback"""
        # Comprehensive word lists
        positive_words = [
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'best', 'love', 'awesome',
            'fantastic', 'perfect', 'brilliant', 'outstanding', 'superb', 'exceptional',
            'happy', 'pleased', 'satisfied', 'delighted', 'enjoy', 'recommend', 'beautiful',
            'beauty', 'nice', 'cool', 'impressive', 'perfect', 'excellent', 'fabulous'
        ]
        
        negative_words = [
            'bad', 'terrible', 'awful', 'worst', 'hate', 'poor', 'horrible', 'disappointing',
            'useless', 'waste', 'disgusting', 'pathetic', 'unhappy', 'dissatisfied', 
            'frustrated', 'annoying', 'problem', 'issue', 'worse', 'worst', 'sad', 'angry',
            'angry', 'annoying', 'badly', 'broken', 'failure', 'fail', 'defective'
        ]
        
        # Strong intensifiers
        intensifiers = ['very', 'really', 'extremely', 'absolutely', 'totally', 'completely']
        
        text_lower = text.lower()
        
        # Count occurrences
        positive_count = 0
        negative_count = 0
        
        # Check for positive words
        for word in positive_words:
            if word in text_lower:
                positive_count += 1
        
        # Check for negative words
        for word in negative_words:
            if word in text_lower:
                negative_count += 1
        
        # Apply intensifier boost
        for intensifier in intensifiers:
            if intensifier in text_lower:
                if positive_count > 0:
                    positive_count += 1
                if negative_count > 0:
                    negative_count += 1
        
        # Calculate confidence
        total_sentiment_words = positive_count + negative_count
        
        if positive_count > negative_count:
            sentiment = 'positive'
            if total_sentiment_words > 3:
                confidence = min(0.7 + (positive_count - negative_count) * 0.1, 0.95)
            elif total_sentiment_words > 0:
                confidence = 0.65
            else:
                confidence = 0.50
                
        elif negative_count > positive_count:
            sentiment = 'negative'
            if total_sentiment_words > 3:
                confidence = min(0.7 + (negative_count - positive_count) * 0.1, 0.95)
            elif total_sentiment_words > 0:
                confidence = 0.65
            else:
                confidence = 0.50
        else:
            sentiment = 'neutral'
            confidence = 0.55
        
        # Calculate probabilities
        if sentiment == 'positive':
            probabilities = {
                'positive': confidence,
                'neutral': (1 - confidence) * 0.6,
                'negative': (1 - confidence) * 0.4
            }
        elif sentiment == 'negative':
            probabilities = {
                'positive': (1 - confidence) * 0.4,
                'neutral': (1 - confidence) * 0.6,
                'negative': confidence
            }
        else:
            probabilities = {
                'positive': 0.25,
                'neutral': 0.50,
                'negative': 0.25
            }
        
        return {
            'sentiment': sentiment,
            'confidence': round(confidence, 3),
            'probabilities': probabilities
        }
    
    def predict(self, text: str) -> Dict[str, any]:
        """Predict sentiment using ML model or fallback"""
        try:
            # Validate input
            if not text or len(text.strip()) == 0:
                return self.predict_rule_based("empty text")
            
            # Preprocess text
            processed_text = self.preprocessor.preprocess(text)
            
            # If no model available, use rule-based
            if self.model is None or self.vectorizer is None:
                logger.debug("Using rule-based sentiment analysis")
                return self.predict_rule_based(text)
            
            try:
                # Vectorize text
                vectorized = self.vectorizer.transform([processed_text])
                
                # Make prediction
                prediction_proba = self.model.predict_proba(vectorized)[0]
                predicted_class = np.argmax(prediction_proba)
                confidence = float(np.max(prediction_proba))
                
                # Get sentiment label
                sentiment = self.label_encoder.inverse_transform([predicted_class])[0]
                
                # Create probabilities dictionary
                probabilities = {
                    label: float(prob) 
                    for label, prob in zip(self.label_encoder.classes_, prediction_proba)
                }
                
                # Apply confidence threshold for neutral
                if confidence < 0.6 and sentiment != 'neutral':
                    sentiment = 'neutral'
                    probabilities['neutral'] = max(probabilities.get('neutral', 0.5), 0.5)
                
                return {
                    'sentiment': sentiment,
                    'confidence': round(confidence, 3),
                    'probabilities': probabilities
                }
                
            except Exception as ml_error:
                logger.error(f"ML prediction error: {str(ml_error)}")
                return self.predict_rule_based(text)
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            return self.predict_rule_based(text)

# Simple wrapper for easy access
class SimpleSentimentService(SentimentService):
    """Simplified wrapper for backward compatibility"""
    pass