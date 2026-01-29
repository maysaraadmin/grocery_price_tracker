"""
Script to create PostgreSQL database for Grocery Price Tracker.
"""

import psycopg2
from psycopg2 import sql
import sys
from pathlib import Path

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'user': 'postgres',
    'password': 'postgres',
    'database': 'postgres'  # Connect to default database first
}

TARGET_DB_NAME = 'grocery_price_tracker'

def create_database():
    """Create the PostgreSQL database."""
    try:
        # Connect to PostgreSQL server
        print("🔌 Connecting to PostgreSQL server...")
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database already exists
        cursor.execute(
            sql.SQL("SELECT 1 FROM pg_database WHERE datname = %s"),
            [TARGET_DB_NAME]
        )
        exists = cursor.fetchone()
        
        if exists:
            print(f"✅ Database '{TARGET_DB_NAME}' already exists")
        else:
            # Create database
            print(f"📝 Creating database '{TARGET_DB_NAME}'...")
            cursor.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(TARGET_DB_NAME)
                )
            )
            print(f"✅ Database '{TARGET_DB_NAME}' created successfully")
        
        cursor.close()
        conn.close()
        
        # Test connection to new database
        print(f"🔍 Testing connection to '{TARGET_DB_NAME}'...")
        test_config = DB_CONFIG.copy()
        test_config['database'] = TARGET_DB_NAME
        
        conn = psycopg2.connect(**test_config)
        cursor = conn.cursor()
        
        # Test query
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"✅ Connected successfully!")
        print(f"📊 PostgreSQL version: {version}")
        
        cursor.close()
        conn.close()
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Connection error: {e}")
        print("💡 Please ensure:")
        print("   - PostgreSQL is running")
        print("   - Username and password are correct")
        print("   - PostgreSQL accepts connections on localhost:5432")
        return False
    
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False

