-- TideeUp Database Initialization Script
-- This script creates the database schema and populates it with initial data

-- Enable PostGIS extension for spatial queries (if available)
-- CREATE EXTENSION IF NOT EXISTS postgis;

-- Create database (run this separately if needed)
-- CREATE DATABASE tideup_db;

-- Connect to the database
-- \c tideup_db;

-- Create dorms table with sample data
CREATE TABLE IF NOT EXISTS dorms (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    university_id INTEGER DEFAULT 1
);

-- Insert sample dorm data (example coordinates for a fictional university)
INSERT INTO dorms (name, latitude, longitude, university_id) VALUES
('Johnson Hall', 40.7128, -74.0060, 1),
('President 1', 40.7130, -74.0058, 1),
('President 2', 40.7132, -74.0056, 1),
('Ridgecrest A', 40.7126, -74.0062, 1),
('Ridgecrest B', 40.7124, -74.0064, 1),
('Maple Hall', 40.7134, -74.0054, 1),
('Oak Hall', 40.7136, -74.0052, 1),
('Pine Hall', 40.7138, -74.0050, 1),
('Cedar Hall', 40.7140, -74.0048, 1),
('Elm Hall', 40.7142, -74.0046, 1),
('Off-Campus', 40.7144, -74.0044, 1)
ON CONFLICT (id) DO NOTHING;

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    dorm_id INTEGER REFERENCES dorms(id),
    role VARCHAR(50) NOT NULL,
    reputation_score INTEGER DEFAULT 0,
    total_donations INTEGER DEFAULT 0,
    total_claims INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create sales_products table
