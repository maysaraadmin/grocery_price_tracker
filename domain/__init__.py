"""
Domain module containing business entities and value objects.
"""

from .entities import (
    Product,
    Store,
    Price,
    Category
)

from .value_objects import (
    Money,
    Location,
    ContactInfo
)

from .events import (
    PriceUpdatedEvent,
    StoreDiscoveredEvent,
    ProductAddedEvent
)

__all__ = [
    # Entities
    'Product',
    'Store', 
    'Price',
    'Category',
    
    # Value Objects
    'Money',
    'Location',
    'ContactInfo',
    
    # Events
    'PriceUpdatedEvent',
    'StoreDiscoveredEvent',
    'ProductAddedEvent'
]