def create_tables():
    """Create database tables."""
    try:
        # Connect to the created database
        config = DB_CONFIG.copy()
        config['database'] = TARGET_DB_NAME
        
        print("🔌 Connecting to database to create tables...")
        conn = psycopg2.connect(**config)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Read table creation SQL
        sql_file = Path(__file__).parent / "postgres_schema.sql"
        
        if sql_file.exists():
            print("📝 Creating tables from schema file...")
            with open(sql_file, 'r') as f:
                schema_sql = f.read()
            
            # Execute schema
            cursor.execute(schema_sql)
            print("✅ Tables created successfully")
        else:
            print("⚠️ Schema file not found, creating tables manually...")
            
            # Create tables manually
            tables_sql = """
            -- Products table
            CREATE TABLE IF NOT EXISTS products (
                id VARCHAR(255) PRIMARY KEY,
                name VARCHAR(500) NOT NULL,
                category VARCHAR(100) NOT NULL,
                description TEXT,
                brand VARCHAR(200),
                unit VARCHAR(50),
                barcode VARCHAR(100),
                image_url TEXT,
                tags TEXT[],
                metadata JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- Stores table
            CREATE TABLE IF NOT EXISTS stores (
                id VARCHAR(255) PRIMARY KEY,
                name VARCHAR(500) NOT NULL,
                url VARCHAR(1000) NOT NULL,
                location VARCHAR(500),
                phone VARCHAR(50),
                rating DECIMAL(3,2),
                latitude DECIMAL(10,8),
                longitude DECIMAL(11,8),
                features TEXT[],
                metadata JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- Prices table
            CREATE TABLE IF NOT EXISTS prices (
                id SERIAL PRIMARY KEY,
                store_id VARCHAR(255) NOT NULL REFERENCES stores(id),
                product_id VARCHAR(255) NOT NULL REFERENCES products(id),
                price DECIMAL(10,2) NOT NULL,
                currency VARCHAR(3) DEFAULT 'AED',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                url TEXT,
                availability VARCHAR(50),
                unit_price DECIMAL(10,2),
                unit_type VARCHAR(50),
                quantity DECIMAL(10,2),
                discount_percentage DECIMAL(5,2),
                promotion_end_date TIMESTAMP,
                source VARCHAR(100),
                metadata JSONB
            );
            
            -- Categories table
            CREATE TABLE IF NOT EXISTS categories (
                id VARCHAR(255) PRIMARY KEY,
                name VARCHAR(500) NOT NULL,
                description TEXT,
                parent_id VARCHAR(255) REFERENCES categories(id),
                level INTEGER DEFAULT 0,
                is_basic_necessity BOOLEAN DEFAULT FALSE,
                icon VARCHAR(100),
                color VARCHAR(20),
                tags TEXT[],
                metadata JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            );
            
            -- Create indexes
            CREATE INDEX IF NOT EXISTS idx_prices_store_product ON prices(store_id, product_id);
            CREATE INDEX IF NOT EXISTS idx_prices_timestamp ON prices(timestamp);
            CREATE INDEX IF NOT EXISTS idx_prices_product ON prices(product_id);
            CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
            CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);
            CREATE INDEX IF NOT EXISTS idx_stores_location ON stores USING GIST(ST_Point(longitude, latitude));
            CREATE INDEX IF NOT EXISTS idx_categories_parent ON categories(parent_id);
            CREATE INDEX IF NOT EXISTS idx_categories_level ON categories(level);
            
            -- Create trigger for updated_at
            CREATE OR REPLACE FUNCTION update_updated_at_column()
            RETURNS TRIGGER AS $$
            BEGIN
                NEW.updated_at = CURRENT_TIMESTAMP;
                RETURN NEW;
            END;
            $$ language 'plpgsql';
            
            CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
                FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
            
            CREATE TRIGGER update_stores_updated_at BEFORE UPDATE ON stores
                FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
            
            CREATE TRIGGER update_categories_updated_at BEFORE UPDATE ON categories
                FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
            """
            
            cursor.execute(tables_sql)
            print("✅ Tables created successfully")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def insert_sample_data():
    """Insert sample data for testing."""
    try:
        config = DB_CONFIG.copy()
        config['database'] = TARGET_DB_NAME
        
        print("📝 Inserting sample data...")
        conn = psycopg2.connect(**config)
        cursor = conn.cursor()
        
        # Insert sample categories
        categories = [
            ('dairy', 'Dairy & Eggs', 'Dairy products and eggs', None, 0, True),
            ('meat', 'Meat & Poultry', 'Fresh meat and poultry', None, 0, True),
            ('fruits', 'Fresh Fruits', 'Fresh fruits', None, 0, True),
            ('vegetables', 'Fresh Vegetables', 'Fresh vegetables', None, 0, True),
            ('grains', 'Grains & Staples', 'Grains and staple foods', None, 0, True),
            ('oil', 'Cooking Oils', 'Cooking oils and fats', None, 0, True)
        ]
        
        cursor.executemany("""
            INSERT INTO categories (id, name, description, parent_id, level, is_basic_necessity)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, categories)
        
        # Insert sample stores
        stores = [
            ('lulu', 'Lulu Hypermarket', 'https://www.luluhypermarket.com', 'UAE', '+971-4-1234567', 4.2),
            ('carrefour', 'Carrefour', 'https://www.carrefouruae.com', 'UAE', '+971-4-2345678', 4.1),
            ('nesto', 'Nesto Hypermarket', 'https://www.nesto.com', 'UAE', '+971-4-3456789', 4.0)
        ]
        
        cursor.executemany("""
            INSERT INTO stores (id, name, url, location, phone, rating)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, stores)
        
        # Insert sample products
        products = [
            ('milk_1l', 'Fresh Milk Full Cream', 'dairy', 'Full cream fresh milk', 'Lulu', '1 L'),
            ('eggs_30', 'White Eggs', 'dairy', 'White eggs 30 pieces', 'Lulu', '30 pcs'),
            ('apples_1kg', 'Apples', 'fruits', 'Fresh red apples', None, '1 kg'),
            ('tomatoes_1kg', 'Tomatoes', 'vegetables', 'Fresh red tomatoes', None, '1 kg')
        ]
        
        cursor.executemany("""
            INSERT INTO products (id, name, category, description, brand, unit)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, products)
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("✅ Sample data inserted successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error inserting sample data: {e}")
        return False

def main():
    """Main function to set up PostgreSQL database."""
    print("🗄️  PostgreSQL Database Setup for Grocery Price Tracker")
    print("=" * 60)
    
    # Step 1: Create database
    if not create_database():
        print("❌ Database creation failed")
        sys.exit(1)
    
    # Step 2: Create tables
    if not create_tables():
        print("❌ Table creation failed")
        sys.exit(1)
    
    # Step 3: Insert sample data
    if not insert_sample_data():
        print("❌ Sample data insertion failed")
        sys.exit(1)
    
    print("\n🎉 PostgreSQL database setup completed successfully!")
    print(f"📊 Database: {TARGET_DB_NAME}")
    print(f"🔗 Connection: postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{TARGET_DB_NAME}")
    print("\n💡 Next steps:")
    print("   1. Update config/settings.yaml to use PostgreSQL")
    print("   2. Install psycopg2-binary: pip install psycopg2-binary")
    print("   3. Run the application: python main.py")

if __name__ == "__main__":
    main()
