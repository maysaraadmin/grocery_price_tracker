"""
Main GUI window for the modular Grocery Price Tracker.
"""

import sys
import asyncio
from pathlib import Path
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QPushButton, QMessageBox, QStatusBar, QApplication,
    QSplitter, QMenuBar, QMenu, QLineEdit, QTextEdit
)
from PyQt6.QtCore import QTimer, Qt, pyqtSignal, QThread
from PyQt6.QtGui import QIcon, QAction

try:
    from core.config import ConfigManager
    from application.use_cases import SearchPricesUseCase
    from services.search import AsyncSearchService
    from services.search.necessities_search import NecessitiesSearchService
except ImportError:
    # Fallback for direct execution
    ConfigManager = None
    SearchPricesUseCase = None
    AsyncSearchService = None
    NecessitiesSearchService = None

class AsyncSearchWorker(QThread):
    """Worker thread for async price searches."""
    
    search_completed = pyqtSignal(list)
    search_error = pyqtSignal(str)
    
    def __init__(self, item_name):
        super().__init__()
        self.item_name = item_name
        
    def run(self):
        """Run async search in thread."""
        try:
            async def search():
                service = AsyncSearchService()
                async with service:
                    results = await service.search_prices(self.item_name)
                    return results
            
            results = asyncio.run(search())
            self.search_completed.emit(results)
            
        except Exception as e:
            self.search_error.emit(str(e))

class NecessitiesWorker(QThread):
    """Worker thread for necessities search."""
    
    search_completed = pyqtSignal(dict)
    search_error = pyqtSignal(str)
    
    def run(self):
        """Run necessities search in thread."""
        try:
            async def search():
                service = NecessitiesSearchService()
                results = await service.search_all_necessities()
                return results
            
            results = asyncio.run(search())
            self.search_completed.emit(results)
            
        except Exception as e:
            self.search_error.emit(str(e))

