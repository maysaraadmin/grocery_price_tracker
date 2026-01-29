"""
Abstract interfaces for the Grocery Price Tracker.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, AsyncGenerator
from dataclasses import dataclass

@dataclass
class SearchResult:
    """Represents a search result."""
    store: str
    item_name: str
    price: float
    currency: str
    timestamp: float
    url: str
    location: Optional[str] = None
    availability: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class StoreInfo:
    """Represents store information."""
    id: str
    name: str
    url: str
    location: Optional[str] = None
    phone: Optional[str] = None
    rating: Optional[float] = None
    coordinates: Optional[Dict[str, float]] = None
    features: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None

class SearchServiceInterface(ABC):
    """Abstract interface for search services."""
    
    @abstractmethod
    async def search_prices(self, item_name: str, **kwargs) -> List[SearchResult]:
        """Search for prices of an item."""
        pass
    
    @abstractmethod
    async def search_prices_batch(self, items: List[str], **kwargs) -> Dict[str, List[SearchResult]]:
        """Search for prices of multiple items."""
        pass
    
    @abstractmethod
    async def get_cheapest_price(self, item_name: str, **kwargs) -> Optional[SearchResult]:
        """Get the cheapest price for an item."""
        pass

class DataSourceInterface(ABC):
    """Abstract interface for data sources."""
    
    @abstractmethod
    async def fetch_data(self, endpoint: str, params: Dict[str, Any] = None) -> Any:
        """Fetch data from the source."""
        pass
    
    @abstractmethod
    async def extract_stores(self, data: Any) -> List[StoreInfo]:
        """Extract store information from data."""
        pass
    
    @abstractmethod
    async def extract_offers(self, data: Any) -> List[SearchResult]:
        """Extract offer information from data."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the data source is available."""
        pass

class MappingServiceInterface(ABC):
    """Abstract interface for mapping services."""
    
    @abstractmethod
    async def create_store_map(self, stores: List[StoreInfo], output_path: str, **kwargs) -> str:
        """Create a store location map."""
        pass
    
    @abstractmethod
    async def create_heatmap(self, stores: List[StoreInfo], output_path: str, **kwargs) -> str:
        """Create a store density heatmap."""
        pass
    
    @abstractmethod
    async def export_to_geojson(self, stores: List[StoreInfo], output_path: str, **kwargs) -> str:
        """Export stores to GeoJSON format."""
        pass

class PriceCollectorInterface(ABC):
    """Abstract interface for price collection."""
    
    @abstractmethod
    async def collect_prices(self, item_name: str, stores: List[str] = None, **kwargs) -> List[SearchResult]:
        """Collect prices for an item."""
        pass
    
    @abstractmethod
    async def collect_prices_async(self, items: List[str], **kwargs) -> Dict[str, List[SearchResult]]:
        """Collect prices for multiple items asynchronously."""
        pass
    
    @abstractmethod
    async def save_to_database(self, results: List[SearchResult], **kwargs) -> bool:
        """Save results to database."""
        pass

class StoreDiscoveryInterface(ABC):
    """Abstract interface for store discovery."""
    
    @abstractmethod
    async def discover_new_stores(self, sources: List[str] = None, **kwargs) -> List[StoreInfo]:
        """Discover new stores from data sources."""
        pass
    
    @abstractmethod
    async def validate_store(self, store: StoreInfo, **kwargs) -> bool:
        """Validate store information."""
        pass
    
    @abstractmethod
    async def get_store_suggestions(self, **kwargs) -> List[StoreInfo]:
        """Get store suggestions for addition."""
        pass

class CacheInterface(ABC):
    """Abstract interface for caching."""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        pass
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        """Set value in cache."""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        pass
    
    @abstractmethod
    async def clear(self) -> bool:
        """Clear all cache."""
        pass

class DatabaseInterface(ABC):
    """Abstract interface for database operations."""
    
    @abstractmethod
    async def connect(self) -> bool:
        """Connect to database."""
        pass
    
    @abstractmethod
    async def disconnect(self) -> bool:
        """Disconnect from database."""
        pass
    
    @abstractmethod
    async def execute_query(self, query: str, params: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute a database query."""
        pass
    
    @abstractmethod
    async def insert(self, table: str, data: Dict[str, Any]) -> bool:
        """Insert data into table."""
        pass
    
    @abstractmethod
    async def update(self, table: str, data: Dict[str, Any], where: Dict[str, Any]) -> bool:
        """Update data in table."""
        pass
    
    @abstractmethod
    async def delete(self, table: str, where: Dict[str, Any]) -> bool:
        """Delete data from table."""
        pass

class LoggerInterface(ABC):
    """Abstract interface for logging."""
    
    @abstractmethod
    def debug(self, message: str, **kwargs) -> None:
        """Log debug message."""
        pass
    
    @abstractmethod
    def info(self, message: str, **kwargs) -> None:
        """Log info message."""
        pass
    
    @abstractmethod
    def warning(self, message: str, **kwargs) -> None:
        """Log warning message."""
        pass
    
    @abstractmethod
    def error(self, message: str, **kwargs) -> None:
        """Log error message."""
        pass
    
    @abstractmethod
    def critical(self, message: str, **kwargs) -> None:
        """Log critical message."""
        pass

class ConfigInterface(ABC):
    """Abstract interface for configuration."""
    
    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any) -> bool:
        """Set configuration value."""
        pass
    
    @abstractmethod
    def reload(self) -> bool:
        """Reload configuration."""
        pass
    
    @abstractmethod
    def validate(self) -> bool:
        """Validate configuration."""
        pass
