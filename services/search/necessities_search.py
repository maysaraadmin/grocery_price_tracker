"""
Basic necessities search service.
"""

import json
import asyncio
from typing import Dict, Any, List

try:
    from core.interfaces import SearchResult
except ImportError:
    # Fallback for when running standalone
    SearchResult = None

try:
    from .async_search import AsyncSearchService
except ImportError:
    # Fallback for when running standalone
    AsyncSearchService = None

class NecessitiesSearchService:
    """Service for searching basic necessities."""
    
    def __init__(self, config_path: str = "basic_necessities_config.json"):
        self.config_path = config_path
        self.search_service = AsyncSearchService()
    
    async def search_all_necessities(self) -> Dict[str, List[SearchResult]]:
        """Search for all basic necessities."""
        
        # Load configuration
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
        except FileNotFoundError:
            print(f"Configuration file not found: {self.config_path}")
            return {}
        except json.JSONDecodeError as e:
            print(f"Error parsing configuration: {e}")
            return {}
        
        # Flatten all items
        all_items = []
        for category_name, items in config.items():
            for item in items:
                all_items.append({
                    'id': item['id'],
                    'name': item['name'],
                    'unit': item['unit'],
                    'category': item['category'],
                    'keywords': item['keywords'],
                    'category_name': category_name
                })
        
        # Search for all items
        results = {}
        
        async with self.search_service:
            for item in all_items:
                try:
                    # Try each keyword until we find results
                    item_results = []
                    for keyword in item['keywords']:
                        search_results = await self.search_service.search_prices(keyword)
                        if search_results:
                            item_results = search_results
                            break
                    
                    results[item['id']] = {
                        'name': item['name'],
                        'unit': item['unit'],
                        'category': item['category'],
                        'category_name': item['category_name'],
                        'results': item_results,
                        'success': len(item_results) > 0
                    }
                    
                except Exception as e:
                    print(f"Error searching for {item['name']}: {e}")
                    results[item['id']] = {
                        'name': item['name'],
                        'unit': item['unit'],
                        'category': item['category'],
                        'category_name': item['category_name'],
                        'results': [],
                        'success': False,
                        'error': str(e)
                    }
        
        return results
    
    async def generate_shopping_list(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate shopping list with cheapest options."""
        
        shopping_list = []
        
        for item_id, item_data in results.items():
            if item_data.get('success') and item_data['results']:
                cheapest = min(item_data['results'], key=lambda x: x.price)
                shopping_list.append({
                    'name': item_data['name'],
                    'unit': item_data['unit'],
                    'category': item_data['category'],
                    'store': cheapest.store,
                    'price': cheapest.price,
                    'currency': cheapest.currency
                })
        
        # Sort by category and price
        shopping_list.sort(key=lambda x: (x['category'], x['price']))
        
        return shopping_list
