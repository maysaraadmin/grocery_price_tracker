"""
Base search service implementing common functionality.
"""

import asyncio
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Set
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import time

from ...core.interfaces import SearchServiceInterface, SearchResult
from ...core.exceptions import SearchError, ValidationError

@dataclass
class SearchConfig:
    """Configuration for search operations."""
    max_workers: int = 12
    timeout: int = 30
    retry_attempts: int = 3
    retry_delay: float = 1.0
    cache_ttl: int = 300  # 5 minutes
    enable_logging: bool = True
    max_results_per_store: int = 10

class BaseSearchService(SearchServiceInterface):
    """Base implementation of search service with common functionality."""
    
    def __init__(self, config: SearchConfig = None):
        self.config = config or SearchConfig()
        self.executor = ThreadPoolExecutor(max_workers=self.config.max_workers)
        self._cache = {}
        self._stats = {
            'total_searches': 0,
            'successful_searches': 0,
            'failed_searches': 0,
            'total_results': 0,
            'average_search_time': 0.0
        }
    
    @abstractmethod
    async def _search_single_store(self, store_id: str, store_config: Dict[str, Any], 
                                 item_name: str) -> List[SearchResult]:
        """Search a single store for an item. Must be implemented by subclasses."""
        pass
    
    @abstractmethod
    def _get_store_configs(self) -> Dict[str, Dict[str, Any]]:
        """Get store configurations. Must be implemented by subclasses."""
        pass
    
    async def search_prices(self, item_name: str, **kwargs) -> List[SearchResult]:
        """Search for prices of an item across all stores."""
        if not item_name or not item_name.strip():
            raise ValidationError("Item name cannot be empty", field="item_name", value=item_name)
        
        # Check cache first
        cache_key = f"search:{item_name.lower()}"
        cached_result = self._get_from_cache(cache_key)
        if cached_result:
            return cached_result
        
        start_time = time.time()
        self._stats['total_searches'] += 1
        
        try:
            store_configs = self._get_store_configs()
            tasks = []
            
            for store_id, store_config in store_configs.items():
                task = self._search_single_store_safe(store_id, store_config, item_name)
                tasks.append(task)
            
            # Run all searches concurrently
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            all_results = []
            for result in results:
                if isinstance(result, list) and result:
                    all_results.extend(result)
                elif isinstance(result, Exception):
                    if self.config.enable_logging:
                        print(f"Search error: {result}")
                    self._stats['failed_searches'] += 1
            
            # Sort by price
            all_results.sort(key=lambda x: x.price)
            
            # Limit results per store
            all_results = self._limit_results_per_store(all_results)
            
            # Update cache and stats
            self._set_cache(cache_key, all_results)
            self._stats['successful_searches'] += 1
            self._stats['total_results'] += len(all_results)
            
            # Update average search time
            search_time = time.time() - start_time
            self._update_average_search_time(search_time)
            
            if self.config.enable_logging:
                print(f"Search completed for '{item_name}': {len(all_results)} results in {search_time:.2f}s")
            
            return all_results
            
        except Exception as e:
            self._stats['failed_searches'] += 1
            raise SearchError(f"Search failed for '{item_name}': {str(e)}", 
                             search_term=item_name)
    
    async def search_prices_batch(self, items: List[str], **kwargs) -> Dict[str, List[SearchResult]]:
        """Search for prices of multiple items."""
        if not items:
            return {}
        
        # Validate items
        for item in items:
            if not item or not item.strip():
                raise ValidationError("Item name cannot be empty", field="item_name", value=item)
        
        # Remove duplicates
        unique_items = list(set(item.strip() for item in items if item.strip()))
        
        # Search all items concurrently
        tasks = []
        for item in unique_items:
            task = self.search_prices(item, **kwargs)
            tasks.append((item, task))
        
        results = {}
        for item, task in tasks:
            try:
                item_results = await task
                results[item] = item_results
            except Exception as e:
                if self.config.enable_logging:
                    print(f"Batch search failed for '{item}': {e}")
                results[item] = []
        
        return results
    
    async def get_cheapest_price(self, item_name: str, **kwargs) -> Optional[SearchResult]:
        """Get the cheapest price for an item."""
        results = await self.search_prices(item_name, **kwargs)
        return results[0] if results else None
    
    async def _search_single_store_safe(self, store_id: str, store_config: Dict[str, Any], 
                                       item_name: str) -> List[SearchResult]:
        """Safely search a single store with retry logic."""
        for attempt in range(self.config.retry_attempts):
            try:
                return await self._search_single_store(store_id, store_config, item_name)
            except Exception as e:
                if attempt == self.config.retry_attempts - 1:
                    raise SearchError(f"Failed to search {store_id} after {self.config.retry_attempts} attempts: {str(e)}",
                                     source=store_id)
                
                if self.config.enable_logging:
                    print(f"Retry {attempt + 1}/{self.config.retry_attempts} for {store_id}: {e}")
                
                await asyncio.sleep(self.config.retry_delay * (2 ** attempt))  # Exponential backoff
        
        return []
    
    def _limit_results_per_store(self, results: List[SearchResult]) -> List[SearchResult]:
        """Limit results per store."""
        store_counts = {}
        limited_results = []
        
        for result in results:
            store = result.store
            if store_counts.get(store, 0) < self.config.max_results_per_store:
                limited_results.append(result)
                store_counts[store] = store_counts.get(store, 0) + 1
        
        return limited_results
    
    def _get_from_cache(self, key: str) -> Optional[List[SearchResult]]:
        """Get results from cache."""
        if key in self._cache:
            cached_data, timestamp = self._cache[key]
            if time.time() - timestamp < self.config.cache_ttl:
                return cached_data
            else:
                del self._cache[key]
        return None
    
    def _set_cache(self, key: str, value: List[SearchResult]) -> None:
        """Set results in cache."""
        self._cache[key] = (value, time.time())
        
        # Limit cache size
        if len(self._cache) > 1000:
            # Remove oldest entries
            oldest_keys = sorted(self._cache.keys(), 
                               key=lambda k: self._cache[k][1])[:100]
            for old_key in oldest_keys:
                del self._cache[old_key]
    
    def _update_average_search_time(self, search_time: float) -> None:
        """Update average search time."""
        total_searches = self._stats['successful_searches'] + self._stats['failed_searches']
        if total_searches > 0:
            current_avg = self._stats['average_search_time']
            self._stats['average_search_time'] = (
                (current_avg * (total_searches - 1) + search_time) / total_searches
            )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get search statistics."""
        total_searches = self._stats['total_searches']
        success_rate = (self._stats['successful_searches'] / total_searches * 100) if total_searches > 0 else 0
        
        return {
            **self._stats,
            'success_rate': success_rate,
            'cache_size': len(self._cache),
            'config': {
                'max_workers': self.config.max_workers,
                'timeout': self.config.timeout,
                'retry_attempts': self.config.retry_attempts
            }
        }
    
    def clear_cache(self) -> None:
        """Clear search cache."""
        self._cache.clear()
    
    def reset_stats(self) -> None:
        """Reset search statistics."""
        self._stats = {
            'total_searches': 0,
            'successful_searches': 0,
            'failed_searches': 0,
            'total_results': 0,
            'average_search_time': 0.0
        }
    
    async def close(self) -> None:
        """Close the search service."""
        self.executor.shutdown(wait=True)
        self.clear_cache()
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
