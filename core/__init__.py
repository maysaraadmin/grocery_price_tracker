"""
Core module containing fundamental interfaces and exceptions.
"""

from .interfaces import (
    SearchServiceInterface,
    DataSourceInterface,
    MappingServiceInterface,
    PriceCollectorInterface,
    StoreDiscoveryInterface
)

from .exceptions import (
    GroceryPriceTrackerError,
    SearchError,
    DataSourceError,
    MappingError,
    ConfigurationError,
    ValidationError
)

__all__ = [
    # Interfaces
    'SearchServiceInterface',
    'DataSourceInterface', 
    'MappingServiceInterface',
    'PriceCollectorInterface',
    'StoreDiscoveryInterface',
    
    # Exceptions
    'GroceryPriceTrackerError',
    'SearchError',
    'DataSourceError',
    'MappingError',
    'ConfigurationError',
    'ValidationError'
]
