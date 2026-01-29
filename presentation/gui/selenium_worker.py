"""
Selenium-based worker thread for enhanced UAE grocery price searching.
"""

import sys
import time
import random
from pathlib import Path
from PyQt6.QtCore import QThread, pyqtSignal

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from services.search.selenium_search import SeleniumSearchService

class SeleniumSearchWorker(QThread):
    """Worker thread for Selenium-based price searches."""
    
    search_completed = pyqtSignal(list)
    search_error = pyqtSignal(str)
    
    def __init__(self, item_name):
        super().__init__()
        self.item_name = item_name
        
    def run(self):
        """Run Selenium search in thread."""
        try:
            print(f"[SELENIUM-WORKER] Starting search for: {self.item_name}")
            
            with SeleniumSearchService(headless=True) as selenium_service:
                results = selenium_service.search_all_stores(self.item_name)
                
                print(f"[SELENIUM-WORKER] Found {len(results)} results for {self.item_name}")
                
                # Convert to dict format for GUI
                formatted_results = []
                for result in results:
                    formatted_results.append({
                        'store': result.store,
                        'item': result.item,
                        'price': result.price,
                        'currency': result.currency,
                        'availability': result.availability,
                        'url': result.url
                    })
                
                self.search_completed.emit(formatted_results)
                
        except Exception as e:
            print(f"[SELENIUM-WORKER] Search failed: {e}")
            self.search_error.emit(str(e))

class SeleniumNecessitiesWorker(QThread):
    """Worker thread for Selenium-based necessities search."""
    
    search_completed = pyqtSignal(dict)
    search_error = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        
    def run(self):
        """Run Selenium necessities search."""
        try:
            import json
            
            print("[SELENIUM-NECESSITIES] Starting basic necessities search with Selenium...")
            
            # Load configuration
            config_path = Path(__file__).parent.parent.parent / 'basic_necessities_config.json'
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            print(f"[SELENIUM-NECESSITIES] Loaded configuration with {len(config)} categories")
            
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
            
            print(f"[SELENIUM-NECESSITIES] Processing {len(all_items)} items...")
            
            results = {}
            
            with SeleniumSearchService(headless=True) as selenium_service:
                for i, item in enumerate(all_items, 1):
                    try:
                        print(f"[SELENIUM-NECESSITIES] [{i}/{len(all_items)}] Searching: {item['name']}")
                        
                        # Search for this item using Selenium
                        search_results = selenium_service.search_all_stores(item['name'])
                        
                        # Convert to expected format
                        formatted_results = []
                        for result in search_results:
                            formatted_results.append({
                                'store': result.store,
                                'item': result.item,
                                'price': result.price,
                                'currency': result.currency,
                                'availability': result.availability,
                                'url': result.url
                            })
                        
                        results[item['id']] = {
                            'name': item['name'],
                            'unit': item['unit'],
                            'category': item['category'],
                            'category_name': item['category_name'],
                            'results': formatted_results,
                            'success': len(formatted_results) > 0
                        }
                        
                        print(f"[SELENIUM-NECESSITIES] ✓ Completed: {item['name']} ({len(formatted_results)} results)")
                        
                        # Random delay between items to avoid being blocked
                        time.sleep(random.uniform(2, 5))
                        
                    except Exception as e:
                        results[item['id']] = {
                            'name': item['name'],
                            'unit': item['unit'],
                            'category': item['category'],
                            'category_name': item['category_name'],
                            'results': [],
                            'success': False,
                            'error': str(e)
                        }
                        print(f"[SELENIUM-NECESSITIES] ✗ Failed: {item['name']} - {e}")
            
            successful_items = len([r for r in results.values() if r.get('success', False)])
            print(f"[SELENIUM-NECESSITIES] Completed search: {successful_items}/{len(all_items)} items successful")
            
            self.search_completed.emit(results)
            
        except Exception as e:
            print(f"[SELENIUM-NECESSITIES] Critical error: {e}")
            self.search_error.emit(str(e))