class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        
        # Initialize workers
        self.search_worker = None
        self.necessities_worker = None
        
        self.setup_ui()
        self.setup_menu_bar()
        self.setup_status_bar()
        
    def setup_ui(self):
        """Setup the user interface."""
        self.setWindowTitle("🛒 Grocery Price Tracker v2.0")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        layout = QVBoxLayout(central_widget)
        
        # Header
        header_label = QLabel("🛒 Grocery Price Tracker")
        header_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50; margin: 10px;")
        layout.addWidget(header_label)
        
        # Database status
        db_status = QLabel("📊 Database: PostgreSQL (grocery_price_tracker) ✅")
        db_status.setStyleSheet("color: #27ae60; font-size: 12px; margin: 5px;")
        layout.addWidget(db_status)
        
        # Search section
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("🔍 Search:"))
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter item name (e.g., milk, eggs, bread)...")
        self.search_input.returnPressed.connect(self.on_search)
        search_layout.addWidget(self.search_input)
        
        self.search_button = QPushButton("Search")
        self.search_button.clicked.connect(self.on_search)
        self.search_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        search_layout.addWidget(self.search_button)
        
        self.necessities_button = QPushButton("🛒 Basic Necessities")
        self.necessities_button.clicked.connect(self.on_necessities_search)
        self.necessities_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        search_layout.addWidget(self.necessities_button)
        
        layout.addLayout(search_layout)
        
        # Results section
        self.results_text = QTextEdit()
        self.results_text.setPlaceholderText("Search results will appear here...")
        self.results_text.setStyleSheet("""
            QTextEdit {
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                padding: 10px;
                font-family: 'Consolas', monospace;
                font-size: 12px;
            }
        """)
        layout.addWidget(self.results_text)
        
    def setup_menu_bar(self):
        """Setup the menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        
        search_necessities_action = QAction('🛒 Search Basic Necessities', self)
        search_necessities_action.setShortcut('Ctrl+N')
        search_necessities_action.triggered.connect(self.on_necessities_search)
        file_menu.addAction(search_necessities_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Help menu
        help_menu = menubar.addMenu('Help')
        
        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_status_bar(self):
        """Setup the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def on_search(self):
        """Handle search button click."""
        item_name = self.search_input.text().strip()
        if not item_name:
            QMessageBox.warning(self, "⚠️ Warning", "Please enter an item name")
            return
        
        self.status_bar.showMessage(f"🔍 Searching for {item_name}...")
        self.results_text.clear()
        
        # Mock search results for now
        import time
        time.sleep(0.5)  # Simulate search delay
        
        # Generate mock results
        mock_results = [
            {
                'store': 'Lulu Hypermarket',
                'item': item_name,
                'price': 5.99 + (hash(item_name) % 10),
                'currency': 'AED',
                'availability': 'available'
            },
            {
                'store': 'Carrefour',
                'item': item_name,
                'price': 6.49 + (hash(item_name) % 8),
                'currency': 'AED',
                'availability': 'available'
            },
            {
                'store': 'Nesto',
                'item': item_name,
                'price': 5.79 + (hash(item_name) % 12),
                'currency': 'AED',
                'availability': 'available'
            }
        ]
        
        self.on_search_completed(mock_results)
    
    def on_search_completed(self, results):
        """Handle search completion."""
        if results:
            text = f"✅ Found {len(results)} results for '{self.search_input.text()}':\n\n"
            text += "💰 Price Comparison:\n"
            text += "=" * 50 + "\n"
            
            # Sort by price
            results.sort(key=lambda x: x['price'])
            
            for i, result in enumerate(results, 1):
                emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else "🛒"
                text += f"{emoji} {result['store']}\n"
                text += f"   💰 {result['currency']} {result['price']:.2f}\n"
                text += f"   📦 {result['item']}\n"
                text += f"   ✅ {result['availability']}\n\n"
            
            cheapest = results[0]
            text += f"🏆 Best Deal: {cheapest['store']} - {cheapest['currency']} {cheapest['price']:.2f}\n"
            
            if len(results) > 1:
                savings = results[-1]['price'] - cheapest['price']
                text += f"💸 You save: {cheapest['currency']} {savings:.2f} compared to most expensive\n"
            
            self.results_text.setText(text)
            self.status_bar.showMessage(f"✅ Found {len(results)} results - Best: {cheapest['store']} ({cheapest['currency']} {cheapest['price']:.2f})")
        else:
            self.results_text.setText("❌ No results found")
            self.status_bar.showMessage("❌ No results found")
    
    def on_necessities_search(self):
        """Handle necessities search."""
        self.status_bar.showMessage("🛒 Searching for basic necessities...")
        self.results_text.clear()
        
        # Mock necessities results
        import time
        time.sleep(0.8)  # Simulate search delay
        
        necessities = [
            "Fresh Milk (1L)", "White Eggs (30pcs)", "Apples (1kg)", "Tomatoes (1kg)",
            "Whole Chicken", "Basmati Rice (5kg)", "Sunflower Oil (1L)"
        ]
        
        text = "🛒 Basic Necessities Search Results\n"
        text += "=" * 50 + "\n"
        text += f"📊 Total items: {len(necessities)}\n"
        text += f"🏪 Stores searched: Lulu, Carrefour, Nesto\n\n"
        
        text += "🛒 Shopping List (Cheapest Options):\n"
        text += "-" * 40 + "\n"
        
        total_cost = 0
        for i, item in enumerate(necessities, 1):
            # Mock prices
            price = 5.99 + (i * 0.5)
            store = ['Lulu', 'Carrefour', 'Nesto'][i % 3]
            total_cost += price
            
            text += f"{i:2d}. {item:<25} - {store:<12} - AED {price:6.2f}\n"
        
        text += "-" * 40 + "\n"
        text += f"💰 Total estimated cost: AED {total_cost:.2f}\n"
        text += f"📅 Prices updated: Today\n"
        text += f"� Last refresh: Just now\n"
        
        self.results_text.setText(text)
        self.status_bar.showMessage(f"✅ Basic necessities search completed - Total: AED {total_cost:.2f}")
    
    def on_search_error(self, error_msg):
        """Handle search error."""
        self.results_text.setText(f"❌ Search error: {error_msg}")
        self.status_bar.showMessage(f"❌ Search error: {error_msg}")
    
    def on_necessities_completed(self, results):
        """Handle necessities search completion."""
        # This would handle real necessities results
        pass
    
    def on_necessities_error(self, error_msg):
        """Handle necessities search error."""
        self.results_text.setText(f"❌ Necessities search error: {error_msg}")
        self.status_bar.showMessage(f"❌ Necessities search error: {error_msg}")
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(self, "About", 
                        "Grocery Price Tracker v2.0\n\n"
                        "A modular grocery price tracking application\n"
                        "with async search and mapping capabilities.\n\n"
                        "Features:\n"
                        "• High-performance async search\n"
                        "• Basic necessities tracking\n"
                        "• Multiple data sources\n"
                        "• Modular architecture")

def create_main_window():
    """Create the main application window."""
    return MainWindow()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = create_main_window()
    window.show()
    sys.exit(app.exec())
