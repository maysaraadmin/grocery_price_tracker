"""
Queries module for application layer.
"""

from .price_query import PriceQuery
from .store_query import StoreQuery
from .product_query import ProductQuery

__all__ = [
    'PriceQuery',
    'StoreQuery',
    'ProductQuery'
]
