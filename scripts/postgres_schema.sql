-- PostgreSQL Schema for Grocery Price Tracker
-- This file contains the complete database schema

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Note: PostGIS extension requires separate installation
-- CREATE EXTENSION IF NOT EXISTS "postgis";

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
    store_id VARCHAR(255) NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    product_id VARCHAR(255) NOT NULL REFERENCES products(id) ON DELETE CASCADE,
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
    parent_id VARCHAR(255) REFERENCES categories(id) ON DELETE SET NULL,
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

-- Search history table
CREATE TABLE IF NOT EXISTS search_history (
    id SERIAL PRIMARY KEY,
    query VARCHAR(500) NOT NULL,
    results_count INTEGER,
    search_time DECIMAL(10,3),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id VARCHAR(255),
    metadata JSONB
);

-- Price history aggregation table
CREATE TABLE IF NOT EXISTS price_history (
    id SERIAL PRIMARY KEY,
    product_id VARCHAR(255) NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    store_id VARCHAR(255) NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    min_price DECIMAL(10,2),
    max_price DECIMAL(10,2),
    avg_price DECIMAL(10,2),
    price_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(product_id, store_id, date)
);

-- User preferences table
CREATE TABLE IF NOT EXISTS user_preferences (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    preference_key VARCHAR(100) NOT NULL,
    preference_value JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, preference_key)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_prices_store_product ON prices(store_id, product_id);
CREATE INDEX IF NOT EXISTS idx_prices_timestamp ON prices(timestamp);
CREATE INDEX IF NOT EXISTS idx_prices_product ON prices(product_id);
CREATE INDEX IF NOT EXISTS idx_prices_availability ON prices(availability);
CREATE INDEX IF NOT EXISTS idx_prices_promotion ON prices(promotion_end_date) WHERE promotion_end_date IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);
CREATE INDEX IF NOT EXISTS idx_products_brand ON products(brand);
CREATE INDEX IF NOT EXISTS idx_products_tags ON products USING GIN(tags);

CREATE INDEX IF NOT EXISTS idx_stores_location ON stores(longitude, latitude);
CREATE INDEX IF NOT EXISTS idx_stores_rating ON stores(rating);
CREATE INDEX IF NOT EXISTS idx_stores_features ON stores USING GIN(features);

CREATE INDEX IF NOT EXISTS idx_categories_parent ON categories(parent_id);
CREATE INDEX IF NOT EXISTS idx_categories_level ON categories(level);
CREATE INDEX IF NOT EXISTS idx_categories_necessity ON categories(is_basic_necessity);
CREATE INDEX IF NOT EXISTS idx_categories_active ON categories(is_active);

CREATE INDEX IF NOT EXISTS idx_search_history_timestamp ON search_history(timestamp);
CREATE INDEX IF NOT EXISTS idx_search_history_query ON search_history(query);

CREATE INDEX IF NOT EXISTS idx_price_history_date ON price_history(date);
CREATE INDEX IF NOT EXISTS idx_price_history_product ON price_history(product_id);
CREATE INDEX IF NOT EXISTS idx_price_history_store ON price_history(store_id);

CREATE INDEX IF NOT EXISTS idx_user_preferences_user ON user_preferences(user_id);
CREATE INDEX IF NOT EXISTS idx_user_preferences_key ON user_preferences(preference_key);

-- Create trigger function for updated_at columns
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_stores_updated_at BEFORE UPDATE ON stores
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_categories_updated_at BEFORE UPDATE ON categories
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_preferences_updated_at BEFORE UPDATE ON user_preferences
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create function to aggregate price history
CREATE OR REPLACE FUNCTION aggregate_price_history()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO price_history (product_id, store_id, date, min_price, max_price, avg_price, price_count)
    VALUES (
        NEW.product_id,
        NEW.store_id,
        NEW.timestamp::DATE,
        NEW.price,
        NEW.price,
        NEW.price,
        1
    )
    ON CONFLICT (product_id, store_id, date) DO UPDATE SET
        min_price = LEAST(price_history.min_price, NEW.price),
        max_price = GREATEST(price_history.max_price, NEW.price),
        avg_price = (
            SELECT AVG(price) 
            FROM prices 
            WHERE product_id = NEW.product_id 
            AND store_id = NEW.store_id 
            AND timestamp::DATE = NEW.timestamp::DATE
        ),
        price_count = (
            SELECT COUNT(*) 
            FROM prices 
            WHERE product_id = NEW.product_id 
            AND store_id = NEW.store_id 
            AND timestamp::DATE = NEW.timestamp::DATE
        );
    
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for price history aggregation
CREATE TRIGGER aggregate_price_history_trigger
    AFTER INSERT ON prices
    FOR EACH ROW EXECUTE FUNCTION aggregate_price_history();

