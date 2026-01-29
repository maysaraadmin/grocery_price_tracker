"""
Async search service implementation.
"""

import asyncio
import aiohttp
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor

try:
    from core.interfaces import SearchServiceInterface, SearchResult, DataSourceInterface
    from core.exceptions import SearchError
    from .base import BaseSearchService, SearchConfig
except ImportError:
    # Fallback for when running standalone
    SearchServiceInterface = None
    SearchResult = None
    DataSourceInterface = None
    SearchError = None
    BaseSearchService = None
    SearchConfig = None

class AsyncSearchService:
    """High-performance async search service."""
    
    def __init__(self, config: SearchConfig = None):
        if BaseSearchService is not None:
            # Inherit from base if available
            self.__class__.__bases__ = (BaseSearchService,)
            BaseSearchService.__init__(self, config)
        
        self.config = config
        self.session = None
        
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.config.timeout),
            connector=aiohttp.TCPConnector(limit=self.config.max_workers)
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
        await self.close()
    
    async def _search_single_store(self, store_id: str, store_config: Dict[str, Any], 
                                 item_name: str) -> List[SearchResult]:
        """Search a single store asynchronously."""
        try:
            if store_config.get('requires_selenium', False):
                return await self._search_with_selenium(store_id, store_config, item_name)
            else:
                return await self._search_with_requests(store_id, store_config, item_name)
        except Exception as e:
            if self.config.enable_logging:
                print(f"Error searching {store_id}: {e}")
            return []
    
    async def _search_with_requests(self, store_id: str, store_config: Dict[str, Any], 
                                   item_name: str) -> List[SearchResult]:
        """Search using async HTTP requests."""
        try:
            url = store_config['url'] + store_config['search_endpoint']
            params = {'q': item_name}
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    html = await response.text()
                    return await self._parse_html_async(html, store_id, item_name)
                else:
                    return []
                    
        except Exception as e:
            if self.config.enable_logging:
                print(f"Request error for {store_id}: {e}")
            return []
    
    async def _search_with_selenium(self, store_id: str, store_config: Dict[str, Any], 
                                   item_name: str) -> List[SearchResult]:
        """Search using Selenium in thread pool."""
        def selenium_search():
            try:
                from selenium import webdriver
                from selenium.webdriver.common.by import By
                from selenium.webdriver.support.ui import WebDriverWait
                from selenium.webdriver.support import expected_conditions as EC
                from selenium.webdriver.chrome.options import Options
                
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                
                driver = webdriver.Chrome(options=options)
                try:
                    url = store_config['url'] + store_config['search_endpoint']
                    search_url = f"{url}?q={item_name}"
                    
                    driver.get(search_url)
                    wait = WebDriverWait(driver, 10)
                    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".product, .item, .search-result")))
                    
                    html = driver.page_source
                    return self._parse_html_sync(html, store_id, item_name)
                finally:
                    driver.quit()
                    
            except Exception as e:
                if self.config.enable_logging:
                    print(f"Selenium error for {store_id}: {e}")
                return []
        
        # Run Selenium in thread pool
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, selenium_search)
    
    async def _parse_html_async(self, html: str, store_id: str, item_name: str) -> List[SearchResult]:
        """Parse HTML asynchronously."""
        def parse():
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(html, 'html.parser')
                results = []
                
                price_selectors = ['.price', '.product-price', '.cost', '.amount']
                name_selectors = ['.product-name', '.item-name', '.title']
                
                products = soup.select('.product, .item, .search-result')
                
                for product in products[:self.config.max_results_per_store]:
                    price_elem = None
                    name_elem = None
                    
                    for selector in price_selectors:
                        price_elem = product.select_one(selector)
                        if price_elem:
                            break
                    
                    for selector in name_selectors:
                        name_elem = product.select_one(selector)
                        if name_elem:
                            break
                    
                    if price_elem and name_elem:
                        price_text = price_elem.get_text().strip()
                        name_text = name_elem.get_text().strip()
                        
                        import re
                        price_match = re.search(r'[\d,]+\.?\d*', price_text)
                        if price_match:
                            price = float(price_match.group().replace(',', ''))
                            
                            results.append(SearchResult(
                                store=store_id,
                                item_name=name_text,
                                price=price,
                                currency=store_config.get('currency', 'AED'),
                                timestamp=asyncio.get_event_loop().time(),
                                url=store_config['url']
                            ))
                
                return results
                
            except Exception as e:
                if self.config.enable_logging:
                    print(f"HTML parsing error: {e}")
                return []
        
        # Run parsing in thread pool
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, parse)
    
    def _parse_html_sync(self, html: str, store_id: str, item_name: str) -> List[SearchResult]:
        """Synchronous HTML parsing for Selenium."""
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')
            results = []
            
            price_selectors = ['.price', '.product-price', '.cost', '.amount']
            name_selectors = ['.product-name', '.item-name', '.title']
            
            products = soup.select('.product, .item, .search-result')
            
            for product in products[:self.config.max_results_per_store]:
                price_elem = None
                name_elem = None
                
                for selector in price_selectors:
                    price_elem = product.select_one(selector)
                    if price_elem:
                        break
                
                for selector in name_selectors:
                    name_elem = product.select_one(selector)
                    if name_elem:
                        break
                
                if price_elem and name_elem:
                    price_text = price_elem.get_text().strip()
                    name_text = name_elem.get_text().strip()
                    
                    import re
                    price_match = re.search(r'[\d,]+\.?\d*', price_text)
                    if price_match:
                        price = float(price_match.group().replace(',', ''))
                        
                        results.append(SearchResult(
                            store=store_id,
                            item_name=name_text,
                            price=price,
                            currency='AED',
                            timestamp=0,
                            url=''
                        ))
            
            return results
            
        except Exception as e:
            if self.config.enable_logging:
                print(f"HTML parsing error: {e}")
            return []
    
    def _get_store_configs(self) -> Dict[str, Dict[str, Any]]:
        """Get store configurations."""
        # This should load from configuration
        # For now, return empty dict
        return {}
