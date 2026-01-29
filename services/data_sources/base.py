"""
Base data source service.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import asyncio
import aiohttp

from ...core.interfaces import DataSourceInterface, StoreInfo, SearchResult

class BaseDataSource(DataSourceInterface):
    """Base implementation for data sources."""
    
    def __init__(self, base_url: str, timeout: int = 30):
        self.base_url = base_url
        self.timeout = timeout
        self.session = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout))
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def fetch_data(self, endpoint: str, params: Dict[str, Any] = None) -> Any:
        """Fetch data from the source."""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async context manager.")
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.text()
                else:
                    raise Exception(f"HTTP {response.status}: {response.reason}")
        except Exception as e:
            raise Exception(f"Failed to fetch data from {url}: {str(e)}")
    
    def is_available(self) -> bool:
        """Check if the data source is available."""
        return True
    
    @abstractmethod
    async def extract_stores(self, data: Any) -> List[StoreInfo]:
        """Extract store information from data."""
        pass
    
    @abstractmethod
    async def extract_offers(self, data: Any) -> List[SearchResult]:
        """Extract offer information from data."""
        pass