CREATE TABLE IF NOT EXISTS sales_products (
    id SERIAL PRIMARY KEY,
    seller_id INTEGER REFERENCES users(id),
    dorm_id INTEGER REFERENCES dorms(id),
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    category VARCHAR(100) NOT NULL,
    condition VARCHAR(50) NOT NULL,
    image_url VARCHAR(500),
    preferred_meeting_location VARCHAR(255),
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create tideup_items table
CREATE TABLE IF NOT EXISTS tideup_items (
    id SERIAL PRIMARY KEY,
    donor_id INTEGER REFERENCES users(id),
    dorm_id INTEGER REFERENCES dorms(id),
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    condition VARCHAR(50) NOT NULL,
    image_url VARCHAR(500),
    status VARCHAR(50) DEFAULT 'available',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    claimed_by INTEGER REFERENCES users(id),
    claimed_at TIMESTAMP WITH TIME ZONE
);

-- Create sales_orders table
CREATE TABLE IF NOT EXISTS sales_orders (
    id SERIAL PRIMARY KEY,
    buyer_id INTEGER REFERENCES users(id),
    sales_product_id INTEGER REFERENCES sales_products(id),
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Create reputation_events table
CREATE TABLE IF NOT EXISTS reputation_events (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    event_type VARCHAR(50) NOT NULL,
    points INTEGER NOT NULL,
    tideup_item_id INTEGER REFERENCES tideup_items(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create user_badges table
CREATE TABLE IF NOT EXISTS user_badges (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    badge_type VARCHAR(50) NOT NULL,
    earned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create messages table
CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    sender_id INTEGER REFERENCES users(id),
    order_id INTEGER REFERENCES sales_orders(id),
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create leaderboard_cache table
CREATE TABLE IF NOT EXISTS leaderboard_cache (
    id SERIAL PRIMARY KEY,
    dorm_id INTEGER REFERENCES dorms(id),
    user_id INTEGER REFERENCES users(id),
    rank INTEGER NOT NULL,
    score INTEGER NOT NULL,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_dorm_id ON users(dorm_id);
CREATE INDEX IF NOT EXISTS idx_sales_products_seller_id ON sales_products(seller_id);
CREATE INDEX IF NOT EXISTS idx_sales_products_dorm_id ON sales_products(dorm_id);
CREATE INDEX IF NOT EXISTS idx_sales_products_status ON sales_products(status);
CREATE INDEX IF NOT EXISTS idx_tideup_items_donor_id ON tideup_items(donor_id);
CREATE INDEX IF NOT EXISTS idx_tideup_items_dorm_id ON tideup_items(dorm_id);
CREATE INDEX IF NOT EXISTS idx_tideup_items_status ON tideup_items(status);
CREATE INDEX IF NOT EXISTS idx_tideup_items_expires_at ON tideup_items(expires_at);
CREATE INDEX IF NOT EXISTS idx_sales_orders_buyer_id ON sales_orders(buyer_id);
CREATE INDEX IF NOT EXISTS idx_sales_orders_product_id ON sales_orders(sales_product_id);
CREATE INDEX IF NOT EXISTS idx_reputation_events_user_id ON reputation_events(user_id);
CREATE INDEX IF NOT EXISTS idx_user_badges_user_id ON user_badges(user_id);
CREATE INDEX IF NOT EXISTS idx_messages_order_id ON messages(order_id);
CREATE INDEX IF NOT EXISTS idx_leaderboard_cache_dorm_id ON leaderboard_cache(dorm_id);
CREATE INDEX IF NOT EXISTS idx_leaderboard_cache_rank ON leaderboard_cache(rank);

-- Create spatial index for dorms (if PostGIS is available)
-- CREATE INDEX IF NOT EXISTS idx_dorms_location ON dorms USING GIST (ST_Point(longitude, latitude));

-- Insert sample users for testing
INSERT INTO users (email, password_hash, name, dorm_id, role) VALUES
('john.doe@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8KzKz2K', 'John Doe', 1, 'buyer'),
('jane.smith@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8KzKz2K', 'Jane Smith', 2, 'seller'),
('mike.johnson@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8KzKz2K', 'Mike Johnson', 3, 'donor'),
('sarah.wilson@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8KzKz2K', 'Sarah Wilson', 1, 'receiver'),
('alex.brown@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/8KzKz2K', 'Alex Brown', 4, 'buyer')
ON CONFLICT (email) DO NOTHING;

-- Insert sample sales products
INSERT INTO sales_products (seller_id, dorm_id, title, description, price, category, condition, image_url) VALUES
(2, 2, 'Calculus Textbook', 'Used calculus textbook in good condition. No highlighting or writing.', 45.00, 'Textbooks', 'good', 'https://example.com/calc-book.jpg'),
(2, 2, 'MacBook Pro', '2019 MacBook Pro 13-inch. Great condition, battery life is excellent.', 800.00, 'Electronics', 'like_new', 'https://example.com/macbook.jpg'),
(1, 1, 'Desk Lamp', 'LED desk lamp with adjustable brightness. Perfect for studying.', 25.00, 'Home & Kitchen', 'good', 'https://example.com/lamp.jpg'),
(3, 3, 'Bike', 'Mountain bike in fair condition. Needs new tires but otherwise works well.', 120.00, 'Sports & Recreation', 'fair', 'https://example.com/bike.jpg')
ON CONFLICT (id) DO NOTHING;

-- Insert sample TideeUp items
INSERT INTO tideup_items (donor_id, dorm_id, title, description, category, condition, expires_at) VALUES
(3, 3, 'Old Textbooks', 'Collection of old textbooks from last semester. Free to good home!', 'Textbooks', 'good', CURRENT_TIMESTAMP + INTERVAL '48 hours'),
(4, 1, 'Coffee Maker', 'Small coffee maker that I no longer need. Works perfectly.', 'Home & Kitchen', 'good', CURRENT_TIMESTAMP + INTERVAL '48 hours'),
(3, 3, 'Winter Clothes', 'Winter jacket and sweaters. Moving and can''t take everything.', 'Clothing', 'good', CURRENT_TIMESTAMP + INTERVAL '48 hours'),
(1, 1, 'School Supplies', 'Extra notebooks, pens, and highlighters. Help yourself!', 'School Supplies', 'new', CURRENT_TIMESTAMP + INTERVAL '48 hours')
ON CONFLICT (id) DO NOTHING;

-- Insert sample reputation events
INSERT INTO reputation_events (user_id, event_type, points, tideup_item_id) VALUES
(3, 'donated', 5, 1),
(4, 'donated', 5, 2),
(3, 'donated', 5, 3),
(1, 'donated', 5, 4)
ON CONFLICT (id) DO NOTHING;

-- Update user reputation scores
UPDATE users SET reputation_score = 10, total_donations = 2 WHERE id = 3;
UPDATE users SET reputation_score = 5, total_donations = 1 WHERE id = 4;
UPDATE users SET reputation_score = 5, total_donations = 1 WHERE id = 1;

-- Insert sample badges
INSERT INTO user_badges (user_id, badge_type) VALUES
(3, 'first_donation'),
(4, 'first_donation'),
(1, 'first_donation')
ON CONFLICT (id) DO NOTHING;

-- Create a function to clean up expired TideeUp items
CREATE OR REPLACE FUNCTION cleanup_expired_tideup_items()
RETURNS INTEGER AS $$
DECLARE
    expired_count INTEGER;
BEGIN
    UPDATE tideup_items 
    SET status = 'expired' 
    WHERE status = 'available' 
    AND expires_at <= CURRENT_TIMESTAMP;
    
    GET DIAGNOSTICS expired_count = ROW_COUNT;
    RETURN expired_count;
END;
$$ LANGUAGE plpgsql;

-- Create a function to update leaderboard cache
CREATE OR REPLACE FUNCTION update_leaderboard_cache(dorm_id_param INTEGER)
RETURNS VOID AS $$
BEGIN
    -- Clear existing cache for this dorm
    DELETE FROM leaderboard_cache WHERE dorm_id = dorm_id_param;
    
    -- Insert new cache entries
    INSERT INTO leaderboard_cache (dorm_id, user_id, rank, score)
    SELECT 
        dorm_id_param,
        u.id,
        ROW_NUMBER() OVER (ORDER BY u.reputation_score DESC),
        u.reputation_score
    FROM users u
    WHERE u.dorm_id = dorm_id_param 
    AND u.is_active = TRUE
    ORDER BY u.reputation_score DESC
    LIMIT 10;
END;
$$ LANGUAGE plpgsql;

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO tideup;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO tideup;

-- Create a view for active products with seller info
CREATE OR REPLACE VIEW active_products_with_seller AS
SELECT 
    sp.*,
    u.name as seller_name,
    d.name as dorm_name
FROM sales_products sp
JOIN users u ON sp.seller_id = u.id
JOIN dorms d ON sp.dorm_id = d.id
WHERE sp.status = 'active';

-- Create a view for available TideeUp items with donor info
CREATE OR REPLACE VIEW available_tideup_items_with_donor AS
SELECT 
    ti.*,
    u.name as donor_name,
    d.name as dorm_name,
    EXTRACT(EPOCH FROM (ti.expires_at - CURRENT_TIMESTAMP))/3600 as hours_remaining
FROM tideup_items ti
JOIN users u ON ti.donor_id = u.id
JOIN dorms d ON ti.dorm_id = d.id
WHERE ti.status = 'available'
AND ti.expires_at > CURRENT_TIMESTAMP;

-- Create a view for user statistics
CREATE OR REPLACE VIEW user_stats AS
SELECT 
    u.*,
    d.name as dorm_name,
    COUNT(DISTINCT sp.id) as products_listed,
    COUNT(DISTINCT ti.id) as items_donated,
    COUNT(DISTINCT o.id) as orders_placed,
    COUNT(DISTINCT ub.id) as badges_earned
FROM users u
LEFT JOIN dorms d ON u.dorm_id = d.id
LEFT JOIN sales_products sp ON u.id = sp.seller_id
LEFT JOIN tideup_items ti ON u.id = ti.donor_id
LEFT JOIN sales_orders o ON u.id = o.buyer_id
LEFT JOIN user_badges ub ON u.id = ub.user_id
GROUP BY u.id, d.name;

COMMIT;
