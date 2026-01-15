-- Enterprise Database Schema
-- PostgreSQL schema for customer, order, and shipment data

-- Drop existing tables if they exist (for clean setup)
DROP TABLE IF EXISTS shipments CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

-- Customers table
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    tier VARCHAR(50) NOT NULL CHECK (tier IN ('Standard', 'Premium', 'VIP')),
    email VARCHAR(255),
    phone VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_orders INTEGER DEFAULT 0,
    lifetime_value DECIMAL(10, 2) DEFAULT 0.00
);

-- Orders table
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    status VARCHAR(50) NOT NULL CHECK (status IN ('Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled')),
    priority VARCHAR(50) DEFAULT 'Normal' CHECK (priority IN ('Low', 'Normal', 'High', 'Urgent')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2) DEFAULT 0.00
);

-- Shipments table
CREATE TABLE shipments (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    carrier VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL CHECK (status IN ('InTransit', 'Delayed', 'Delivered', 'Cancelled')),
    estimated_delivery TIMESTAMP,
    actual_delivery TIMESTAMP,
    delay_hours INTEGER DEFAULT 0,
    risk_score DECIMAL(3, 2) DEFAULT 0.00 CHECK (risk_score >= 0.00 AND risk_score <= 1.00),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_customers_tier ON customers(tier);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_shipments_order_id ON shipments(order_id);
CREATE INDEX idx_shipments_status ON shipments(status);
CREATE INDEX idx_shipments_risk_score ON shipments(risk_score);
CREATE INDEX idx_shipments_delay_hours ON shipments(delay_hours);

-- Function to update customer statistics
CREATE OR REPLACE FUNCTION update_customer_stats()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE customers
    SET total_orders = (
        SELECT COUNT(*) FROM orders WHERE customer_id = NEW.customer_id
    ),
    lifetime_value = (
        SELECT COALESCE(SUM(total_amount), 0.00) FROM orders WHERE customer_id = NEW.customer_id
    )
    WHERE id = NEW.customer_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to update customer stats when orders change
CREATE TRIGGER trigger_update_customer_stats
AFTER INSERT OR UPDATE OR DELETE ON orders
FOR EACH ROW
EXECUTE FUNCTION update_customer_stats();
