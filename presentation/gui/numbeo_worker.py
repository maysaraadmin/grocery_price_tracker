"""
Numbeo worker thread for Dubai food price searches.
"""

import sys
import time
from pathlib import Path
from PyQt6.QtCore import QThread, pyqtSignal

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from services.search.numbeo_search import NumbeoSearchService

class NumbeoSearchWorker(QThread):
    """Worker thread for Numbeo price searches."""
    
    search_completed = pyqtSignal(list)
    search_error = pyqtSignal(str)
    
    def __init__(self, item_name):
        super().__init__()
        self.item_name = item_name
        
    def run(self):
        """Run Numbeo search in thread."""
        try:
            print(f"[NUMBEO-WORKER] Starting Numbeo search for: {self.item_name}")
            
            numbeo_service = NumbeoSearchService()
            result = numbeo_service.search_item_price(self.item_name)
            
            if result:
                print(f"[NUMBEO-WORKER] Found Numbeo result: {result['item']} - AED {result['price']}")
                self.search_completed.emit([result])
            else:
                print(f"[NUMBEO-WORKER] No Numbeo result found for: {self.item_name}")
                self.search_completed.emit([])
                
        except Exception as e:
            print(f"[NUMBEO-WORKER] Numbeo search failed: {e}")
            self.search_error.emit(str(e))

class NumbeoNecessitiesWorker(QThread):
    """Worker thread for Numbeo necessities search."""
    
    search_completed = pyqtSignal(dict)
    search_error = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        
    def run(self):
        """Run Numbeo necessities search."""
        try:
            import json
            
            print("[NUMBEO-NECESSITIES] Starting Numbeo search for basic necessities...")
            
            # Load configuration
            config_path = Path(__file__).parent.parent.parent / 'basic_necessities_config.json'
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            print(f"[NUMBEO-NECESSITIES] Loaded configuration with {len(config)} categories")
            
            # Get Numbeo prices
            numbeo_service = NumbeoSearchService()
            results = numbeo_service.get_all_necessities_prices(config)
            
            successful_items = len([r for r in results.values() if r.get('success', False)])
            print(f"[NUMBEO-NECESSITIES] Numbeo search completed: {successful_items}/{len(results)} items successful")
            
            self.search_completed.emit(results)
            
        except Exception as e:
            print(f"[NUMBEO-NECESSITIES] Numbeo search failed: {e}")
            self.search_error.emit(str(e))

class NumbeoStatisticsWorker(QThread):
    """Worker thread for Numbeo price statistics."""
    
    statistics_completed = pyqtSignal(dict)
    statistics_error = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        
    def run(self):
        """Run Numbeo statistics search."""
        try:
            print("[NUMBEO-STATISTICS] Getting Numbeo price statistics...")
            
            numbeo_service = NumbeoSearchService()
            statistics = numbeo_service.get_price_statistics()
            
            if statistics:
                print(f"[NUMBEO-STATISTICS] Got statistics for {statistics['total_items']} items")
                self.statistics_completed.emit(statistics)
            else:
                print("[NUMBEO-STATISTICS] No statistics available")
                self.statistics_completed.emit({})
                
        except Exception as e:
            print(f"[NUMBEO-STATISTICS] Statistics search failed: {e}")
            self.statistics_error.emit(str(e))