-- Create view for current prices
CREATE OR REPLACE VIEW current_prices AS
SELECT DISTINCT ON (product_id, store_id)
    product_id,
    store_id,
    price,
    currency,
    timestamp,
    availability,
    unit_price,
    unit_type,
    quantity,
    discount_percentage,
    promotion_end_date,
    source
FROM prices
ORDER BY product_id, store_id, timestamp DESC;

-- Create view for cheapest prices
CREATE OR REPLACE VIEW cheapest_prices AS
SELECT 
    p.id as product_id,
    p.name as product_name,
    p.category,
    s.id as store_id,
    s.name as store_name,
    cp.price,
    cp.currency,
    cp.timestamp,
    cp.availability
FROM current_prices cp
JOIN products p ON cp.product_id = p.id
JOIN stores s ON cp.store_id = s.id
WHERE cp.availability = 'available'
ORDER BY cp.price;

-- Create view for price trends
CREATE OR REPLACE VIEW price_trends AS
SELECT 
    ph.product_id,
    p.name as product_name,
    ph.store_id,
    s.name as store_name,
    ph.date,
    ph.min_price,
    ph.max_price,
    ph.avg_price,
    ph.price_count,
    LAG(ph.avg_price) OVER (PARTITION BY ph.product_id, ph.store_id ORDER BY ph.date) as prev_avg_price,
    CASE 
        WHEN LAG(ph.avg_price) OVER (PARTITION BY ph.product_id, ph.store_id ORDER BY ph.date) IS NULL THEN NULL
        WHEN ph.avg_price > LAG(ph.avg_price) OVER (PARTITION BY ph.product_id, ph.store_id ORDER BY ph.date) THEN 'INCREASE'
        WHEN ph.avg_price < LAG(ph.avg_price) OVER (PARTITION BY ph.product_id, ph.store_id ORDER BY ph.date) THEN 'DECREASE'
        ELSE 'STABLE'
    END as price_trend
FROM price_history ph
JOIN products p ON ph.product_id = p.id
JOIN stores s ON ph.store_id = s.id
ORDER BY ph.product_id, ph.store_id, ph.date DESC;

-- Grant permissions (adjust as needed)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;

-- Create sample data insertion function
CREATE OR REPLACE FUNCTION insert_sample_data()
RETURNS VOID AS $$
BEGIN
    -- Insert categories
    INSERT INTO categories (id, name, description, is_basic_necessity) VALUES
    ('dairy', 'Dairy & Eggs', 'Dairy products and eggs', TRUE),
    ('meat', 'Meat & Poultry', 'Fresh meat and poultry', TRUE),
    ('fruits', 'Fresh Fruits', 'Fresh fruits', TRUE),
    ('vegetables', 'Fresh Vegetables', 'Fresh vegetables', TRUE),
    ('grains', 'Grains & Staples', 'Grains and staple foods', TRUE),
    ('oil', 'Cooking Oils', 'Cooking oils and fats', TRUE)
    ON CONFLICT (id) DO NOTHING;
    
    -- Insert stores
    INSERT INTO stores (id, name, url, location, phone, rating) VALUES
    ('lulu', 'Lulu Hypermarket', 'https://www.luluhypermarket.com', 'UAE', '+971-4-1234567', 4.2),
    ('carrefour', 'Carrefour', 'https://www.carrefouruae.com', 'UAE', '+971-4-2345678', 4.1),
    ('nesto', 'Nesto Hypermarket', 'https://www.nesto.com', 'UAE', '+971-4-3456789', 4.0),
    ('sharjah_coop', 'Sharjah Co-operative Society', 'https://www.sharjahcoop.ae', 'Sharjah', '+971-6-1234567', 4.0)
    ON CONFLICT (id) DO NOTHING;
    
    -- Insert products
    INSERT INTO products (id, name, category, description, unit) VALUES
    ('milk_1l', 'Fresh Milk Full Cream', 'dairy', 'Full cream fresh milk', '1 L'),
    ('eggs_30', 'White Eggs', 'dairy', 'White eggs 30 pieces', '30 pcs'),
    ('apples_1kg', 'Apples', 'fruits', 'Fresh red apples', '1 kg'),
    ('tomatoes_1kg', 'Tomatoes', 'vegetables', 'Fresh red tomatoes', '1 kg'),
    ('chicken_1kg', 'Whole Chicken', 'meat', 'Fresh whole chicken', '1 kg'),
    ('rice_5kg', 'Basmati Rice', 'grains', 'Premium basmati rice', '5 kg'),
    ('oil_1l', 'Sunflower Oil', 'oil', 'Refined sunflower oil', '1 L')
    ON CONFLICT (id) DO NOTHING;
END;
$$ LANGUAGE plpgsql;
