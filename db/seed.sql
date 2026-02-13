-- ============================================
-- NL-to-SQL Prototype — Seed Data
-- ============================================

-- Customers (10 rows)
INSERT INTO customers (name, phone, city) VALUES
('Aarav Sharma',    '9876543210', 'Mumbai'),
('Priya Patel',     '9876543211', 'Delhi'),
('Rohit Verma',     '9876543212', 'Bangalore'),
('Sneha Gupta',     '9876543213', 'Chennai'),
('Vikram Singh',    '9876543214', 'Hyderabad'),
('Ananya Iyer',     '9876543215', 'Pune'),
('Karan Mehta',     '9876543216', 'Kolkata'),
('Divya Reddy',     '9876543217', 'Mumbai'),
('Amit Joshi',      '9876543218', 'Delhi'),
('Neha Kulkarni',   '9876543219', 'Bangalore');

-- Products (15 rows)
INSERT INTO products (name, category, price) VALUES
('Wireless Mouse',           'Electronics',  599.00),
('Mechanical Keyboard',      'Electronics',  2499.00),
('USB-C Hub',                'Electronics',  1299.00),
('Notebook A5',              'Stationery',   120.00),
('Gel Pen Pack (10)',        'Stationery',   250.00),
('Desk Lamp LED',            'Home & Office', 899.00),
('Ergonomic Chair',          'Furniture',    12999.00),
('Standing Desk',            'Furniture',    18999.00),
('Laptop Stand',             'Accessories',  1499.00),
('Webcam HD 1080p',          'Electronics',  2199.00),
('Bluetooth Headphones',     'Electronics',  3499.00),
('Monitor 27 inch',          'Electronics',  15999.00),
('Whiteboard Marker Set',    'Stationery',   180.00),
('Cable Management Kit',     'Accessories',  399.00),
('Portable SSD 1TB',         'Electronics',  5999.00);

-- Orders (20 rows)
INSERT INTO orders (customer_id, order_date, status) VALUES
(1,  '2025-01-05', 'delivered'),
(2,  '2025-01-08', 'delivered'),
(3,  '2025-01-12', 'delivered'),
(4,  '2025-01-15', 'shipped'),
(5,  '2025-01-20', 'delivered'),
(1,  '2025-02-01', 'shipped'),
(6,  '2025-02-05', 'placed'),
(7,  '2025-02-10', 'delivered'),
(8,  '2025-02-14', 'cancelled'),
(9,  '2025-02-18', 'delivered'),
(10, '2025-02-22', 'shipped'),
(2,  '2025-03-01', 'placed'),
(3,  '2025-03-05', 'delivered'),
(4,  '2025-03-10', 'shipped'),
(5,  '2025-03-15', 'placed'),
(6,  '2025-03-20', 'delivered'),
(7,  '2025-03-25', 'cancelled'),
(8,  '2025-04-01', 'placed'),
(9,  '2025-04-05', 'shipped'),
(1,  '2025-04-10', 'delivered');

-- Order Items (45 rows)
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
-- Order 1
(1,  1,  2,  599.00),
(1,  4,  5,  120.00),
-- Order 2
(2,  2,  1,  2499.00),
(2,  5,  3,  250.00),
(2,  9,  1,  1499.00),
-- Order 3
(3,  11, 1,  3499.00),
(3,  3,  2,  1299.00),
-- Order 4
(4,  6,  1,  899.00),
(4,  13, 4,  180.00),
-- Order 5
(5,  7,  1,  12999.00),
(5,  8,  1,  18999.00),
-- Order 6
(6,  10, 1,  2199.00),
(6,  14, 2,  399.00),
-- Order 7
(7,  12, 1,  15999.00),
(7,  15, 1,  5999.00),
-- Order 8
(8,  1,  3,  599.00),
(8,  2,  1,  2499.00),
(8,  3,  1,  1299.00),
-- Order 9
(9,  4,  10, 120.00),
(9,  5,  5,  250.00),
-- Order 10
(10, 9,  2,  1499.00),
(10, 11, 1,  3499.00),
-- Order 11
(11, 6,  2,  899.00),
(11, 7,  1,  12999.00),
-- Order 12
(12, 15, 2,  5999.00),
(12, 14, 3,  399.00),
-- Order 13
(13, 10, 1,  2199.00),
(13, 12, 1,  15999.00),
-- Order 14
(14, 1,  5,  599.00),
(14, 2,  2,  2499.00),
-- Order 15
(15, 8,  1,  18999.00),
-- Order 16
(16, 3,  3,  1299.00),
(16, 4,  8,  120.00),
-- Order 17
(17, 11, 2,  3499.00),
(17, 5,  6,  250.00),
-- Order 18
(18, 6,  1,  899.00),
(18, 9,  1,  1499.00),
(18, 13, 5,  180.00),
-- Order 19
(19, 7,  1,  12999.00),
(19, 12, 1,  15999.00),
-- Order 20
(20, 15, 1,  5999.00),
(20, 1,  4,  599.00),
(20, 10, 1,  2199.00),
(20, 14, 2,  399.00);
