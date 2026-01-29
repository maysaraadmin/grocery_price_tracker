"""
Application layer containing use cases and application logic.
"""

try:
    from .use_cases import (
        SearchPricesUseCase,
        SearchPricesRequest,
        SearchPricesResponse
    )
except ImportError as e:
    print(f"[APP-INIT] Use cases import failed: {e}")
    SearchPricesUseCase = None
    SearchPricesRequest = None
    SearchPricesResponse = None

try:
    from .commands import (
        SearchCommand,
        CompareCommand,
        DiscoverCommand
    )
except ImportError as e:
    print(f"[APP-INIT] Commands import failed: {e}")
    SearchCommand = None
    CompareCommand = None
    DiscoverCommand = None

try:
    from .queries import (
        PriceQuery,
        StoreQuery,
        ProductQuery
    )
except ImportError as e:
    print(f"[APP-INIT] Queries import failed: {e}")
    PriceQuery = None
    StoreQuery = None
    ProductQuery = None

__all__ = [
    # Use Cases
    'SearchPricesUseCase',
    'SearchPricesRequest',
    'SearchPricesResponse',
    
    # Commands
    'SearchCommand',
    'CompareCommand',
    'DiscoverCommand',
    
    # Queries
    'PriceQuery',
    'StoreQuery',
    'ProductQuery'
]
