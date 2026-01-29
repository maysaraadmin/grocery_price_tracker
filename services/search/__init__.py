"""
Search services module.
"""

try:
    from .async_search import AsyncSearchService
except ImportError as e:
    print(f"[SEARCH-INIT] AsyncSearchService import failed: {e}")
    AsyncSearchService = None

try:
    from .necessities_search import NecessitiesSearchService
except ImportError as e:
    print(f"[SEARCH-INIT] NecessitiesSearchService import failed: {e}")
    NecessitiesSearchService = None

__all__ = [
    'AsyncSearchService',
    'NecessitiesSearchService'
]
