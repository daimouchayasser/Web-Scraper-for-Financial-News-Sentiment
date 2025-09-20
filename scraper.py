"""
Web scraper for financial news with polite scraping features.
"""

import requests
import time
import random
import logging
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from config import (
    BLOOMBERG_BASE_URL, BLOOMBERG_MARKETS_URL, REQUEST_DELAY, 
    MAX_RETRIES, TIMEOUT, USER_AGENTS, HEADLINE_SELECTORS
)

logger = logging.getLogger(__name__)

class FinancialNewsScraper:
    """Web scraper for financial news with polite scraping features."""
    
    def __init__(self):
        """Initialize the scraper with user agent rotation."""
        self.session = requests.Session()
        self.ua = UserAgent()
        self.set_random_user_agent()
        self.setup_session()
    
    def set_random_user_agent(self):
        """Set a random user agent for the session."""
        try:
            user_agent = self.ua.random
        except:
            user_agent = random.choice(USER_AGENTS)
        
        self.session.headers.update({
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        logger.info(f"Using User-Agent: {user_agent}")
    
    def setup_session(self):
        """Setup session with additional configurations."""
        self.session.timeout = TIMEOUT
        
        # Add retry strategy
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        
        retry_strategy = Retry(
            total=MAX_RETRIES,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def make_request(self, url: str) -> Optional[requests.Response]:
        """Make a polite HTTP request with error handling."""
        try:
            logger.info(f"Making request to: {url}")
            response = self.session.get(url)
            response.raise_for_status()
            
            # Add delay between requests
            time.sleep(REQUEST_DELAY + random.uniform(0, 1))
            
            return response
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            return None
    
    def extract_headlines_from_page(self, html_content: str, base_url: str) -> List[Dict[str, str]]:
        """Extract headlines from HTML content."""
        soup = BeautifulSoup(html_content, 'html.parser')
        headlines = []
        
        for selector in HEADLINE_SELECTORS:
            elements = soup.select(selector)
            for element in elements:
                try:
                    # Extract headline text
                    headline_text = element.get_text(strip=True)
                    if not headline_text or len(headline_text) < 10:
                        continue
                    
                    # Extract URL if available
                    url = None
                    if element.name == 'a' and element.get('href'):
                        url = urljoin(base_url, element['href'])
                    elif element.find('a') and element.find('a').get('href'):
                        url = urljoin(base_url, element.find('a')['href'])
                    
                    # Avoid duplicates
                    if not any(h['headline'] == headline_text for h in headlines):
                        headlines.append({
                            'headline': headline_text,
                            'url': url,
                            'source': 'Bloomberg'
                        })
                        
                except Exception as e:
                    logger.warning(f"Error extracting headline: {e}")
                    continue
        
        logger.info(f"Extracted {len(headlines)} headlines")
        return headlines
    
    def scrape_bloomberg_markets(self) -> List[Dict[str, str]]:
        """Scrape headlines from Bloomberg Markets page."""
        logger.info("Starting Bloomberg Markets scraping...")
        
        # Try multiple Bloomberg pages for better coverage
        urls_to_scrape = [
            BLOOMBERG_MARKETS_URL,
            f"{BLOOMBERG_BASE_URL}/markets/stocks",
            f"{BLOOMBERG_BASE_URL}/markets/currencies",
            f"{BLOOMBERG_BASE_URL}/markets/commodities",
        ]
        
        all_headlines = []
        
        for url in urls_to_scrape:
            logger.info(f"Scraping: {url}")
            response = self.make_request(url)
            
            if response and response.status_code == 200:
                headlines = self.extract_headlines_from_page(response.text, url)
                all_headlines.extend(headlines)
                
                # Rotate user agent occasionally
                if random.random() < 0.3:  # 30% chance
                    self.set_random_user_agent()
            else:
                logger.warning(f"Failed to scrape {url}")
        
        # Remove duplicates based on headline text
        unique_headlines = []
        seen_headlines = set()
        
        for headline in all_headlines:
            headline_text = headline['headline'].lower().strip()
            if headline_text not in seen_headlines:
                seen_headlines.add(headline_text)
                unique_headlines.append(headline)
        
        logger.info(f"Total unique headlines collected: {len(unique_headlines)}")
        return unique_headlines
    
    def scrape_custom_url(self, url: str) -> List[Dict[str, str]]:
        """Scrape headlines from a custom URL."""
        logger.info(f"Scraping custom URL: {url}")
        
        response = self.make_request(url)
        if response and response.status_code == 200:
            return self.extract_headlines_from_page(response.text, url)
        else:
            logger.error(f"Failed to scrape {url}")
            return []
    
    def close(self):
        """Close the session."""
        self.session.close()
        logger.info("Scraper session closed")
