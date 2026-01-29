"""
D4D Online data source service.
"""

from typing import List, Dict, Any
import json

from ...core.interfaces import StoreInfo, SearchResult
from .base import BaseDataSource

class D4DService(BaseDataSource):
    """D4D Online data source implementation."""
    
    def __init__(self):
        super().__init__("https://d4donline.com")
    
    async def get_sharjah_ajman_offers(self) -> List[SearchResult]:
        """Get offers in Sharjah and Ajman from D4D."""
        try:
            data = await self.fetch_data("/en/uae/sharjah-ajman/offers")
            return await self.extract_offers(data)
        except Exception as e:
            print(f"Error getting D4D offers: {e}")
            return []
    
    async def extract_stores(self, data: Any) -> List[StoreInfo]:
        """Extract store information from D4D data."""
        stores = []
        
        try:
            # Example store extraction
            stores.append(StoreInfo(
                id="d4d_online",
                name="D4D Online",
                url=self.base_url,
                location="Sharjah/Ajman"
            ))
            
        except Exception as e:
            print(f"Error extracting D4D stores: {e}")
        
        return stores
    
    async def extract_offers(self, data: Any) -> List[SearchResult]:
        """Extract offer information from D4D data."""
        offers = []
        
        try:
            # Example offer extraction
            offers.append(SearchResult(
                store="d4d",
                item_name="Sample D4D Product",
                price=15.99,
                currency="AED",
                timestamp=0,
                url=self.base_url
            ))
            
        except Exception as e:
            print(f"Error extracting D4D offers: {e}")
        
        return offers
