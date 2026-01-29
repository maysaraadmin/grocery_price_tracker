"""
Configuration settings for the Grocery Price Tracker.
"""

from dataclasses import dataclass
from typing import Dict, Any
import os
from pathlib import Path

@dataclass
class ScrapingConfig:
    """Configuration for web scraping settings."""
    
    # Numbeo URLs
    numbeo_dubai_url: str = "https://www.numbeo.com/food-prices/in/Dubai"
    numbeo_uae_url: str = "https://www.numbeo.com/food-prices/country_result.jsp?country=United+Arab+Emirates"
    
    # Rate limiting
    rate_limit_delay: float = 2.0
    rate_limit_retry_delay: float = 5.0
    rate_limit_jitter: float = 1.0
    
    # Timeouts
    request_timeout: int = 15
    connection_timeout: int = 10
    
    # Headers
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    accept_language: str = "en-US,en;q=0.9"
    accept_encoding: str = "gzip, deflate"
    
    # Retry settings
    max_retries: int = 3
    retry_backoff_factor: float = 2.0
    
    @classmethod
    def from_env(cls) -> 'ScrapingConfig':
        """Create configuration from environment variables."""
        return cls(
            numbeo_dubai_url=os.getenv('NUMBEO_DUBAI_URL', cls.numbeo_dubai_url),
            numbeo_uae_url=os.getenv('NUMBEO_UAE_URL', cls.numbeo_uae_url),
            rate_limit_delay=float(os.getenv('RATE_LIMIT_DELAY', cls.rate_limit_delay)),
            rate_limit_retry_delay=float(os.getenv('RATE_LIMIT_RETRY_DELAY', cls.rate_limit_retry_delay)),
            rate_limit_jitter=float(os.getenv('RATE_LIMIT_JITTER', cls.rate_limit_jitter)),
            request_timeout=int(os.getenv('REQUEST_TIMEOUT', cls.request_timeout)),
            connection_timeout=int(os.getenv('CONNECTION_TIMEOUT', cls.connection_timeout)),
            user_agent=os.getenv('USER_AGENT', cls.user_agent),
            accept_language=os.getenv('ACCEPT_LANGUAGE', cls.accept_language),
            accept_encoding=os.getenv('ACCEPT_ENCODING', cls.accept_encoding),
            max_retries=int(os.getenv('MAX_RETRIES', cls.max_retries)),
            retry_backoff_factor=float(os.getenv('RETRY_BACKOFF_FACTOR', cls.retry_backoff_factor)),
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            'numbeo_dubai_url': self.numbeo_dubai_url,
            'numbeo_uae_url': self.numbeo_uae_url,
            'rate_limit_delay': self.rate_limit_delay,
            'rate_limit_retry_delay': self.rate_limit_retry_delay,
            'rate_limit_jitter': self.rate_limit_jitter,
            'request_timeout': self.request_timeout,
            'connection_timeout': self.connection_timeout,
            'user_agent': self.user_agent,
            'accept_language': self.accept_language,
            'accept_encoding': self.accept_encoding,
            'max_retries': self.max_retries,
            'retry_backoff_factor': self.retry_backoff_factor,
        }

@dataclass
class AppConfig:
    """Main application configuration."""
    
    # Application settings
    app_name: str = "Grocery Price Tracker"
    app_version: str = "2.0"
    debug: bool = False
    
    # Database settings
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "grocery_price_tracker"
    db_user: str = "postgres"
    
    # GUI settings
    window_width: int = 1200
    window_height: int = 800
    window_title: str = "🛒 Grocery Price Tracker v2.0"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/grocery_tracker.log"
    
    @classmethod
    def from_env(cls) -> 'AppConfig':
        """Create configuration from environment variables."""
        return cls(
            debug=os.getenv('DEBUG', 'false').lower() == 'true',
            db_host=os.getenv('DB_HOST', cls.db_host),
            db_port=int(os.getenv('DB_PORT', cls.db_port)),
            db_name=os.getenv('DB_NAME', cls.db_name),
            db_user=os.getenv('DB_USER', cls.db_user),
            window_width=int(os.getenv('WINDOW_WIDTH', cls.window_width)),
            window_height=int(os.getenv('WINDOW_HEIGHT', cls.window_height)),
            log_level=os.getenv('LOG_LEVEL', cls.log_level),
            log_file=os.getenv('LOG_FILE', cls.log_file),
        )

# Global configuration instances
scraping_config = ScrapingConfig.from_env()
app_config = AppConfig.from_env()
