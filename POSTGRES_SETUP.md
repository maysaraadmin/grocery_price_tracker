# 🗄️ PostgreSQL Database Setup Guide

## 📋 Overview

This guide helps you set up a PostgreSQL database for the Grocery Price Tracker application. PostgreSQL provides better performance, scalability, and features compared to SQLite for production use.

## 🚀 Quick Setup

### **Prerequisites**
- PostgreSQL installed and running on localhost:5432
- Username: `postgres`
- Password: `postgres`
- Python 3.10+

### **Step 1: Install Dependencies**
```bash
# Install PostgreSQL Python driver
pip install psycopg2-binary

# Or install all dependencies
pip install -r requirements.txt
```

### **Step 2: Run Setup Script**
```bash
# Quick setup (installs dependencies and creates database)
python scripts/setup_postgres.py

# Or run database creation only
python scripts/create_postgres_database.py
```

### **Step 3: Verify Setup**
```bash
# Test database connection
python -c "
import psycopg2
conn = psycopg2.connect(
    host='localhost',
    port=5432,
    database='grocery_price_tracker',
    user='postgres',
    password='postgres'
)
print('✅ PostgreSQL connection successful!')
conn.close()
"
```

## 📊 Database Schema

### **Tables Created**

#### **Products**
```sql
CREATE TABLE products (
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
```

#### **Stores**
```sql
CREATE TABLE stores (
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
```

#### **Prices**
```sql
CREATE TABLE prices (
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
```

#### **Categories**
```sql
CREATE TABLE categories (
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
```

### **Indexes for Performance**
```sql
-- Price lookup indexes
CREATE INDEX idx_prices_store_product ON prices(store_id, product_id);
CREATE INDEX idx_prices_timestamp ON prices(timestamp);
CREATE INDEX idx_prices_availability ON prices(availability);

-- Product search indexes
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_name ON products(name);
CREATE INDEX idx_products_tags ON products USING GIN(tags);

-- Store location index
CREATE INDEX idx_stores_location ON stores USING GIST(ST_Point(longitude, latitude));
```

### **Views for Common Queries**
```sql
-- Current prices view
CREATE VIEW current_prices AS
SELECT DISTINCT ON (product_id, store_id)
    product_id, store_id, price, currency, timestamp, availability
FROM prices
ORDER BY product_id, store_id, timestamp DESC;

-- Cheapest prices view
CREATE VIEW cheapest_prices AS
SELECT p.id as product_id, p.name as product_name, p.category,
       s.id as store_id, s.name as store_name, cp.price, cp.currency
FROM current_prices cp
JOIN products p ON cp.product_id = p.id
JOIN stores s ON cp.store_id = s.id
WHERE cp.availability = 'available'
ORDER BY cp.price;
```

## ⚙️ Configuration

### **Database Configuration**
Update `config/settings.yaml`:

```yaml
database:
  type: "postgresql"
  host: "localhost"
  port: 5432
  database: "grocery_price_tracker"
  user: "postgres"
  password: "postgres"
  backup_enabled: true
  backup_interval: 3600
  connection_timeout: 30
```

### **Environment Variables**
You can also use environment variables:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=grocery_price_tracker
export DB_USER=postgres
export DB_PASSWORD=postgres
```

## 🔧 Database Operations

### **Connection Management**
```python
from infrastructure.database import PostgreSQLConnection

# Create connection
db = PostgreSQLConnection(
    host="localhost",
    port=5432,
    database="grocery_price_tracker",
    user="postgres",
    password="postgres"
)

# Connect and use
await db.connect()
results = await db.execute_query("SELECT * FROM products LIMIT 10")
await db.disconnect()
```

### **Insert Data**
```python
# Insert product
await db.insert("products", {
    "id": "milk_1l",
    "name": "Fresh Milk Full Cream",
    "category": "dairy",
    "unit": "1 L"
})

# Insert price
await db.insert("prices", {
    "store_id": "lulu",
    "product_id": "milk_1l",
    "price": 5.99,
    "currency": "AED"
})
```

### **Query Data**
```python
# Get current prices for a product
results = await db.execute_query("""
    SELECT p.name, s.name as store, cp.price, cp.timestamp
    FROM current_prices cp
    JOIN products p ON cp.product_id = p.id
    JOIN stores s ON cp.store_id = s.id
    WHERE cp.product_id = %s
    ORDER BY cp.price
""", {"product_id": "milk_1l"})
```

### **Update Data**
```python
# Update product
await db.update("products", 
    {"name": "Updated Product Name"},
    {"id": "milk_1l"}
)
```

### **Delete Data**
```python
# Delete old prices
await db.execute_query("""
    DELETE FROM prices 
    WHERE timestamp < NOW() - INTERVAL '30 days'
""")
```

## 📈 Performance Optimization

### **Connection Pooling**
```python
from psycopg2 import pool

