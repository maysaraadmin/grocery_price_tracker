"""
Search prices use case for finding product prices.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import asyncio

try:
    from core.interfaces import SearchServiceInterface, SearchResult
    from core.exceptions import SearchError, ValidationError
    from domain.entities.product import Product
except ImportError:
    # Fallback for when running standalone
    SearchServiceInterface = None
    SearchResult = None
    SearchError = None
    ValidationError = None
    Product = None

@dataclass
class SearchPricesRequest:
    """Request for searching prices."""
    item_name: str
    stores: Optional[List[str]] = None
    max_results: Optional[int] = None
    include_unavailable: bool = False
    sort_by_price: bool = True

@dataclass
class SearchPricesResponse:
    """Response from searching prices."""
    results: List[SearchResult]
    total_count: int
    search_time: float
    cheapest_price: Optional[SearchResult] = None
    most_expensive: Optional[SearchResult] = None
    price_range: Optional[Dict[str, float]] = None
    stores_searched: List[str] = None

class SearchPricesUseCase:
    """Use case for searching product prices."""
    
    def __init__(self, search_service: SearchServiceInterface):
        self.search_service = search_service
    
    async def execute(self, request: SearchPricesRequest) -> SearchPricesResponse:
        """Execute the search prices use case."""
        # Validate request
        if not request.item_name or not request.item_name.strip():
            raise ValidationError("Item name cannot be empty", field="item_name")
        
        import time
        start_time = time.time()
        
        try:
            # Search for prices
            results = await self.search_service.search_prices(request.item_name)
            
            # Filter by stores if specified
            if request.stores:
                results = [r for r in results if r.store in request.stores]
            
            # Filter unavailable items if requested
            if not request.include_unavailable:
                results = [r for r in results if r.availability != 'unavailable']
            
            # Limit results if specified
            if request.max_results:
                results = results[:request.max_results]
            
            # Sort by price if requested
            if request.sort_by_price:
                results.sort(key=lambda x: x.price)
            
            # Calculate statistics
            total_count = len(results)
            cheapest_price = results[0] if results else None
            most_expensive = results[-1] if results else None
            
            price_range = None
            if cheapest_price and most_expensive:
                price_range = {
                    'min': cheapest_price.price,
                    'max': most_expensive.price,
                    'difference': most_expensive.price - cheapest_price.price
                }
            
            stores_searched = list(set(r.store for r in results))
            
            search_time = time.time() - start_time
            
            return SearchPricesResponse(
                results=results,
                total_count=total_count,
                search_time=search_time,
                cheapest_price=cheapest_price,
                most_expensive=most_expensive,
                price_range=price_range,
                stores_searched=stores_searched
            )
            
        except SearchError:
            raise
        except Exception as e:
            raise SearchError(f"Failed to search prices: {str(e)}", search_term=request.item_name)
    
    async def search_multiple_items(self, item_names: List[str], **kwargs) -> Dict[str, SearchPricesResponse]:
        """Search for multiple items."""
        if not item_names:
            return {}
        
        # Create requests for each item
        requests = []
        for item_name in item_names:
            if item_name and item_name.strip():
                request = SearchPricesRequest(item_name=item_name.strip(), **kwargs)
                requests.append((item_name.strip(), request))
        
        # Execute searches concurrently
        tasks = []
        for item_name, request in requests:
            task = self.execute(request)
            tasks.append((item_name, task))
        
        # Collect results
        results = {}
        for item_name, task in tasks:
            try:
                response = await task
                results[item_name] = response
            except Exception as e:
                # Create error response
                results[item_name] = SearchPricesResponse(
                    results=[],
                    total_count=0,
                    search_time=0.0
                )
        
        return results
    
    async def get_price_trends(self, item_name: str, days: int = 30) -> Dict[str, Any]:
        """Get price trends for an item (placeholder implementation)."""
        # This would typically query historical price data
        # For now, return current price information
        request = SearchPricesRequest(item_name=item_name)
        response = await self.execute(request)
        
        return {
            'item_name': item_name,
            'current_prices': response.results,
            'price_range': response.price_range,
            'stores_count': len(response.stores_searched) if response.stores_searched else 0,
            'trend_period_days': days,
            'note': 'Historical trend analysis not implemented yet'
        }
    
    async def compare_stores(self, item_name: str, stores: List[str]) -> Dict[str, Any]:
        """Compare prices for an item across specific stores."""
        request = SearchPricesRequest(
            item_name=item_name,
            stores=stores,
            sort_by_price=True
        )
        
        response = await self.execute(request)
        
        # Group results by store
        store_prices = {}
        for result in response.results:
            if result.store not in store_prices:
                store_prices[result.store] = []
            store_prices[result.store].append(result)
        
        # Find best price per store
        best_prices = {}
        for store, prices in store_prices.items():
            if prices:
                best_prices[store] = min(prices, key=lambda x: x.price)
        
        return {
            'item_name': item_name,
            'stores_compared': stores,
            'best_prices': best_prices,
            'overall_cheapest': min(best_prices.values(), key=lambda x: x.price) if best_prices else None,
            'price_difference': None
        }
    
    async def search_by_category(self, category: str, limit: int = 50) -> Dict[str, Any]:
        """Search for items in a specific category."""
        # This would typically query products by category
        # For now, return category-based search results
        common_items = {
            'dairy': ['milk', 'cheese', 'yogurt', 'butter'],
            'vegetables': ['tomatoes', 'potatoes', 'onions', 'carrots'],
            'fruits': ['apples', 'bananas', 'oranges', 'grapes'],
            'meat': ['chicken', 'beef', 'lamb', 'fish'],
            'grains': ['rice', 'bread', 'pasta', 'flour']
        }
        
        items_to_search = common_items.get(category.lower(), [])
        if not items_to_search:
            return {'category': category, 'items': [], 'message': 'No items found for this category'}
        
        # Search for multiple items
        responses = await self.search_multiple_items(items_to_search, max_results=limit)
        
        return {
            'category': category,
            'items': responses,
            'total_items_found': len([r for r in responses.values() if r.results]),
            'search_time': sum(r.search_time for r in responses.values())
        }
