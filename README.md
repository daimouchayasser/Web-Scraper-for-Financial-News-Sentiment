# Financial News Sentiment Analysis Pipeline

A robust Python web scraper that extracts financial news headlines from Bloomberg Markets and analyzes their sentiment using Hugging Face's pre-trained models. The results are stored in a SQLite database with comprehensive sentiment analysis metrics.

## Features

- **Polite Web Scraping**: Implements delays, user-agent rotation, and retry mechanisms
- **Sentiment Analysis**: Uses Hugging Face's `finiteautomata/bertweet-base-sentiment-analysis` model
- **Database Storage**: SQLite database with sentiment scores, confidence levels, and timestamps
- **Batch Processing**: Efficient batch processing for both scraping and sentiment analysis
- **Comprehensive Logging**: Detailed logging for monitoring and debugging
- **Flexible Configuration**: Easy-to-modify configuration for different news sources

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Web-Scraper-for-Financial-News-Sentiment
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) For better performance with sentiment analysis, install PyTorch with CUDA support:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## Usage

### Basic Usage

Run the complete pipeline (scrape → analyze → store):
```bash
python main.py
```

### Advanced Usage

**Scrape a custom URL:**
```bash
python main.py --url "https://www.bloomberg.com/markets/stocks"
```

**View database statistics:**
```bash
python main.py --stats
```

**View recent analysis results:**
```bash
python main.py --recent --limit 20
```

### Programmatic Usage

```python
from main import FinancialNewsSentimentPipeline

# Initialize pipeline
pipeline = FinancialNewsSentimentPipeline()

# Run full pipeline
results = pipeline.run_full_pipeline()

# Get recent results
recent = pipeline.get_recent_analysis(limit=50)

# Get statistics
stats = pipeline.get_sentiment_statistics()

# Close pipeline
pipeline.close()
```

## Configuration

Modify `config.py` to customize:

- **Scraping settings**: URLs, delays, timeouts, retry counts
- **User agents**: List of user agents for rotation
- **Database settings**: Database path and table schema
- **Sentiment model**: Hugging Face model name
- **Headline selectors**: CSS selectors for different news sources

## Database Schema

The SQLite database contains a `news_sentiment` table with the following columns:

- `id`: Primary key (auto-increment)
- `headline`: News headline text
- `url`: Source URL (if available)
- `timestamp`: Analysis timestamp
- `sentiment_label`: Sentiment classification (POSITIVE/NEGATIVE/NEUTRAL)
- `sentiment_score`: Numerical sentiment score (-1 to 1)
- `confidence`: Model confidence (0 to 1)
- `source`: News source (default: Bloomberg)

## Architecture

```
main.py
├── scraper.py          # Web scraping with BeautifulSoup
├── sentiment_analyzer.py # Hugging Face sentiment analysis
├── database.py         # SQLite database operations
└── config.py          # Configuration settings
```

## Key Components

### 1. FinancialNewsScraper
- Handles web scraping with polite practices
- User-agent rotation and request delays
- Multiple CSS selectors for robust headline extraction
- Error handling and retry mechanisms

### 2. SentimentAnalyzer
- Integrates with Hugging Face transformers
- Batch processing for efficiency
- Handles different model output formats
- Provides sentiment summaries and statistics

### 3. NewsDatabase
- SQLite database operations
- Batch insert capabilities
- Query recent results and statistics
- Error handling and logging

### 4. FinancialNewsSentimentPipeline
- Orchestrates the complete pipeline
- Handles errors and logging
- Provides command-line interface
- Manages component lifecycle

## Logging

The application creates detailed logs in `financial_news_scraper.log` and outputs to console. Log levels include:

- **INFO**: General operation information
- **WARNING**: Non-critical issues
- **ERROR**: Critical errors that may affect functionality

## Error Handling

The pipeline includes comprehensive error handling:

- **Network errors**: Retry mechanisms with exponential backoff
- **Parsing errors**: Graceful handling of malformed HTML
- **Model errors**: Fallback to neutral sentiment on analysis failures
- **Database errors**: Transaction rollback and error logging

## Performance Considerations

- **Batch processing**: Processes multiple headlines efficiently
- **Memory management**: Handles large datasets without memory issues
- **GPU support**: Automatic CUDA detection for faster sentiment analysis
- **Polite scraping**: Respects website resources with delays

## Customization

### Adding New News Sources

1. Update `HEADLINE_SELECTORS` in `config.py`
2. Add new URLs to scrape in `scraper.py`
3. Modify `extract_headlines_from_page()` method if needed

### Using Different Sentiment Models

1. Change `SENTIMENT_MODEL` in `config.py`
2. Update `analyze_sentiment()` method in `sentiment_analyzer.py` if needed

### Database Modifications

1. Update `CREATE_TABLE_SQL` in `config.py`
2. Modify database methods in `database.py`
3. Run database migration if needed

## Troubleshooting

**Common Issues:**

1. **Import errors**: Ensure all dependencies are installed
2. **Model loading errors**: Check internet connection for model download
3. **Scraping failures**: Verify target websites are accessible
4. **Database errors**: Check file permissions for database creation

**Debug Mode:**
Set logging level to DEBUG in `main.py` for detailed debugging information.

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.
