"""
Schema Knowledge Base — human-readable descriptions of every table,
column, and relationship.  Used for embedding into Pinecone and for
validation of generated SQL.
"""

# ---------------------------------------------------------------------------
# Plain-text schema chunks (each chunk becomes one Pinecone vector)
# ---------------------------------------------------------------------------
SCHEMA_CHUNKS = [
    # ---- customers ----
    {
        "id": "customers_table",
        "text": (
            "Table: customers\n"
            "Description: Stores customer information.\n"
            "Columns:\n"
            "  - id (SERIAL PRIMARY KEY): Unique customer identifier.\n"
            "  - name (VARCHAR 100): Full name of the customer.\n"
            "  - phone (VARCHAR 20): Customer phone number.\n"
            "  - city (VARCHAR 60): City where the customer lives.\n"
            "This table does not reference other tables."
        ),
    },
    # ---- products ----
    {
        "id": "products_table",
        "text": (
            "Table: products\n"
            "Description: Catalogue of products available for sale.\n"
            "Columns:\n"
            "  - id (SERIAL PRIMARY KEY): Unique product identifier.\n"
            "  - name (VARCHAR 120): Name of the product.\n"
            "  - category (VARCHAR 60): Product category such as Electronics, "
            "Stationery, Furniture, Accessories, Home & Office.\n"
            "  - price (DECIMAL 10,2): Unit selling price of the product.\n"
            "This table does not reference other tables."
        ),
    },
    # ---- orders ----
    {
        "id": "orders_table",
        "text": (
            "Table: orders\n"
            "Description: Stores customer orders.\n"
            "Columns:\n"
            "  - id (SERIAL PRIMARY KEY): Unique order identifier.\n"
            "  - customer_id (INT, FK → customers.id): The customer who placed the order.\n"
            "  - order_date (DATE): Date the order was placed.\n"
            "  - status (VARCHAR 20): Order status — one of: placed, shipped, "
            "delivered, cancelled.\n"
            "Join: orders.customer_id = customers.id"
        ),
    },
    # ---- order_items ----
    {
        "id": "order_items_table",
        "text": (
            "Table: order_items\n"
            "Description: Line items within an order; links orders to products.\n"
            "Columns:\n"
            "  - id (SERIAL PRIMARY KEY): Unique line-item identifier.\n"
            "  - order_id (INT, FK → orders.id): The order this item belongs to.\n"
            "  - product_id (INT, FK → products.id): The product being ordered.\n"
            "  - quantity (INT): How many units of the product were ordered.\n"
            "  - unit_price (DECIMAL 10,2): Price per unit at the time of the order.\n"
            "Joins: order_items.order_id = orders.id, "
            "order_items.product_id = products.id"
        ),
    },
    # ---- relationships summary ----
    {
        "id": "relationships",
        "text": (
            "Database relationships:\n"
            "  - orders.customer_id → customers.id  (each order belongs to one customer)\n"
            "  - order_items.order_id → orders.id    (each line item belongs to one order)\n"
            "  - order_items.product_id → products.id (each line item references one product)\n"
            "To get customer orders with product details, join:\n"
            "  customers → orders ON customers.id = orders.customer_id\n"
            "  orders → order_items ON orders.id = order_items.order_id\n"
            "  order_items → products ON order_items.product_id = products.id\n"
            "Revenue per order item = order_items.quantity * order_items.unit_price"
        ),
    },
    # ---- common query patterns ----
    {
        "id": "common_patterns",
        "text": (
            "Common query patterns:\n"
            "  - Total revenue: SUM(order_items.quantity * order_items.unit_price)\n"
            "  - Orders per customer: COUNT(orders.id) GROUP BY customers.name\n"
            "  - Revenue by category: JOIN order_items → products, GROUP BY products.category\n"
            "  - Filter by status: WHERE orders.status = 'delivered'\n"
            "  - Filter by city: WHERE customers.city = 'Mumbai'\n"
            "  - Date range: WHERE orders.order_date BETWEEN '2025-01-01' AND '2025-03-31'"
        ),
    },
]

# ---------------------------------------------------------------------------
# Allowed tables & columns — used by the validator to catch hallucinations
# ---------------------------------------------------------------------------
ALLOWED_TABLES = {"customers", "products", "orders", "order_items"}

ALLOWED_COLUMNS = {
    # customers
    "customers.id", "customers.name", "customers.phone", "customers.city",
    # products
    "products.id", "products.name", "products.category", "products.price",
    # orders
    "orders.id", "orders.customer_id", "orders.order_date", "orders.status",
    # order_items
    "order_items.id", "order_items.order_id", "order_items.product_id",
    "order_items.quantity", "order_items.unit_price",
}

# Also allow bare column names (without table prefix)
ALLOWED_BARE_COLUMNS = {col.split(".")[1] for col in ALLOWED_COLUMNS}

# Valid join conditions
VALID_JOINS = {
    ("orders", "customers"):      ("orders.customer_id", "customers.id"),
    ("customers", "orders"):      ("customers.id", "orders.customer_id"),
    ("order_items", "orders"):    ("order_items.order_id", "orders.id"),
    ("orders", "order_items"):    ("orders.id", "order_items.order_id"),
    ("order_items", "products"):  ("order_items.product_id", "products.id"),
    ("products", "order_items"):  ("products.id", "order_items.product_id"),
}
