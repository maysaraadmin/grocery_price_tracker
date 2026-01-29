"""
Main application entry point for the Grocery Price Tracker.
"""

import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """Main entry point."""
    try:
        # Import PyQt6
        from PyQt6.QtWidgets import QApplication
        
        # Enable console output flushing
        import sys
        sys.stdout.reconfigure(line_buffering=True)
        
        print("🚀 Starting Grocery Price Tracker v2.0")
        print("📊 Database: PostgreSQL (grocery_price_tracker)")
        print("🖥️  GUI: PyQt6")
        print("=" * 50)
        print("📝 Console logging enabled - you will see search progress below:")
        print("=" * 50)
        
        # Create QApplication
        app = QApplication(sys.argv)
        app.setApplicationName("Grocery Price Tracker")
        app.setApplicationVersion("2.0")
        
        # Import and create main window
        print("[MAIN] Importing main window...")
        from presentation.gui.main_window import create_main_window
        print("[MAIN] Creating main window...")
        window = create_main_window()
        
        if window is None:
            raise Exception("Failed to create main window - window is None")
        
        print("[MAIN] Showing window...")
        # Show window
        window.show()
        print("✅ Application started successfully!")
        print("🛒 Grocery Price Tracker is running...")
        print("💡 Use the search bar to find grocery items")
        print("🛒 Click 'Basic Necessities' for essential items")
        print("📝 Search progress will appear below:")
        print("=" * 50)
        
        # Run the application
        return app.exec()
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("\n💡 Please install required dependencies:")
        print("   pip install PyQt6 PyQt6-WebEngine aiohttp psycopg2-binary PyYAML")
        return 1
        
    except Exception as e:
        print(f"❌ Application error: {e}")
        import traceback
        traceback.print_exc()
        print("\n💡 Please check:")
        print("   - PostgreSQL is running on localhost:5432")
        print("   - Database 'grocery_price_tracker' exists")
        print("   - All dependencies are installed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
