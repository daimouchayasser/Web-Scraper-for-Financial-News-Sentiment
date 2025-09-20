"""
Sentiment analysis using Hugging Face transformers.
"""

import logging
from typing import List, Dict, Any, Tuple
import torch
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from config import SENTIMENT_MODEL

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """Sentiment analysis using pre-trained models from Hugging Face."""
    
    def __init__(self, model_name: str = SENTIMENT_MODEL):
        """Initialize the sentiment analyzer with a pre-trained model."""
        self.model_name = model_name
        self.pipeline = None
        self.tokenizer = None
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load the pre-trained sentiment analysis model."""
        try:
            logger.info(f"Loading sentiment analysis model: {self.model_name}")
            
            # Check if CUDA is available
            device = 0 if torch.cuda.is_available() else -1
            logger.info(f"Using device: {'CUDA' if device == 0 else 'CPU'}")
            
            # Load the pipeline
            self.pipeline = pipeline(
                "sentiment-analysis",
                model=self.model_name,
                tokenizer=self.model_name,
                device=device,
                return_all_scores=True
            )
            
            logger.info("Sentiment analysis model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading sentiment analysis model: {e}")
            raise
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of a single text.
        
        Returns:
            Dict containing sentiment label, score, and confidence
        """
        try:
            if not text or len(text.strip()) < 3:
                return {
                    'sentiment_label': 'NEUTRAL',
                    'sentiment_score': 0.0,
                    'confidence': 0.0
                }
            
            # Truncate text if too long (most models have token limits)
            max_length = 512
            if len(text) > max_length:
                text = text[:max_length]
                logger.warning(f"Text truncated to {max_length} characters")
            
            # Get predictions
            results = self.pipeline(text)
            
            # Extract the best prediction
            if isinstance(results, list) and len(results) > 0:
                # Handle different model output formats
                if isinstance(results[0], list):
                    # Multiple scores format
                    best_result = max(results[0], key=lambda x: x['score'])
                else:
                    # Single result format
                    best_result = results[0]
                
                sentiment_label = best_result['label'].upper()
                confidence = best_result['score']
                
                # Convert to numerical score (-1 to 1)
                if 'NEGATIVE' in sentiment_label or 'NEG' in sentiment_label:
                    sentiment_score = -confidence
                elif 'POSITIVE' in sentiment_label or 'POS' in sentiment_label:
                    sentiment_score = confidence
                else:  # NEUTRAL
                    sentiment_score = 0.0
                
                return {
                    'sentiment_label': sentiment_label,
                    'sentiment_score': sentiment_score,
                    'confidence': confidence
                }
            else:
                logger.warning(f"No sentiment analysis results for text: {text[:50]}...")
                return {
                    'sentiment_label': 'NEUTRAL',
                    'sentiment_score': 0.0,
                    'confidence': 0.0
                }
                
        except Exception as e:
            logger.error(f"Error analyzing sentiment for text '{text[:50]}...': {e}")
            return {
                'sentiment_label': 'NEUTRAL',
                'sentiment_score': 0.0,
                'confidence': 0.0
            }
    
    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze sentiment for a batch of texts.
        
        Args:
            texts: List of text strings to analyze
            
        Returns:
            List of sentiment analysis results
        """
        logger.info(f"Analyzing sentiment for {len(texts)} texts")
        
        results = []
        for i, text in enumerate(texts):
            if i % 10 == 0:  # Log progress every 10 items
                logger.info(f"Processing item {i+1}/{len(texts)}")
            
            result = self.analyze_sentiment(text)
            results.append(result)
        
        logger.info("Batch sentiment analysis completed")
        return results
    
    def get_sentiment_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary statistics for a batch of sentiment analysis results.
        
        Args:
            results: List of sentiment analysis results
            
        Returns:
            Dictionary with summary statistics
        """
        if not results:
            return {}
        
        total_count = len(results)
        sentiment_counts = {}
        sentiment_scores = []
        confidence_scores = []
        
        for result in results:
            label = result['sentiment_label']
            sentiment_counts[label] = sentiment_counts.get(label, 0) + 1
            sentiment_scores.append(result['sentiment_score'])
            confidence_scores.append(result['confidence'])
        
        # Calculate averages
        avg_sentiment_score = sum(sentiment_scores) / len(sentiment_scores)
        avg_confidence = sum(confidence_scores) / len(confidence_scores)
        
        # Determine overall sentiment
        if avg_sentiment_score > 0.1:
            overall_sentiment = 'POSITIVE'
        elif avg_sentiment_score < -0.1:
            overall_sentiment = 'NEGATIVE'
        else:
            overall_sentiment = 'NEUTRAL'
        
        return {
            'total_count': total_count,
            'sentiment_distribution': sentiment_counts,
            'average_sentiment_score': avg_sentiment_score,
            'average_confidence': avg_confidence,
            'overall_sentiment': overall_sentiment,
            'positive_ratio': sentiment_counts.get('POSITIVE', 0) / total_count,
            'negative_ratio': sentiment_counts.get('NEGATIVE', 0) / total_count,
            'neutral_ratio': sentiment_counts.get('NEUTRAL', 0) / total_count
        }
