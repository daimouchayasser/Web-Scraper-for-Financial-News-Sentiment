"""
Configuration settings for the financial news sentiment scraper.
"""

import os
from typing import List

# Database configuration
DATABASE_PATH = "financial_news_sentiment.db"

# Scraping configuration
BLOOMBERG_BASE_URL = "https://www.bloomberg.com"
BLOOMBERG_MARKETS_URL = "https://www.bloomberg.com/markets"
REQUEST_DELAY = 2  # seconds between requests
MAX_RETRIES = 3
TIMEOUT = 30  # seconds

# User agents for rotation
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:89.0) Gecko/20100101 Firefox/89.0",
]

# Sentiment analysis model
SENTIMENT_MODEL = "finiteautomata/bertweet-base-sentiment-analysis"

# Database table schema
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS news_sentiment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    headline TEXT NOT NULL,
    url TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    sentiment_label TEXT NOT NULL,
    sentiment_score REAL NOT NULL,
    confidence REAL NOT NULL,
    source TEXT DEFAULT 'Bloomberg'
);
"""

# Headlines selectors for Bloomberg
HEADLINE_SELECTORS = [
    'h1[data-module="Headline"]',
    'h2[data-module="Headline"]',
    'h3[data-module="Headline"]',
    '.headline',
    '.story-package-module__headline',
    '.story-package-module__headline-link',
    'a[data-module="Headline"]',
    '.single-story-module__headline',
    '.single-story-module__headline-link'
]
