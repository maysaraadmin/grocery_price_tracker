"""
Selenium-based search service for JavaScript-heavy UAE websites.
"""

import time
import random
from typing import List, Dict, Any, Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

from ...core.interfaces import SearchResult

class SeleniumSearchService:
    """Selenium-based search service for UAE grocery websites."""
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
        self.ua = UserAgent()
        
    def __enter__(self):
        """Context manager entry."""
        self.setup_driver()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.driver:
            self.driver.quit()
    
    def setup_driver(self):
        """Setup Chrome WebDriver with UAE-specific options."""
        options = Options()
        
        if self.headless:
            options.add_argument('--headless')
        
        # UAE-specific options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-plugins')
        options.add_argument('--disable-images')  # Faster loading
        options.add_argument('--disable-javascript')  # Uncomment if JS not needed
        
        # Set user agent and locale
        options.add_argument(f'--user-agent={self.ua.random}')
        options.add_argument('--accept-lang=en-AE,en;q=0.9')
        options.add_argument('--timezone=Asia/Dubai')
        
        # Anti-detection measures
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        try:
            # Use webdriver-manager for automatic driver management
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Set page load timeout
            self.driver.set_page_load_timeout(30)
            self.driver.implicitly_wait(10)
            
            print("[SELENIUM] WebDriver setup successful")
            
        except Exception as e:
            print(f"[SELENIUM] Failed to setup WebDriver: {e}")
            raise
    
    def search_lulu_selenium(self, item_name: str) -> Optional[SearchResult]:
        """Search Lulu Hypermarket using Selenium."""
        try:
            search_url = f"https://www.luluhypermarket.com/en-ae/search?q={item_name}"
            
            print(f"[SELENIUM] Searching Lulu for: {item_name}")
            self.driver.get(search_url)
            
            # Wait for page to load
            time.sleep(random.uniform(2, 4))
            
            # Try multiple selectors for products
            product_selectors = [
                'div.product-item',
                'div[data-testid="product-item"]',
                'div.product',
                'article.product',
                'div[class*="product"]',
                'li[class*="product"]'
            ]
            
            products = None
            for selector in product_selectors:
                try:
                    products = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if products:
                        print(f"[SELENIUM] Found {len(products)} products with selector: {selector}")
                        break
                except:
                    continue
            
            if not products:
                print("[SELENIUM] No products found on Lulu")
                return None
            
            # Get first product
            first_product = products[0]
            
            # Try multiple selectors for price
            price_selectors = [
                'span.price',
                'div.price',
                'span.amount',
                'div.amount',
                '[class*="price"]',
                '[class*="amount"]'
            ]
            
            price_element = None
            for selector in price_selectors:
                try:
                    price_element = first_product.find_element(By.CSS_SELECTOR, selector)
                    if price_element:
                        break
                except:
                    continue
            
            # Try multiple selectors for name
            name_selectors = [
                'h3',
                'h2',
                'h1',
                'a.product-name',
                '[class*="name"]',
                '[class*="title"]'
            ]
            
            name_element = None
            for selector in name_selectors:
                try:
                    name_element = first_product.find_element(By.CSS_SELECTOR, selector)
                    if name_element:
                        break
                except:
                    continue
            
            if price_element and name_element:
                price_text = price_element.text.strip()
                name_text = name_element.text.strip()
                
                print(f"[SELENIUM] Lulu found: {name_text} - {price_text}")
                
                # Clean price
                price = self._clean_price(price_text)
                
                return SearchResult(
                    store="Lulu Hypermarket",
                    item=name_text,
                    price=price,
                    currency="AED",
                    availability="available",
                    url=search_url
                )
            
            return None
            
        except TimeoutException:
            print("[SELENIUM] Lulu search timed out")
            return None
        except Exception as e:
            print(f"[SELENIUM] Lulu search error: {e}")
            return None
    
    def search_carrefour_selenium(self, item_name: str) -> Optional[SearchResult]:
        """Search Carrefour UAE using Selenium."""
        try:
            search_url = f"https://www.carrefouruae.com/mafae/en/search?q={item_name}"
            
            print(f"[SELENIUM] Searching Carrefour for: {item_name}")
            self.driver.get(search_url)
            
            # Wait for page to load
            time.sleep(random.uniform(2, 4))
            
            # Try multiple selectors for products
            product_selectors = [
                'div.product-card',
                'article.product',
                'div.product',
                'li.product-item',
                'div[class*="product"]'
            ]
            
            products = None
            for selector in product_selectors:
                try:
                    products = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if products:
                        print(f"[SELENIUM] Found {len(products)} products with selector: {selector}")
                        break
                except:
                    continue
            
            if not products:
                print("[SELENIUM] No products found on Carrefour")
                return None
            
            # Get first product
            first_product = products[0]
            
            # Try multiple selectors for price and name
            price_element = self._find_element_by_selectors(first_product, [
                'span.price', 'div.price', 'span.amount', 'div.amount', '[class*="price"]'
            ])
            
            name_element = self._find_element_by_selectors(first_product, [
                'h3', 'h2', 'h1', 'a.product-name', '[class*="name"]', '[class*="title"]'
            ])
            
            if price_element and name_element:
                price_text = price_element.text.strip()
                name_text = name_element.text.strip()
                
                print(f"[SELENIUM] Carrefour found: {name_text} - {price_text}")
                
                price = self._clean_price(price_text)
                
                return SearchResult(
                    store="Carrefour",
                    item=name_text,
                    price=price,
                    currency="AED",
                    availability="available",
                    url=search_url
                )
            
            return None
            
        except Exception as e:
            print(f"[SELENIUM] Carrefour search error: {e}")
            return None
    
    def search_nesto_selenium(self, item_name: str) -> Optional[SearchResult]:
        """Search Nesto Hypermarket using Selenium."""
        try:
            # Try different URL patterns for Nesto
            search_urls = [
                f"https://www.nesto.com/shop/search?q={item_name}",
                f"https://nesto.com/shop/search?q={item_name}",
                f"https://www.nesto.com/en/search?q={item_name}"
            ]
            
            for search_url in search_urls:
                try:
                    print(f"[SELENIUM] Trying Nesto URL: {search_url}")
                    self.driver.get(search_url)
                    
                    # Wait for page to load
                    time.sleep(random.uniform(2, 4))
                    
                    # Check if page loaded successfully
                    if "404" in self.driver.title or "not found" in self.driver.title.lower():
                        print(f"[SELENIUM] Nesto URL failed: {search_url}")
                        continue
                    
                    # Try to find products
                    products = self._find_element_by_selectors(self.driver, [
                        'div.product-item', 'div.product', 'article.product', 'li.product-item'
                    ], find_many=True)
                    
                    if products:
                        print(f"[SELENIUM] Found {len(products)} products on Nesto")
                        
                        first_product = products[0]
                        price_element = self._find_element_by_selectors(first_product, [
                            'span.price', 'div.price', 'span.amount', 'div.amount'
                        ])
                        name_element = self._find_element_by_selectors(first_product, [
                            'h3', 'h2', 'h1', 'a.product-name', '[class*="name"]'
                        ])
                        
                        if price_element and name_element:
                            price_text = price_element.text.strip()
                            name_text = name_element.text.strip()
                            
                            print(f"[SELENIUM] Nesto found: {name_text} - {price_text}")
                            
                            price = self._clean_price(price_text)
                            
                            return SearchResult(
                                store="Nesto",
                                item=name_text,
                                price=price,
                                currency="AED",
                                availability="available",
                                url=search_url
                            )
                    
                except Exception as e:
                    print(f"[SELENIUM] Nesto URL {search_url} failed: {e}")
                    continue
            
            print("[SELENIUM] All Nesto URLs failed")
            return None
            
        except Exception as e:
            print(f"[SELENIUM] Nesto search error: {e}")
            return None
    
    def search_all_stores(self, item_name: str) -> List[SearchResult]:
        """Search all UAE stores for an item."""
        results = []
        
        # Search each store
        stores = [
            ("Lulu", self.search_lulu_selenium),
            ("Carrefour", self.search_carrefour_selenium),
            ("Nesto", self.search_nesto_selenium)
        ]
        
        for store_name, search_func in stores:
            try:
                result = search_func(item_name)
                if result:
                    results.append(result)
                    print(f"[SELENIUM] ✓ {store_name}: Found {result.item} - AED {result.price}")
                else:
                    print(f"[SELENIUM] ✗ {store_name}: No results")
                
                # Random delay between requests
                time.sleep(random.uniform(1, 3))
                
            except Exception as e:
                print(f"[SELENIUM] ✗ {store_name} error: {e}")
        
        return results
    
    def _find_element_by_selectors(self, parent, selectors: List[str], find_many: bool = False):
        """Helper to find element using multiple selectors."""
        for selector in selectors:
            try:
                if find_many:
                    elements = parent.find_elements(By.CSS_SELECTOR, selector) if hasattr(parent, 'find_elements') else parent.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        return elements
                else:
                    element = parent.find_element(By.CSS_SELECTOR, selector) if hasattr(parent, 'find_element') else parent.find_element(By.CSS_SELECTOR, selector)
                    if element:
                        return element
            except:
                continue
        return None
    
    def _clean_price(self, price_text: str) -> float:
        """Clean and convert price text to float."""
        try:
            import re
            # Remove currency symbols and text
            price_clean = re.sub(r'[^\d.]', '', price_text)
            
            if price_clean:
                return float(price_clean)
            else:
                return 0.0
        except:
            return 0.0