# Create connection pool
connection_pool = psycopg2.pool.ThreadedConnectionPool(
    minconn=5,
    maxconn=20,
    host="localhost",
    database="grocery_price_tracker",
    user="postgres",
    password="postgres"
)
```

### **Batch Operations**
```python
# Batch insert
data = [
    {"id": "product1", "name": "Product 1"},
    {"id": "product2", "name": "Product 2"}
]

await db.execute_batch("""
    INSERT INTO products (id, name) VALUES (%(id)s, %(name)s)
""", data)
```

### **Query Optimization**
```python
# Use EXPLAIN ANALYZE to optimize queries
results = await db.execute_query("""
    EXPLAIN ANALYZE
    SELECT p.name, s.name, cp.price
    FROM current_prices cp
    JOIN products p ON cp.product_id = p.id
    JOIN stores s ON cp.store_id = s.id
    WHERE p.category = %s
    ORDER BY cp.price
    LIMIT 10
""", {"category": "dairy"})
```

## 🔍 Monitoring & Maintenance

### **Database Statistics**
```python
# Get table statistics
stats = await db.get_table_stats()
print(f"Products table: {stats.get('products', {})}")

# Get database size
size_info = await db.get_database_size()
print(f"Database size: {size_info.get('pretty_size')}")
```

### **Backup Database**
```python
# Create backup
await db.backup("backups/grocery_tracker_backup.sql")
```

### **Vacuum and Analyze**
```python
# Optimize database
await db.vacuum()
```

### **Health Check**
```python
# Check database health
info = await db.get_connection_info()
if info['is_connected']:
    print("✅ Database is healthy")
else:
    print("❌ Database connection failed")
```

## 🛠️ Troubleshooting

### **Common Issues**

#### **Connection Failed**
```bash
# Check if PostgreSQL is running
pg_ctl status

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### **Permission Denied**
```sql
-- Grant permissions in PostgreSQL
GRANT ALL PRIVILEGES ON DATABASE grocery_price_tracker TO postgres;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
```

#### **Port Already in Use**
```bash
# Check what's using port 5432
netstat -tulpn | grep 5432

# Change PostgreSQL port in postgresql.conf
# port = 5433
```

### **Debug Connection**
```python
import psycopg2
try:
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="grocery_price_tracker",
        user="postgres",
        password="postgres",
        connect_timeout=10
    )
    print("✅ Connection successful")
    conn.close()
except psycopg2.OperationalError as e:
    print(f"❌ Connection failed: {e}")
```

## 🚀 Production Deployment

### **Security Best Practices**
```yaml
# Use environment variables for production
database:
  type: "postgresql"
  host: "${DB_HOST}"
  port: "${DB_PORT}"
  database: "${DB_NAME}"
  user: "${DB_USER}"
  password: "${DB_PASSWORD}"
  sslmode: "require"
  sslcert: "/path/to/client-cert.pem"
  sslkey: "/path/to/client-key.pem"
  sslrootcert: "/path/to/ca-cert.pem"
```

### **Connection Pool Settings**
```python
# Production connection pool
pool = psycopg2.pool.ThreadedConnectionPool(
    minconn=10,
    maxconn=50,
    host="your-db-host",
    database="grocery_price_tracker",
    user="app_user",
    password="secure_password",
    sslmode="require"
)
```

### **Monitoring Setup**
```python
# Database health monitoring
async def health_check():
    db = PostgreSQLConnection()
    try:
        await db.connect()
        stats = await db.get_table_stats()
        size = await db.get_database_size()
        
        return {
            "status": "healthy",
            "tables": stats,
            "size": size
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
    finally:
        await db.disconnect()
```

## 📚 Additional Resources

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)
- [Database Performance Tuning](https://wiki.postgresql.org/wiki/Tuning_Your_PostgreSQL_Server)
- [PostgreSQL Best Practices](https://github.com/psycopg/psycopg2/wiki/Usage)

---

## 🎉 Next Steps

1. ✅ **Run setup script**: `python scripts/setup_postgres.py`
2. ✅ **Verify connection**: Test with provided code
3. ✅ **Update configuration**: Ensure settings.yaml is correct
4. ✅ **Run application**: `python main.py`
5. ✅ **Monitor performance**: Use built-in monitoring tools

Your PostgreSQL database is now ready for the Grocery Price Tracker! 🛒
