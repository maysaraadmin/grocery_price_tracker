"""
Numbeo Dubai food prices search service.
Numbeo provides crowd-sourced cost of living data with real-time updates.
"""

import requests
import re
from typing import Dict, List, Optional, Any
from bs4 import BeautifulSoup
from datetime import datetime
import json

class NumbeoSearchService:
    """Service for scraping Numbeo Dubai food prices."""
    
    def __init__(self):
        self.base_url = "https://www.numbeo.com/food-prices/in/Dubai"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Item name mapping for better matching
        self.item_mapping = {
            # Dairy
            'milk': 'Milk (regular), (1 liter)',
            'fresh milk': 'Milk (regular), (1 liter)',
            'milk full cream': 'Milk (regular), (1 liter)',
            'milk low fat': 'Milk (regular), (1 liter)',
            'uht milk': 'Milk (regular), (1 liter)',
            
            # Eggs
            'eggs': 'Eggs (regular) (12)',
            'white eggs': 'Eggs (regular) (12)',
            'brown eggs': 'Eggs (regular) (12)',
            
            # Chicken & Meat
            'chicken': 'Chicken Fillets (1 kg)',
            'chicken breast': 'Chicken Fillets (1 kg)',
            'chicken whole': 'Chicken Fillets (1 kg)',
            'whole chicken': 'Chicken Fillets (1 kg)',
            'frozen chicken': 'Chicken Fillets (1 kg)',
            'beef': 'Beef Round (1 kg) (or Equivalent Back Leg Red Meat)',
            'beef mince': 'Beef Round (1 kg) (or Equivalent Back Leg Red Meat)',
            
            # Fruits
            'apples': 'Apples (1 kg)',
            'bananas': 'Banana (1 kg)',
            'oranges': 'Oranges (1 kg)',
            'dates': 'Dates (1 kg)',
            
            # Vegetables
            'tomatoes': 'Tomato (1 kg)',
            'potatoes': 'Potato (1 kg)',
            'onions': 'Onion (1 kg)',
            'carrots': 'Carrot (1 kg)',
            
            # Grains & Staples
            'basmati rice': 'Rice (white), (1 kg)',
            'rice': 'Rice (white), (1 kg)',
            'wheat flour': 'Loaf of Fresh White Bread (500g)',
            'flour': 'Loaf of Fresh White Bread (500g)',
            'sugar': 'Sugar (white), (1 kg)',
            'white sugar': 'Sugar (white), (1 kg)',
            'salt': 'Salt (1 kg)',
            
            # Oils
            'sunflower oil': 'Vegetable Oil (1 bottle)',
            'vegetable oil': 'Vegetable Oil (1 bottle)',
            'olive oil': 'Olive Oil (1 bottle)',
        }
    
    def get_numbeo_prices(self) -> Dict[str, Dict[str, Any]]:
        """Scrape current food prices from Numbeo Dubai."""
        try:
            print("[NUMBEO] Fetching Dubai food prices from Numbeo...")
            
            response = self.session.get(self.base_url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find the price table
            price_table = soup.find('table', class_='data_wide_table')
            if not price_table:
                print("[NUMBEO] Price table not found")
                return {}
            
            prices = {}
            rows = price_table.find_all('tr')
            
            for row in rows:
                cells = row.find_all('td')
                if len(cells) >= 2:
                    item_name = cells[0].get_text().strip()
                    price_cell = cells[1]
                    
                    # Extract main price
                    price_text = price_cell.get_text().strip()
                    main_price = self._clean_price(price_text)
                    
                    # Extract price range from the range bar if available
                    min_price = None
                    max_price = None
                    
                    # Look for range information in the price cell
                    # Numbeo often stores range data in data attributes or separate elements
                    range_elements = price_cell.find_all(['span', 'div'], class_=lambda x: x and 'range' in x.lower())
                    
                    if range_elements:
                        range_text = range_elements[0].get_text().strip()
                        # Extract min and max from range text like "3.50 - 12.00"
                        range_match = re.search(r'([\d.]+)\s*[-–]\s*([\d.]+)', range_text)
                        if range_match:
                            min_price = float(range_match.group(1))
                            max_price = float(range_match.group(2))
                    
                    # Alternative: look for data attributes
                    if min_price is None or max_price is None:
                        data_min = price_cell.get('data-min', '')
                        data_max = price_cell.get('data-max', '')
                        if data_min and data_max:
                            min_price = float(data_min)
                            max_price = float(data_max)
                    
                    # If no range found, estimate based on main price
                    if min_price is None or max_price is None and main_price > 0:
                        # Estimate range: ±30% of main price
                        min_price = round(main_price * 0.7, 2)
                        max_price = round(main_price * 1.3, 2)
                    
                    if main_price > 0:
                        prices[item_name] = {
                            'price': main_price,
                            'min_price': min_price,
                            'max_price': max_price,
                            'currency': 'AED',
                            'source': 'Numbeo',
                            'updated': datetime.now().isoformat(),
                            'raw_text': price_text,
                            'has_range': min_price is not None and max_price is not None
                        }
            
            print(f"[NUMBEO] Successfully fetched {len(prices)} price items")
            return prices
            
        except Exception as e:
            print(f"[NUMBEO] Error fetching prices: {e}")
            return {}
    
    def search_item_price(self, item_name: str) -> Optional[Dict[str, Any]]:
        """Search for a specific item price."""
        prices = self.get_numbeo_prices()
        
        # Try exact mapping first
        item_lower = item_name.lower()
        for key, mapped_name in self.item_mapping.items():
            if key in item_lower or item_lower in key:
                if mapped_name in prices:
                    price_data = prices[mapped_name]
                    return {
                        'store': 'Numbeo Dubai',
                        'item': item_name,
                        'price': price_data['price'],
                        'min_price': price_data.get('min_price'),
                        'max_price': price_data.get('max_price'),
                        'currency': 'AED',
                        'availability': 'available',
                        'url': self.base_url,
                        'method': 'numbeo',
                        'source': 'Crowd-sourced data',
                        'updated': price_data['updated'],
                        'has_range': price_data.get('has_range', False)
                    }
        
        # Try fuzzy matching
        for numbeo_item, price_data in prices.items():
            numbeo_lower = numbeo_item.lower()
            if any(word in numbeo_lower for word in item_lower.split()) or \
               any(word in item_lower for word in numbeo_lower.split()):
                return {
                    'store': 'Numbeo Dubai',
                    'item': item_name,
                    'price': price_data['price'],
                    'min_price': price_data.get('min_price'),
                    'max_price': price_data.get('max_price'),
                    'currency': 'AED',
                    'availability': 'available',
                    'url': self.base_url,
                    'method': 'numbeo',
                    'source': 'Crowd-sourced data',
                    'updated': price_data['updated'],
                    'has_range': price_data.get('has_range', False)
                }
        
        return None
    
    def get_all_necessities_prices(self, necessities_config: Dict) -> Dict[str, Dict[str, Any]]:
        """Get prices for all basic necessities."""
        print("[NUMBEO] Fetching prices for all basic necessities...")
        
        prices = self.get_numbeo_prices()
        results = {}
        
        # Flatten all items from config
        all_items = []
        for category_name, items in necessities_config.items():
            for item in items:
                all_items.append({
                    'id': item['id'],
                    'name': item['name'],
                    'unit': item['unit'],
                    'category': item['category'],
                    'keywords': item['keywords'],
                    'category_name': category_name
                })
        
        for item in all_items:
            item_price = self.search_item_price(item['name'])
            
            if item_price:
                results[item['id']] = {
                    'name': item['name'],
                    'unit': item['unit'],
                    'category': item['category'],
                    'category_name': item['category_name'],
                    'results': [item_price],
                    'success': True,
                    'price': item_price['price'],
                    'store': item_price['store'],
                    'source': item_price['source']
                }
            else:
                # Try to find closest match
                closest_match = self._find_closest_match(item['name'], prices)
                if closest_match:
                    results[item['id']] = {
                        'name': item['name'],
                        'unit': item['unit'],
                        'category': item['category'],
                        'category_name': item['category_name'],
                        'results': [{
                            'store': 'Numbeo Dubai',
                            'item': item['name'],
                            'price': closest_match['price'],
                            'currency': 'AED',
                            'availability': 'available',
                            'url': self.base_url,
                            'method': 'numbeo',
                            'source': f"Crowd-sourced (matched: {closest_match['item_name']})",
                            'updated': closest_match['updated']
                        }],
                        'success': True,
                        'price': closest_match['price'],
                        'store': 'Numbeo Dubai',
                        'source': f"Crowd-sourced (matched: {closest_match['item_name']})"
                    }
                else:
                    results[item['id']] = {
                        'name': item['name'],
                        'unit': item['unit'],
                        'category': item['category'],
                        'category_name': item['category_name'],
                        'results': [],
                        'success': False,
                        'error': 'No matching item found in Numbeo data'
                    }
        
        successful_items = len([r for r in results.values() if r.get('success', False)])
        print(f"[NUMBEO] Successfully matched {successful_items}/{len(all_items)} items")
        
        return results
    
    def _find_closest_match(self, item_name: str, prices: Dict) -> Optional[Dict]:
        """Find the closest matching item in Numbeo data."""
        item_lower = item_name.lower()
        item_words = set(item_lower.split())
        
        best_match = None
        best_score = 0
        
        for numbeo_item, price_data in prices.items():
            numbeo_lower = numbeo_item.lower()
            numbeo_words = set(numbeo_lower.split())
            
            # Calculate similarity score
            common_words = item_words.intersection(numbeo_words)
            score = len(common_words)
            
            # Bonus for exact word matches
            for word in item_words:
                if word in numbeo_lower:
                    score += 2
            
            if score > best_score and score > 0:
                best_score = score
                best_match = {
                    'item_name': numbeo_item,
                    'price': price_data['price'],
                    'updated': price_data['updated']
                }
        
        return best_match if best_score >= 2 else None
    
    def _clean_price(self, price_text: str) -> float:
        """Clean and convert price text to float."""
        try:
            # Remove currency symbols and text, keep numbers and dots
            price_clean = re.sub(r'[^\d.]', '', price_text)
            
            if price_clean and price_clean != '.':
                return float(price_clean)
            else:
                return 0.0
        except:
            return 0.0
    
    def get_price_statistics(self) -> Dict[str, Any]:
        """Get statistics about the Numbeo price data."""
        prices = self.get_numbeo_prices()
        
        if not prices:
            return {}
        
        price_values = [p['price'] for p in prices.values()]
        
        return {
            'total_items': len(prices),
            'average_price': sum(price_values) / len(price_values),
            'min_price': min(price_values),
            'max_price': max(price_values),
            'currency': 'AED',
            'source': 'Numbeo Dubai',
            'updated': datetime.now().isoformat(),
            'categories': {
                'dairy': len([p for item, p in prices.items() if any(word in item.lower() for word in ['milk', 'cheese', 'yogurt'])]),
                'meat': len([p for item, p in prices.items() if any(word in item.lower() for word in ['chicken', 'beef', 'meat'])]),
                'fruits': len([p for item, p in prices.items() if any(word in item.lower() for word in ['apple', 'banana', 'orange'])]),
                'vegetables': len([p for item, p in prices.items() if any(word in item.lower() for word in ['tomato', 'potato', 'onion'])]),
            }
        }
