"""
Example usage of the Financial News Sentiment Analysis Pipeline.
This script demonstrates how to use the pipeline programmatically.
"""

import logging
from main import FinancialNewsSentimentPipeline

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def main():
    """Example usage of the pipeline."""
    print("Financial News Sentiment Analysis - Example Usage")
    print("=" * 60)
    
    # Initialize the pipeline
    pipeline = FinancialNewsSentimentPipeline()
    
    try:
        # Example 1: Run full pipeline with Bloomberg Markets
        print("\n1. Running full pipeline with Bloomberg Markets...")
        results = pipeline.run_full_pipeline()
        
        if 'error' in results:
            print(f"   Error: {results['error']}")
        else:
            print(f"   ✓ Scraped: {results['scraped_count']} headlines")
            print(f"   ✓ Analyzed: {results['analyzed_count']} headlines")
            print(f"   ✓ Stored: {results['stored_count']} records")
            print(f"   ✓ Execution time: {results['execution_time_seconds']:.2f} seconds")
        
        # Example 2: Get recent analysis results
        print("\n2. Getting recent analysis results...")
        recent_results = pipeline.get_recent_analysis(limit=10)
        print(f"   ✓ Retrieved {len(recent_results)} recent records")
        
        # Show sample results
        if recent_results:
            print("   Sample results:")
            for i, result in enumerate(recent_results[:3], 1):
                print(f"     {i}. {result['headline'][:60]}...")
                print(f"        Sentiment: {result['sentiment_label']} (Score: {result['sentiment_score']:.3f})")
        
        # Example 3: Get sentiment statistics
        print("\n3. Getting sentiment statistics...")
        stats = pipeline.get_sentiment_statistics()
        print(f"   ✓ Total records: {stats['total_count']}")
        print(f"   ✓ Recent records (1h): {stats['recent_count_1h']}")
        
        if stats['sentiment_distribution']:
            print("   Sentiment distribution:")
            for sentiment, count, avg_score, avg_conf in stats['sentiment_distribution']:
                print(f"     {sentiment}: {count} records (avg score: {avg_score:.3f})")
        
        # Example 4: Analyze custom headlines
        print("\n4. Analyzing custom headlines...")
        custom_headlines = [
            {
                'headline': 'Tech stocks surge on strong earnings reports',
                'url': 'https://example.com/tech-news',
                'source': 'Custom'
            },
            {
                'headline': 'Market volatility increases due to geopolitical tensions',
                'url': 'https://example.com/market-news',
                'source': 'Custom'
            }
        ]
        
        enriched_headlines = pipeline.analyze_headlines_sentiment(custom_headlines)
        print(f"   ✓ Analyzed {len(enriched_headlines)} custom headlines")
        
        for headline in enriched_headlines:
            print(f"     - {headline['headline']}")
            print(f"       Sentiment: {headline['sentiment_label']} (Score: {headline['sentiment_score']:.3f})")
        
        # Store the custom headlines
        stored_count = pipeline.store_results(enriched_headlines)
        print(f"   ✓ Stored {stored_count} custom headlines")
        
    except Exception as e:
        print(f"Error: {e}")
    
    finally:
        # Always close the pipeline
        pipeline.close()
        print("\n✓ Pipeline closed successfully")

if __name__ == "__main__":
    main()
