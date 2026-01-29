"""
UAE-wide Numbeo food prices search service.
Handles both Dubai-specific and UAE-wide pricing data.
"""

import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime
from typing import Dict, List, Optional, Any

class UAENumbeoSearchService:
    """Service for scraping UAE-wide food prices from Numbeo."""
    
    def __init__(self):
        self.dubai_url = "https://www.numbeo.com/food-prices/in/Dubai"
        self.uae_url = "https://www.numbeo.com/food-prices/country_result.jsp?country=United+Arab+Emirates"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Enhanced item mapping for UAE context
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
            'large eggs': 'Eggs (regular) (12)',
            
            # Chicken & Meat
            'chicken': 'Chicken Fillets (1 kg)',
            'chicken breast': 'Chicken Fillets (1 kg)',
            'chicken whole': 'Chicken Fillets (1 kg)',
            'whole chicken': 'Chicken Fillets (1 kg)',
            'frozen chicken': 'Chicken Fillets (1 kg)',
            'beef': 'Beef Round (1 kg) (or Equivalent Back Leg Red Meat)',
            'beef mince': 'Beef Round (1 kg) (or Equivalent Back Leg Red Meat)',
            'red meat': 'Beef Round (1 kg) (or Equivalent Back Leg Red Meat)',
            
            # Fruits
            'apples': 'Apples (1 kg)',
            'green apples': 'Apples (1 kg)',
            'red apples': 'Apples (1 kg)',
            'bananas': 'Banana (1 kg)',
            'oranges': 'Oranges (1 kg)',
            'fresh oranges': 'Oranges (1 kg)',
            'dates': 'Dates (1 kg)',
            'fresh dates': 'Dates (1 kg)',
            
            # Vegetables
            'tomatoes': 'Tomato (1 kg)',
            'fresh tomatoes': 'Tomato (1 kg)',
            'potatoes': 'Potato (1 kg)',
            'fresh potatoes': 'Potato (1 kg)',
            'onions': 'Onion (1 kg)',
            'red onions': 'Onion (1 kg)',
            'white onions': 'Onion (1 kg)',
            'carrots': 'Carrot (1 kg)',
            'fresh carrots': 'Carrot (1 kg)',
            'lettuce': 'Lettuce (1 head)',
            'fresh lettuce': 'Lettuce (1 head)',
            
            # Grains & Staples
            'basmati rice': 'Rice (white), (1 kg)',
            'white rice': 'Rice (white), (1 kg)',
            'brown rice': 'Rice (white), (1 kg)',
            'rice': 'Rice (white), (1 kg)',
            'wheat flour': 'Loaf of Fresh White Bread (500g)',
            'flour': 'Loaf of Fresh White Bread (500g)',
            'bread': 'Loaf of Fresh White Bread (500g)',
            'white bread': 'Loaf of Fresh White Bread (500g)',
            'sugar': 'Sugar (white), (1 kg)',
            'white sugar': 'Sugar (white), (1 kg)',
            'salt': 'Salt (1 kg)',
            
            # Oils
            'sunflower oil': 'Vegetable Oil (1 bottle)',
            'vegetable oil': 'Vegetable Oil (1 bottle)',
            'cooking oil': 'Vegetable Oil (1 bottle)',
            'olive oil': 'Olive Oil (1 bottle)',
            'extra virgin olive oil': 'Olive Oil (1 bottle)',
        }
    
    def get_dubai_prices(self) -> Dict[str, Dict[str, Any]]:
        """Scrape Dubai-specific food prices from Numbeo."""
        return self._scrape_prices(self.dubai_url, "Dubai")
    
    def get_uae_prices(self) -> Dict[str, Dict[str, Any]]:
        """Scrape UAE-wide food prices from Numbeo."""
        return self._scrape_prices(self.uae_url, "UAE")
    
    def get_combined_prices(self) -> Dict[str, Dict[str, Any]]:
        """Get both Dubai and UAE prices for comparison."""
        print("[UAE-NUMBEO] Fetching both Dubai and UAE-wide prices...")
        
        dubai_prices = self.get_dubai_prices()
        uae_prices = self.get_uae_prices()
        
        combined = {}
        
        # Combine data for comparison
        for item_name in set(dubai_prices.keys()) | set(uae_prices.keys()):
            combined[item_name] = {
                'dubai': dubai_prices.get(item_name),
                'uae': uae_prices.get(item_name),
                'comparison': self._compare_prices(
                    dubai_prices.get(item_name), 
                    uae_prices.get(item_name)
                )
            }
        
        print(f"[UAE-NUMBEO] Combined data for {len(combined)} items")
        return combined
    
    def _scrape_prices(self, url: str, location: str) -> Dict[str, Dict[str, Any]]:
        """Scrape food prices from a specific Numbeo URL."""
        try:
            print(f"[UAE-NUMBEO] Fetching {location} food prices from Numbeo...")
            
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find the price table
            price_table = soup.find('table', class_='data_wide_table')
            if not price_table:
                print(f"[UAE-NUMBEO] Price table not found for {location}")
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
                    
                    # Extract price range
                    min_price = None
                    max_price = None
                    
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
                            'source': f'Numbeo {location}',
                            'location': location,
                            'updated': datetime.now().isoformat(),
                            'raw_text': price_text,
                            'has_range': min_price is not None and max_price is not None
                        }
            
            print(f"[UAE-NUMBEO] Successfully fetched {len(prices)} {location} price items")
            return prices
            
        except Exception as e:
            print(f"[UAE-NUMBEO] Error fetching {location} prices: {e}")
            return {}
    
    def _compare_prices(self, dubai_data: Optional[Dict], uae_data: Optional[Dict]) -> Optional[Dict]:
        """Compare Dubai vs UAE prices."""
        if not dubai_data or not uae_data:
            return None
        
        dubai_price = dubai_data['price']
        uae_price = uae_data['price']
        
        difference = dubai_price - uae_price
        percentage_diff = (difference / uae_price) * 100 if uae_price > 0 else 0
        
        return {
            'dubai_price': dubai_price,
            'uae_price': uae_price,
            'difference': round(difference, 2),
            'percentage_difference': round(percentage_diff, 2),
            'cheaper_location': 'Dubai' if difference < 0 else 'UAE Average',
            'price_gap': abs(round(percentage_diff, 2))
        }
    
    def search_item_price(self, item_name: str, location: str = 'both') -> Optional[Dict[str, Any]]:
        """Search for a specific item price with location options."""
        if location == 'dubai':
            prices = self.get_dubai_prices()
            return self._find_item_in_prices(item_name, prices, 'Dubai')
        elif location == 'uae':
            prices = self.get_uae_prices()
            return self._find_item_in_prices(item_name, prices, 'UAE')
        elif location == 'both':
            combined = self.get_combined_prices()
            return self._find_item_in_combined(item_name, combined)
        else:
            # Default to both
            return self.search_item_price(item_name, 'both')
    
    def _find_item_in_prices(self, item_name: str, prices: Dict, location: str) -> Optional[Dict[str, Any]]:
        """Find item in price data for specific location."""
        # Try exact mapping first
        item_lower = item_name.lower()
        for key, mapped_name in self.item_mapping.items():
            if key in item_lower or item_lower in key:
                if mapped_name in prices:
                    price_data = prices[mapped_name]
                    return {
                        'store': f'Numbeo {location}',
                        'item': item_name,
                        'price': price_data['price'],
                        'min_price': price_data.get('min_price'),
                        'max_price': price_data.get('max_price'),
                        'currency': 'AED',
                        'availability': 'available',
                        'url': self.dubai_url if location == 'Dubai' else self.uae_url,
                        'method': 'numbeo',
                        'source': f'Crowd-sourced data ({location})',
                        'updated': price_data['updated'],
                        'has_range': price_data.get('has_range', False),
                        'location': location
                    }
        
        # Try fuzzy matching
        for numbeo_item, price_data in prices.items():
            numbeo_lower = numbeo_item.lower()
            if any(word in numbeo_lower for word in item_lower.split()) or \
               any(word in item_lower for word in numbeo_lower.split()):
                return {
                    'store': f'Numbeo {location}',
                    'item': item_name,
                    'price': price_data['price'],
                    'min_price': price_data.get('min_price'),
                    'max_price': price_data.get('max_price'),
                    'currency': 'AED',
                    'availability': 'available',
                    'url': self.dubai_url if location == 'Dubai' else self.uae_url,
                    'method': 'numbeo',
                    'source': f'Crowd-sourced data ({location})',
                    'updated': price_data['updated'],
                    'has_range': price_data.get('has_range', False),
                    'location': location
                }
        
        return None
    
    def _find_item_in_combined(self, item_name: str, combined: Dict) -> Optional[Dict[str, Any]]:
        """Find item in combined Dubai+UAE data."""
        item_lower = item_name.lower()
        
        # Try exact mapping first
        for key, mapped_name in self.item_mapping.items():
            if key in item_lower or item_lower in key:
                if mapped_name in combined:
                    data = combined[mapped_name]
                    return self._format_combined_result(item_name, data)
        
        # Try fuzzy matching
        for numbeo_item, data in combined.items():
            numbeo_lower = numbeo_item.lower()
            if any(word in numbeo_lower for word in item_lower.split()) or \
               any(word in item_lower for word in numbeo_lower.split()):
                return self._format_combined_result(item_name, data)
        
        return None
    
    def _format_combined_result(self, item_name: str, data: Dict) -> Dict[str, Any]:
        """Format combined Dubai+UAE result."""
        result = {
            'store': 'Numbeo UAE Comparison',
            'item': item_name,
            'currency': 'AED',
            'availability': 'available',
            'url': self.uae_url,
            'method': 'numbeo',
            'source': 'Crowd-sourced data (UAE-wide)',
            'updated': datetime.now().isoformat(),
            'location': 'UAE Comparison'
        }
        
        # Add Dubai data if available
        if data.get('dubai'):
            result['dubai_price'] = data['dubai']['price']
            result['dubai_min'] = data['dubai'].get('min_price')
            result['dubai_max'] = data['dubai'].get('max_price')
            result['dubai_range'] = data['dubai'].get('has_range', False)
        
        # Add UAE data if available
        if data.get('uae'):
            result['uae_price'] = data['uae']['price']
            result['uae_min'] = data['uae'].get('min_price')
            result['uae_max'] = data['uae'].get('max_price')
            result['uae_range'] = data['uae'].get('has_range', False)
        
        # Add comparison if both available
        if data.get('comparison'):
            result.update(data['comparison'])
        
        # Set primary price to Dubai if available, otherwise UAE
        if data.get('dubai'):
            result['price'] = data['dubai']['price']
            result['min_price'] = data['dubai'].get('min_price')
            result['max_price'] = data['dubai'].get('max_price')
            result['has_range'] = data['dubai'].get('has_range', False)
        elif data.get('uae'):
            result['price'] = data['uae']['price']
            result['min_price'] = data['uae'].get('min_price')
            result['max_price'] = data['uae'].get('max_price')
            result['has_range'] = data['uae'].get('has_range', False)
        
        return result
    
    def get_price_statistics(self, location: str = 'both') -> Dict[str, Any]:
        """Get statistics for Dubai, UAE, or both."""
        if location == 'dubai':
            prices = self.get_dubai_prices()
            return self._calculate_stats(prices, 'Dubai')
        elif location == 'uae':
            prices = self.get_uae_prices()
            return self._calculate_stats(prices, 'UAE')
        elif location == 'both':
            combined = self.get_combined_prices()
            return self._calculate_combined_stats(combined)
        else:
            return self.get_price_statistics('both')
    
    def _calculate_stats(self, prices: Dict, location: str) -> Dict[str, Any]:
        """Calculate statistics for a location."""
        if not prices:
            return {}
        
        price_values = [p['price'] for p in prices.values()]
        
        return {
            'total_items': len(prices),
            'average_price': sum(price_values) / len(price_values),
            'min_price': min(price_values),
            'max_price': max(price_values),
            'currency': 'AED',
            'source': f'Numbeo {location}',
            'location': location,
            'updated': datetime.now().isoformat(),
            'categories': self._categorize_prices(prices)
        }
    
    def _calculate_combined_stats(self, combined: Dict) -> Dict[str, Any]:
        """Calculate statistics for combined Dubai+UAE data."""
        dubai_prices = {k: v['dubai'] for k, v in combined.items() if v.get('dubai')}
        uae_prices = {k: v['uae'] for k, v in combined.items() if v.get('uae')}
        
        stats = {
            'comparison_available': len(combined),
            'dubai_items': len(dubai_prices),
            'uae_items': len(uae_prices),
            'currency': 'AED',
            'source': 'Numbeo UAE Comparison',
            'updated': datetime.now().isoformat()
        }
        
        # Add Dubai stats
        if dubai_prices:
            dubai_values = [p['price'] for p in dubai_prices.values()]
            stats['dubai_average'] = sum(dubai_values) / len(dubai_values)
            stats['dubai_min'] = min(dubai_values)
            stats['dubai_max'] = max(dubai_values)
        
        # Add UAE stats
        if uae_prices:
            uae_values = [p['price'] for p in uae_prices.values()]
            stats['uae_average'] = sum(uae_values) / len(uae_values)
            stats['uae_min'] = min(uae_values)
            stats['uae_max'] = max(uae_values)
        
        # Calculate comparison stats
        if dubai_prices and uae_prices:
            price_differences = []
            for item_name, data in combined.items():
                if data.get('comparison'):
                    price_differences.append(data['comparison']['percentage_difference'])
            
            if price_differences:
                stats['average_price_difference'] = sum(price_differences) / len(price_differences)
                stats['max_price_difference'] = max(price_differences)
                stats['min_price_difference'] = min(price_differences)
        
        return stats
    
    def _categorize_prices(self, prices: Dict) -> Dict[str, int]:
        """Categorize prices by food type."""
        categories = {
            'dairy': 0,
            'meat': 0,
            'fruits': 0,
            'vegetables': 0,
            'grains': 0,
            'oils': 0
        }
        
        for item_name in prices.keys():
            item_lower = item_name.lower()
            if any(word in item_lower for word in ['milk', 'cheese', 'yogurt']):
                categories['dairy'] += 1
            elif any(word in item_lower for word in ['chicken', 'beef', 'meat']):
                categories['meat'] += 1
            elif any(word in item_lower for word in ['apple', 'banana', 'orange', 'dates']):
                categories['fruits'] += 1
            elif any(word in item_lower for word in ['tomato', 'potato', 'onion', 'carrot', 'lettuce']):
                categories['vegetables'] += 1
            elif any(word in item_lower for word in ['rice', 'bread', 'flour', 'sugar', 'salt']):
                categories['grains'] += 1
            elif any(word in item_lower for word in ['oil']):
                categories['oils'] += 1
        
        return categories
    
    def _clean_price(self, price_text: str) -> float:
        """Clean and convert price text to float."""
        try:
            price_clean = re.sub(r'[^\d.]', '', price_text)
            if price_clean and price_clean != '.':
                return float(price_clean)
            else:
                return 0.0
        except:
            return 0.0
