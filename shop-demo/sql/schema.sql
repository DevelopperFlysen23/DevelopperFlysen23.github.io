-- shop-demo relational schema
-- Compatible with PostgreSQL; SQLite-compatible types are used where possible.

CREATE TABLE customers (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         VARCHAR(255) NOT NULL UNIQUE,
    full_name     VARCHAR(255) NOT NULL,
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    sku           VARCHAR(64) NOT NULL UNIQUE,
    name          VARCHAR(255) NOT NULL,
    category      VARCHAR(64),
    price         NUMERIC(10, 2) NOT NULL,
    currency      CHAR(3) NOT NULL DEFAULT 'USD',
    stock         INTEGER NOT NULL DEFAULT 0,
    description   TEXT,
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    order_ref     VARCHAR(64) NOT NULL UNIQUE,
    customer_id   INTEGER REFERENCES customers(id),
    total         NUMERIC(10, 2) NOT NULL,
    currency      CHAR(3) NOT NULL DEFAULT 'USD',
    status        VARCHAR(32) NOT NULL DEFAULT 'pending_payment',
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id      INTEGER NOT NULL REFERENCES orders(id),
    product_id    INTEGER NOT NULL REFERENCES products(id),
    quantity      INTEGER NOT NULL,
    unit_price    NUMERIC(10, 2) NOT NULL
);

CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_order_items_order ON order_items(order_id);
