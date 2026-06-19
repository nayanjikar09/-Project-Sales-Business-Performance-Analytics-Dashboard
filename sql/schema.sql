-- ============================================================
-- OLIST SALES ANALYTICS — DATABASE SCHEMA
-- Run in SQLite: sqlite3 data/processed/olist.db < sql/schema.sql
-- ============================================================

-- Orders Table
CREATE TABLE IF NOT EXISTS orders (
    order_id                        TEXT PRIMARY KEY,
    customer_id                     TEXT NOT NULL,
    order_status                    TEXT,
    order_purchase_timestamp        TEXT,
    order_approved_at               TEXT,
    order_delivered_carrier_date    TEXT,
    order_delivered_customer_date   TEXT,
    order_estimated_delivery_date   TEXT,
    delivery_delay_days             INTEGER,
    order_year                      INTEGER,
    order_month                     INTEGER,
    order_quarter                   INTEGER,
    order_dayofweek                 INTEGER,
    order_month_name                TEXT,
    order_yearmonth                 TEXT,
    is_late                         INTEGER  -- 1=late, 0=on-time/early
);

-- Order Items Table
CREATE TABLE IF NOT EXISTS order_items (
    order_id            TEXT,
    order_item_id       INTEGER,
    product_id          TEXT,
    seller_id           TEXT,
    shipping_limit_date TEXT,
    price               REAL,
    freight_value       REAL,
    PRIMARY KEY (order_id, order_item_id)
);

-- Products Table
CREATE TABLE IF NOT EXISTS products (
    product_id                  TEXT PRIMARY KEY,
    product_category_name       TEXT,
    product_name_lenght         INTEGER,
    product_description_lenght  INTEGER,
    product_photos_qty          INTEGER,
    product_weight_g            REAL,
    product_length_cm           REAL,
    product_height_cm           REAL,
    product_width_cm            REAL,
    product_volume_cm3          REAL
);

-- Customers Table
CREATE TABLE IF NOT EXISTS customers (
    customer_id             TEXT PRIMARY KEY,
    customer_unique_id      TEXT,
    customer_zip_code_prefix INTEGER,
    customer_city           TEXT,
    customer_state          TEXT
);

-- Payments Table (aggregated per order)
CREATE TABLE IF NOT EXISTS payments (
    order_id                TEXT PRIMARY KEY,
    payment_value           REAL,
    payment_installments    INTEGER,
    payment_type            TEXT
);

-- Reviews Table (aggregated per order)
CREATE TABLE IF NOT EXISTS reviews (
    order_id        TEXT PRIMARY KEY,
    review_score    REAL
);

-- Sellers Table
CREATE TABLE IF NOT EXISTS sellers (
    seller_id               TEXT PRIMARY KEY,
    seller_zip_code_prefix  INTEGER,
    seller_city             TEXT,
    seller_state            TEXT
);

-- Category Translation Table
CREATE TABLE IF NOT EXISTS category (
    product_category_name          TEXT PRIMARY KEY,
    product_category_name_english  TEXT
);

-- ── INDEXES FOR PERFORMANCE ──────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_orders_customer   ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_yearmonth  ON orders(order_yearmonth);
CREATE INDEX IF NOT EXISTS idx_items_order       ON order_items(order_id);
CREATE INDEX IF NOT EXISTS idx_items_product     ON order_items(product_id);
CREATE INDEX IF NOT EXISTS idx_items_seller      ON order_items(seller_id);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(product_category_name);
