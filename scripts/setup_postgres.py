"""
Quick setup script for PostgreSQL database.
"""

import sys
import subprocess
from pathlib import Path

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing PostgreSQL dependencies...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "psycopg2-binary"
        ])
        print("✅ psycopg2-binary installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install psycopg2-binary: {e}")
        return False

def create_database():
    """Create the PostgreSQL database."""
    print("🗄️  Creating PostgreSQL database...")
    
    try:
        # Run the database creation script
        script_path = Path(__file__).parent / "create_postgres_database.py"
        subprocess.check_call([sys.executable, str(script_path)])
        print("✅ Database created successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create database: {e}")
        return False

def test_connection():
    """Test database connection."""
    print("🔍 Testing database connection...")
    
    try:
        import psycopg2
        
        # Test connection
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="grocery_price_tracker",
            user="postgres",
            password="postgres"
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM products;")
        count = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        print(f"✅ Connection successful! Found {count} products in database")
        return True
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def main():
    """Main setup function."""
    print("🚀 PostgreSQL Setup for Grocery Price Tracker")
    print("=" * 50)
    
    # Step 1: Install dependencies
    if not install_dependencies():
        print("❌ Setup failed at dependency installation")
        sys.exit(1)
    
    # Step 2: Create database
    if not create_database():
        print("❌ Setup failed at database creation")
        sys.exit(1)
    
    # Step 3: Test connection
    if not test_connection():
        print("❌ Setup failed at connection test")
        sys.exit(1)
    
    print("\n🎉 PostgreSQL setup completed successfully!")
    print("\n💡 Your database is ready:")
    print("   📊 Database: grocery_price_tracker")
    print("   👤 User: postgres")
    print("   🔐 Password: postgres")
    print("   🌐 Host: localhost:5432")
    print("\n🚀 You can now run the application:")
    print("   python main.py")

if __name__ == "__main__":
    main()
