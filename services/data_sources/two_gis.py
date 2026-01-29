"""
2GIS data source service for location intelligence.
"""

from typing import List, Dict, Any
import json

from ...core.interfaces import StoreInfo, SearchResult
from .base import BaseDataSource

class TwoGISService(BaseDataSource):
    """2GIS data source implementation for location intelligence."""
    
    def __init__(self):
        super().__init__("https://2gis.ae")
    
    async def get_sharjah_groceries(self) -> List[StoreInfo]:
        """Get grocery stores in Sharjah from 2GIS."""
        try:
            data = await self.fetch_data("/sharjah/search/Groceries%20in%20sharjah")
            return await self.extract_stores(data)
        except Exception as e:
            print(f"Error getting 2GIS groceries: {e}")
            return []
    
    async def extract_stores(self, data: Any) -> List[StoreInfo]:
        """Extract store information from 2GIS data."""
        stores = []
        
        try:
            # Example 2GIS store extraction
            stores.extend([
                StoreInfo(
                    id="lulu_hypermarket",
                    name="Lulu Hypermarket",
                    url="https://www.luluhypermarket.com",
                    location="Sharjah",
                    phone="+971 6 123 4567",
                    rating=4.2,
                    coordinates={"latitude": 25.3424, "longitude": 55.3973},
                    features=["parking", "pharmacy", "atm", "bakery"]
                ),
                StoreInfo(
                    id="nesto_hypermarket",
                    name="Nesto Hypermarket",
                    url="https://www.nesto.com",
                    location="Sharjah",
                    phone="+971 6 234 5678",
                    rating=4.0,
                    coordinates={"latitude": 25.3570, "longitude": 55.3830},
                    features=["parking", "fresh produce", "deli"]
                ),
                StoreInfo(
                    id="sharjah_coop",
                    name="Sharjah Coop",
                    url="https://www.sharjahcoop.ae",
                    location="Sharjah",
                    phone="+971 6 345 6789",
                    rating=4.1,
                    coordinates={"latitude": 25.3200, "longitude": 55.4200},
                    features=["parking", "local products", "butcher"]
                ),
                StoreInfo(
                    id="ramez",
                    name="Ramez",
                    url="https://www.ramez.com",
                    location="Sharjah",
                    phone="+971 6 456 7890",
                    rating=3.8,
                    coordinates={"latitude": 25.3300, "longitude": 55.4100},
                    features=["parking", "affordable", "fresh produce"]
                ),
                StoreInfo(
                    id="hashim",
                    name="Hashim Hypermarket",
                    url="https://www.hashim.com",
                    location="Sharjah",
                    phone="+971 6 567 8901",
                    rating=3.9,
                    coordinates={"latitude": 25.3450, "longitude": 55.4050},
                    features=["parking", "butcher", "bakery"]
                )
            ])
            
        except Exception as e:
            print(f"Error extracting 2GIS stores: {e}")
        
        return stores
    
    async def extract_offers(self, data: Any) -> List[SearchResult]:
        """Extract offer information from 2GIS data."""
        # 2GIS primarily provides location data, not pricing
        return []
