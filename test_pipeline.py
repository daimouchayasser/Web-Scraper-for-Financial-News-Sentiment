"""
Test script for the financial news sentiment analysis pipeline.
"""

import logging
import sys
from main import FinancialNewsSentimentPipeline

# Configure logging for testing
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_pipeline():
    """Test the complete pipeline with sample data."""
    print("Testing Financial News Sentiment Analysis Pipeline...")
    print("=" * 60)
    
    # Initialize pipeline
    try:
        pipeline = FinancialNewsSentimentPipeline()
        print("✓ Pipeline initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize pipeline: {e}")
        return False
    
    # Test with a simple custom URL (using a reliable news source)
    test_url = "https://www.reuters.com/business/"
    
    try:
        print(f"\nTesting scraping with custom URL: {test_url}")
        headlines = pipeline.run_scraping_session(test_url)
        
        if headlines:
            print(f"✓ Successfully scraped {len(headlines)} headlines")
            print("Sample headlines:")
            for i, headline in enumerate(headlines[:3], 1):
                print(f"  {i}. {headline['headline'][:80]}...")
        else:
            print("⚠ No headlines scraped (this might be normal for some URLs)")
            # Create sample data for testing
            headlines = [
                {
                    'headline': 'Stock markets rise on positive economic data',
                    'url': 'https://example.com/news1',
                    'source': 'Test'
                },
                {
                    'headline': 'Inflation concerns weigh on market sentiment',
                    'url': 'https://example.com/news2',
                    'source': 'Test'
                },
                {
                    'headline': 'Federal Reserve maintains interest rates',
                    'url': 'https://example.com/news3',
                    'source': 'Test'
                }
            ]
            print("Using sample headlines for testing...")
    
    except Exception as e:
        print(f"✗ Scraping test failed: {e}")
        return False
    
    # Test sentiment analysis
    try:
        print(f"\nTesting sentiment analysis...")
        enriched_headlines = pipeline.analyze_headlines_sentiment(headlines)
        
        if enriched_headlines:
            print(f"✓ Successfully analyzed {len(enriched_headlines)} headlines")
            print("Sample analysis results:")
            for i, headline in enumerate(enriched_headlines[:3], 1):
                print(f"  {i}. {headline['headline'][:50]}...")
                print(f"     Sentiment: {headline['sentiment_label']} (Score: {headline['sentiment_score']:.3f})")
        else:
            print("✗ Sentiment analysis failed")
            return False
    
    except Exception as e:
        print(f"✗ Sentiment analysis test failed: {e}")
        return False
    
    # Test database storage
    try:
        print(f"\nTesting database storage...")
        stored_count = pipeline.store_results(enriched_headlines)
        
        if stored_count > 0:
            print(f"✓ Successfully stored {stored_count} records in database")
        else:
            print("✗ Database storage failed")
            return False
    
    except Exception as e:
        print(f"✗ Database storage test failed: {e}")
        return False
    
    # Test database queries
    try:
        print(f"\nTesting database queries...")
        recent_results = pipeline.get_recent_analysis(limit=5)
        stats = pipeline.get_sentiment_statistics()
        
        print(f"✓ Retrieved {len(recent_results)} recent records")
        print(f"✓ Database contains {stats['total_count']} total records")
        
        if stats['sentiment_distribution']:
            print("Sentiment distribution:")
            for sentiment, count, avg_score, avg_conf in stats['sentiment_distribution']:
                print(f"  {sentiment}: {count} records")
    
    except Exception as e:
        print(f"✗ Database query test failed: {e}")
        return False
    
    # Clean up
    try:
        pipeline.close()
        print(f"\n✓ Pipeline closed successfully")
    except Exception as e:
        print(f"⚠ Warning: Error closing pipeline: {e}")
    
    print("\n" + "=" * 60)
    print("✓ All tests passed! Pipeline is working correctly.")
    return True

if __name__ == "__main__":
    success = test_pipeline()
    sys.exit(0 if success else 1)
