"""
Queries module for application layer.
"""

try:
    from .price_query import PriceQuery
except ImportError as e:
    print(f"[QUERIES-INIT] PriceQuery import failed: {e}")
    PriceQuery = None

# Placeholder classes for missing modules
class StoreQuery:
    """Placeholder StoreQuery class."""
    pass

class ProductQuery:
    """Placeholder ProductQuery class."""
    pass

__all__ = [
    'PriceQuery',
    'StoreQuery',
    'ProductQuery'
]
