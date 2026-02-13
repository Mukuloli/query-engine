-- ============================================
-- NL-to-SQL Prototype — Database Schema
-- ============================================

-- Drop tables if they exist (for re-runs)
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

-- 1. customers
CREATE TABLE customers (
    id    SERIAL PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    city  VARCHAR(60)
);

-- 2. products
CREATE TABLE products (
    id       SERIAL PRIMARY KEY,
    name     VARCHAR(120) NOT NULL,
    category VARCHAR(60),
    price    DECIMAL(10, 2) NOT NULL
);

-- 3. orders
CREATE TABLE orders (
    id          SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id),
    order_date  DATE NOT NULL DEFAULT CURRENT_DATE,
    status      VARCHAR(20) NOT NULL CHECK (status IN ('placed', 'shipped', 'delivered', 'cancelled'))
);

-- 4. order_items
CREATE TABLE order_items (
    id         SERIAL PRIMARY KEY,
    order_id   INT NOT NULL REFERENCES orders(id),
    product_id INT NOT NULL REFERENCES products(id),
    quantity   INT NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(10, 2) NOT NULL
);
