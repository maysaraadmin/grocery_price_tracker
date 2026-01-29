"""
HTTP client for making web requests.
"""

import asyncio
import aiohttp
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import time

from ...core.interfaces import CacheInterface
from ...core.exceptions import NetworkError

@dataclass
class HTTPConfig:
    """HTTP client configuration."""
    timeout: int = 30
    max_connections: int = 100
    connection_timeout: int = 10
    read_timeout: int = 30
    max_redirects: int = 5
    verify_ssl: bool = True
    user_agent: str = "GroceryPriceTracker/2.0"

class HTTPClient:
    """HTTP client with caching and rate limiting."""
    
    def __init__(self, config: HTTPConfig = None, cache: Optional[CacheInterface] = None):
        self.config = config or HTTPConfig()
        self.cache = cache
        self.session = None
        self.request_count = 0
        self.last_request_time = 0
        
    async def __aenter__(self):
        """Async context manager entry."""
        connector = aiohttp.TCPConnector(
            limit=self.config.max_connections,
            limit_per_host=self.config.max_connections,
            ttl_dns_cache=300,
            use_dns_cache=True,
        )
        
        timeout = aiohttp.ClientTimeout(
            total=self.config.timeout,
            connect=self.config.connection_timeout,
            sock_read=self.config.read_timeout
        )
        
        headers = {
            'User-Agent': self.config.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers=headers,
            cookie_jar=aiohttp.CookieJar(unsafe=True),
            trust_env=self.config.verify_ssl
        )
        
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def get(self, url: str, params: Optional[Dict[str, Any]] = None, 
                   headers: Optional[Dict[str, str]] = None, 
                   use_cache: bool = True) -> str:
        """Make GET request."""
        return await self._request('GET', url, params=params, headers=headers, use_cache=use_cache)
    
    async def post(self, url: str, data: Optional[Dict[str, Any]] = None,
                    headers: Optional[Dict[str, str]] = None,
                    use_cache: bool = False) -> str:
        """Make POST request."""
        return await self._request('POST', url, data=data, headers=headers, use_cache=use_cache)
    
    async def _request(self, method: str, url: str, params: Optional[Dict[str, Any]] = None,
                     data: Optional[Dict[str, Any]] = None,
                     headers: Optional[Dict[str, str]] = None,
                     use_cache: bool = True) -> str:
        """Make HTTP request with caching."""
        
        # Check cache first
        if use_cache and self.cache and method.upper() == 'GET':
            cache_key = f"{method}:{url}:{str(params)}:{str(headers)}"
            cached_response = await self.cache.get(cache_key)
            if cached_response:
                return cached_response
        
        try:
            # Rate limiting
            await self._rate_limit()
            
            # Make request
            async with self.session.request(
                method=method,
                url=url,
                params=params,
                json=data,
                headers=headers
            ) as response:
                
                if response.status == 200:
                    content = await response.text()
                    
                    # Cache successful GET requests
                    if use_cache and self.cache and method.upper() == 'GET':
                        cache_key = f"{method}:{url}:{str(params)}:{str(headers)}"
                        await self.cache.set(cache_key, content, ttl=300)  # 5 minutes TTL
                    
                    self.request_count += 1
                    return content
                else:
                    raise NetworkError(
                        f"HTTP {response.status}: {response.reason}",
                        url=url,
                        status_code=response.status
                    )
                    
        except aiohttp.ClientError as e:
            raise NetworkError(f"HTTP client error: {str(e)}", url=url)
        except Exception as e:
            raise NetworkError(f"Request failed: {str(e)}", url=url)
    
    async def _rate_limit(self):
        """Simple rate limiting."""
        min_interval = 0.1  # 100ms between requests
        current_time = time.time()
        
        if self.last_request_time > 0:
            elapsed = current_time - self.last_request_time
            if elapsed < min_interval:
                await asyncio.sleep(min_interval - elapsed)
        
        self.last_request_time = time.time()
    
    async def download_file(self, url: str, file_path: str) -> bool:
        """Download file from URL."""
        try:
            await self._rate_limit()
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    content = await response.read()
                    
                    with open(file_path, 'wb') as f:
                        f.write(content)
                    
                    return True
                else:
                    raise NetworkError(
                        f"Download failed: HTTP {response.status}",
                        url=url,
                        status_code=response.status
                    )
                    
        except Exception as e:
            raise NetworkError(f"Download error: {str(e)}", url=url)
    
    async def get_json(self, url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get JSON response."""
        headers = {'Accept': 'application/json'}
        content = await self.get(url, params=params, headers=headers)
        
        try:
            import json
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise NetworkError(f"Invalid JSON response: {str(e)}", url=url)
    
    async def post_json(self, url: str, data: Dict[str, Any], 
                       headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Post JSON and get JSON response."""
        if headers is None:
            headers = {}
        headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        content = await self.post(url, data=data, headers=headers)
        
        try:
            import json
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise NetworkError(f"Invalid JSON response: {str(e)}", url=url)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get HTTP client statistics."""
        return {
            'request_count': self.request_count,
            'last_request_time': self.last_request_time,
            'cache_enabled': self.cache is not None
        }
    
    def reset_stats(self) -> None:
        """Reset statistics."""
        self.request_count = 0
        self.last_request_time = 0
