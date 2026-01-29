"""
Custom exceptions for the Grocery Price Tracker.
"""

class GroceryPriceTrackerError(Exception):
    """Base exception for all grocery price tracker errors."""
    
    def __init__(self, message: str, error_code: str = None, details: dict = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
    
    def __str__(self):
        if self.error_code:
            return f"[{self.error_code}] {self.message}"
        return self.message

class SearchError(GroceryPriceTrackerError):
    """Exception raised when search operations fail."""
    
    def __init__(self, message: str, search_term: str = None, source: str = None, **kwargs):
        super().__init__(message, error_code="SEARCH_ERROR", **kwargs)
        self.search_term = search_term
        self.source = source

class DataSourceError(GroceryPriceTrackerError):
    """Exception raised when data source operations fail."""
    
    def __init__(self, message: str, source: str = None, url: str = None, **kwargs):
        super().__init__(message, error_code="DATA_SOURCE_ERROR", **kwargs)
        self.source = source
        self.url = url

class MappingError(GroceryPriceTrackerError):
    """Exception raised when mapping operations fail."""
    
    def __init__(self, message: str, map_type: str = None, **kwargs):
        super().__init__(message, error_code="MAPPING_ERROR", **kwargs)
        self.map_type = map_type

class ConfigurationError(GroceryPriceTrackerError):
    """Exception raised when configuration is invalid."""
    
    def __init__(self, message: str, config_key: str = None, **kwargs):
        super().__init__(message, error_code="CONFIG_ERROR", **kwargs)
        self.config_key = config_key

class ValidationError(GroceryPriceTrackerError):
    """Exception raised when data validation fails."""
    
    def __init__(self, message: str, field: str = None, value=None, **kwargs):
        super().__init__(message, error_code="VALIDATION_ERROR", **kwargs)
        self.field = field
        self.value = value

class NetworkError(GroceryPriceTrackerError):
    """Exception raised when network operations fail."""
    
    def __init__(self, message: str, url: str = None, status_code: int = None, **kwargs):
        super().__init__(message, error_code="NETWORK_ERROR", **kwargs)
        self.url = url
        self.status_code = status_code

class DatabaseError(GroceryPriceTrackerError):
    """Exception raised when database operations fail."""
    
    def __init__(self, message: str, query: str = None, table: str = None, **kwargs):
        super().__init__(message, error_code="DATABASE_ERROR", **kwargs)
        self.query = query
        self.table = table

class CacheError(GroceryPriceTrackerError):
    """Exception raised when cache operations fail."""
    
    def __init__(self, message: str, cache_key: str = None, operation: str = None, **kwargs):
        super().__init__(message, error_code="CACHE_ERROR", **kwargs)
        self.cache_key = cache_key
        self.operation = operation

class ScrapingError(GroceryPriceTrackerError):
    """Exception raised when web scraping operations fail."""
    
    def __init__(self, message: str, url: str = None, status_code: int = None, source: str = None, **kwargs):
        super().__init__(message, error_code="SCRAPING_ERROR", **kwargs)
        self.url = url
        self.status_code = status_code
        self.source = source

class RateLimitError(ScrapingError):
    """Exception raised when rate limiting is triggered."""
    
    def __init__(self, message: str = "Rate limit exceeded", retry_after: int = None, **kwargs):
        super().__init__(message, error_code="RATE_LIMIT_ERROR", **kwargs)
        self.retry_after = retry_after
