"""
Database operations for storing financial news sentiment data.
"""

import sqlite3
import logging
from typing import List, Dict, Any
from datetime import datetime
from config import DATABASE_PATH, CREATE_TABLE_SQL

logger = logging.getLogger(__name__)

class NewsDatabase:
    """Handles all database operations for news sentiment data."""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Create database and tables if they don't exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(CREATE_TABLE_SQL)
                conn.commit()
            logger.info(f"Database initialized at {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def insert_news_sentiment(self, headline: str, url: str, sentiment_label: str, 
                            sentiment_score: float, confidence: float, source: str = "Bloomberg") -> int:
        """Insert a single news sentiment record and return the inserted ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO news_sentiment 
                    (headline, url, sentiment_label, sentiment_score, confidence, source)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (headline, url, sentiment_label, sentiment_score, confidence, source))
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            logger.error(f"Error inserting news sentiment: {e}")
            raise
    
    def insert_batch_news_sentiment(self, news_data: List[Dict[str, Any]]) -> int:
        """Insert multiple news sentiment records in a batch."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.executemany("""
                    INSERT INTO news_sentiment 
                    (headline, url, sentiment_label, sentiment_score, confidence, source)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, news_data)
                conn.commit()
                return cursor.rowcount
        except sqlite3.Error as e:
            logger.error(f"Error inserting batch news sentiment: {e}")
            raise
    
    def get_recent_news(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve recent news sentiment records."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM news_sentiment 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (limit,))
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Error retrieving recent news: {e}")
            raise
    
    def get_sentiment_stats(self) -> Dict[str, Any]:
        """Get sentiment statistics from the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get total count
                cursor.execute("SELECT COUNT(*) FROM news_sentiment")
                total_count = cursor.fetchone()[0]
                
                # Get sentiment distribution
                cursor.execute("""
                    SELECT sentiment_label, COUNT(*) as count, 
                           AVG(sentiment_score) as avg_score,
                           AVG(confidence) as avg_confidence
                    FROM news_sentiment 
                    GROUP BY sentiment_label
                """)
                sentiment_dist = cursor.fetchall()
                
                # Get recent activity
                cursor.execute("""
                    SELECT COUNT(*) FROM news_sentiment 
                    WHERE timestamp >= datetime('now', '-1 hour')
                """)
                recent_count = cursor.fetchone()[0]
                
                return {
                    'total_count': total_count,
                    'sentiment_distribution': sentiment_dist,
                    'recent_count_1h': recent_count
                }
        except sqlite3.Error as e:
            logger.error(f"Error getting sentiment stats: {e}")
            raise
    
    def close(self):
        """Close database connection (if using persistent connection)."""
        pass  # Using context managers, so no explicit close needed
