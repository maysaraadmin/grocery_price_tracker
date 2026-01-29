"""
Application layer containing use cases and application logic.
"""

from .use_cases import (
    SearchPricesUseCase,
    ComparePricesUseCase,
    DiscoverStoresUseCase,
    GenerateShoppingListUseCase
)

from .commands import (
    SearchCommand,
    CompareCommand,
    DiscoverCommand
)

from .queries import (
    PriceQuery,
    StoreQuery,
    ProductQuery
)

__all__ = [
    # Use Cases
    'SearchPricesUseCase',
    'ComparePricesUseCase',
    'DiscoverStoresUseCase',
    'GenerateShoppingListUseCase',
    
    # Commands
    'SearchCommand',
    'CompareCommand',
    'DiscoverCommand',
    
    # Queries
    'PriceQuery',
    'StoreQuery',
    'ProductQuery'
]
