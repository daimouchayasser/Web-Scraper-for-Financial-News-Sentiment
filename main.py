"""
Main application for financial news sentiment analysis.
Orchestrates web scraping, sentiment analysis, and database storage.
"""

import logging
import argparse
import sys
from datetime import datetime
from typing import List, Dict, Any

from scraper import FinancialNewsScraper
from sentiment_analyzer import SentimentAnalyzer
from database import NewsDatabase
from config import DATABASE_PATH

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('financial_news_scraper.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class FinancialNewsSentimentPipeline:
    """Main pipeline for financial news sentiment analysis."""
    
    def __init__(self):
        """Initialize the pipeline components."""
        self.scraper = FinancialNewsScraper()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.database = NewsDatabase()
        logger.info("Pipeline initialized successfully")
    
    def run_scraping_session(self, custom_url: str = None) -> List[Dict[str, str]]:
        """
        Run a scraping session to collect financial news headlines.
        
        Args:
            custom_url: Optional custom URL to scrape instead of default Bloomberg pages
            
        Returns:
            List of scraped headlines with metadata
        """
        logger.info("Starting scraping session...")
        
        try:
            if custom_url:
                headlines = self.scraper.scrape_custom_url(custom_url)
            else:
                headlines = self.scraper.scrape_bloomberg_markets()
            
            logger.info(f"Scraped {len(headlines)} headlines")
            return headlines
            
        except Exception as e:
            logger.error(f"Error during scraping: {e}")
            return []
    
    def analyze_headlines_sentiment(self, headlines: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Analyze sentiment for a list of headlines.
        
        Args:
            headlines: List of headline dictionaries
            
        Returns:
            List of headlines with sentiment analysis results
        """
        if not headlines:
            logger.warning("No headlines to analyze")
            return []
        
        logger.info(f"Analyzing sentiment for {len(headlines)} headlines...")
        
        # Extract headline texts
        headline_texts = [h['headline'] for h in headlines]
        
        # Analyze sentiment
        sentiment_results = self.sentiment_analyzer.analyze_batch(headline_texts)
        
        # Combine headlines with sentiment results
        enriched_headlines = []
        for headline, sentiment in zip(headlines, sentiment_results):
            enriched_headline = {
                **headline,
                'sentiment_label': sentiment['sentiment_label'],
                'sentiment_score': sentiment['sentiment_score'],
                'confidence': sentiment['confidence']
            }
            enriched_headlines.append(enriched_headline)
        
        # Log sentiment summary
        summary = self.sentiment_analyzer.get_sentiment_summary(sentiment_results)
        logger.info(f"Sentiment analysis summary: {summary}")
        
        return enriched_headlines
    
    def store_results(self, enriched_headlines: List[Dict[str, Any]]) -> int:
        """
        Store enriched headlines in the database.
        
        Args:
            enriched_headlines: List of headlines with sentiment analysis
            
        Returns:
            Number of records stored
        """
        if not enriched_headlines:
            logger.warning("No headlines to store")
            return 0
        
        logger.info(f"Storing {len(enriched_headlines)} headlines in database...")
        
        try:
            # Prepare data for batch insert
            data_to_insert = []
            for headline in enriched_headlines:
                data_to_insert.append((
                    headline['headline'],
                    headline.get('url', ''),
                    headline['sentiment_label'],
                    headline['sentiment_score'],
                    headline['confidence'],
                    headline.get('source', 'Bloomberg')
                ))
            
            # Insert batch
            stored_count = self.database.insert_batch_news_sentiment(data_to_insert)
            logger.info(f"Successfully stored {stored_count} headlines in database")
            
            return stored_count
            
        except Exception as e:
            logger.error(f"Error storing headlines: {e}")
            return 0
    
    def run_full_pipeline(self, custom_url: str = None) -> Dict[str, Any]:
        """
        Run the complete pipeline: scrape -> analyze -> store.
        
        Args:
            custom_url: Optional custom URL to scrape
            
        Returns:
            Dictionary with pipeline results and statistics
        """
        logger.info("Starting full pipeline execution...")
        start_time = datetime.now()
        
        try:
            # Step 1: Scrape headlines
            headlines = self.run_scraping_session(custom_url)
            if not headlines:
                logger.warning("No headlines scraped, ending pipeline")
                return {'error': 'No headlines scraped'}
            
            # Step 2: Analyze sentiment
            enriched_headlines = self.analyze_headlines_sentiment(headlines)
            if not enriched_headlines:
                logger.warning("No headlines analyzed, ending pipeline")
                return {'error': 'No headlines analyzed'}
            
            # Step 3: Store results
            stored_count = self.store_results(enriched_headlines)
            
            # Calculate execution time
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            # Get database statistics
            db_stats = self.database.get_sentiment_stats()
            
            results = {
                'scraped_count': len(headlines),
                'analyzed_count': len(enriched_headlines),
                'stored_count': stored_count,
                'execution_time_seconds': execution_time,
                'database_stats': db_stats,
                'timestamp': end_time.isoformat()
            }
            
            logger.info(f"Pipeline completed successfully: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            return {'error': str(e)}
    
    def get_recent_analysis(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent sentiment analysis results from database."""
        return self.database.get_recent_news(limit)
    
    def get_sentiment_statistics(self) -> Dict[str, Any]:
        """Get sentiment statistics from the database."""
        return self.database.get_sentiment_stats()
    
    def close(self):
        """Close all pipeline components."""
        self.scraper.close()
        self.database.close()
        logger.info("Pipeline closed")

def main():
    """Main function to run the application."""
    parser = argparse.ArgumentParser(description='Financial News Sentiment Analysis Pipeline')
    parser.add_argument('--url', type=str, help='Custom URL to scrape instead of Bloomberg')
    parser.add_argument('--limit', type=int, default=50, help='Limit for recent results display')
    parser.add_argument('--stats', action='store_true', help='Show database statistics')
    parser.add_argument('--recent', action='store_true', help='Show recent analysis results')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = FinancialNewsSentimentPipeline()
    
    try:
        if args.stats:
            # Show database statistics
            stats = pipeline.get_sentiment_statistics()
            print("\n=== Database Statistics ===")
            print(f"Total records: {stats['total_count']}")
            print(f"Recent records (1h): {stats['recent_count_1h']}")
            print("\nSentiment Distribution:")
            for sentiment, count, avg_score, avg_conf in stats['sentiment_distribution']:
                print(f"  {sentiment}: {count} records (avg score: {avg_score:.3f}, avg confidence: {avg_conf:.3f})")
        
        elif args.recent:
            # Show recent analysis results
            recent_results = pipeline.get_recent_analysis(args.limit)
            print(f"\n=== Recent Analysis Results (Last {args.limit}) ===")
            for i, result in enumerate(recent_results, 1):
                print(f"{i}. {result['headline'][:80]}...")
                print(f"   Sentiment: {result['sentiment_label']} (Score: {result['sentiment_score']:.3f}, Confidence: {result['confidence']:.3f})")
                print(f"   Source: {result['source']}, Time: {result['timestamp']}")
                print()
        
        else:
            # Run full pipeline
            print("Starting Financial News Sentiment Analysis Pipeline...")
            results = pipeline.run_full_pipeline(args.url)
            
            if 'error' in results:
                print(f"Pipeline failed: {results['error']}")
                sys.exit(1)
            
            print("\n=== Pipeline Results ===")
            print(f"Headlines scraped: {results['scraped_count']}")
            print(f"Headlines analyzed: {results['analyzed_count']}")
            print(f"Records stored: {results['stored_count']}")
            print(f"Execution time: {results['execution_time_seconds']:.2f} seconds")
            print(f"Database: {DATABASE_PATH}")
            
            # Show sentiment distribution
            if 'database_stats' in results and 'sentiment_distribution' in results['database_stats']:
                print("\nSentiment Distribution:")
                for sentiment, count, avg_score, avg_conf in results['database_stats']['sentiment_distribution']:
                    print(f"  {sentiment}: {count} records")
    
    except KeyboardInterrupt:
        print("\nPipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Application error: {e}")
        print(f"Application error: {e}")
        sys.exit(1)
    finally:
        pipeline.close()

if __name__ == "__main__":
    main()
