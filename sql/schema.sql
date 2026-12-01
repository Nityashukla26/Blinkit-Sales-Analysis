-- ============================================================
-- Blinkit Data Analysis — Database Schema
-- Compatible with: PostgreSQL, MySQL, SQLite
-- ============================================================

-- Drop tables in reverse dependency order (for re-runs)
DROP TABLE IF EXISTS customer_feedback;
DROP TABLE IF EXISTS marketing_performance;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS delivery_performance;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

-- ── Customers ───────────────────────────────────────────────
CREATE TABLE customers (
    customer_id        BIGINT        PRIMARY KEY,
    customer_name      VARCHAR(100)  NOT NULL,
    email              VARCHAR(150)  UNIQUE NOT NULL,
    phone              VARCHAR(20),
    address            TEXT,
    area               VARCHAR(100),
    pincode            VARCHAR(10),
    registration_date  DATE          NOT NULL,
    customer_segment   VARCHAR(20)   CHECK (customer_segment IN ('Premium','Regular','New','Inactive')),
    total_orders       INT           DEFAULT 0,
    avg_order_value    DECIMAL(10,2) DEFAULT 0.00
);

-- ── Products ────────────────────────────────────────────────
CREATE TABLE products (
    product_id          INT           PRIMARY KEY,
    product_name        VARCHAR(200)  NOT NULL,
    category            VARCHAR(100)  NOT NULL,
    brand               VARCHAR(150),
    price               DECIMAL(10,2) NOT NULL,
    mrp                 DECIMAL(10,2) NOT NULL,
    margin_percentage   DECIMAL(5,2)  DEFAULT 0.00,
    shelf_life_days     INT,
    min_stock_level     INT,
    max_stock_level     INT,
    CHECK (price <= mrp),
    CHECK (margin_percentage >= 0 AND margin_percentage <= 100)
);

-- ── Orders ──────────────────────────────────────────────────
CREATE TABLE orders (
    order_id              BIGINT        PRIMARY KEY,
    customer_id           BIGINT        NOT NULL REFERENCES customers(customer_id),
    order_date            TIMESTAMP     NOT NULL,
    promised_delivery_time TIMESTAMP,
    actual_delivery_time  TIMESTAMP,
    delivery_status       VARCHAR(20)   CHECK (delivery_status IN ('On Time','Delayed','Failed')),
    order_total           DECIMAL(10,2) NOT NULL,
    payment_method        VARCHAR(20)   CHECK (payment_method IN ('Cash','UPI','Card')),
    delivery_partner_id   INT,
    store_id              INT
);

-- ── Order Items ─────────────────────────────────────────────
CREATE TABLE order_items (
    id          SERIAL        PRIMARY KEY,  -- surrogate key
    order_id    BIGINT        NOT NULL REFERENCES orders(order_id),
    product_id  INT           NOT NULL REFERENCES products(product_id),
    quantity    INT           NOT NULL CHECK (quantity > 0),
    unit_price  DECIMAL(10,2) NOT NULL CHECK (unit_price >= 0)
);

-- ── Delivery Performance ────────────────────────────────────
CREATE TABLE delivery_performance (
    id                    SERIAL    PRIMARY KEY,
    order_id              BIGINT    NOT NULL REFERENCES orders(order_id),
    delivery_partner_id   INT       NOT NULL,
    promised_time         TIMESTAMP,
    actual_time           TIMESTAMP,
    delivery_time_minutes DECIMAL(8,2),
    distance_km           DECIMAL(8,2),
    delivery_status       VARCHAR(20),
    reasons_if_delayed    TEXT
);

-- ── Inventory ────────────────────────────────────────────────
CREATE TABLE inventory (
    id              SERIAL  PRIMARY KEY,
    product_id      INT     NOT NULL REFERENCES products(product_id),
    date            DATE    NOT NULL,
    stock_received  INT     DEFAULT 0,
    damaged_stock   INT     DEFAULT 0,
    UNIQUE (product_id, date)
);

-- ── Marketing Performance ───────────────────────────────────
CREATE TABLE marketing_performance (
    campaign_id         INT           PRIMARY KEY,
    campaign_name       VARCHAR(200)  NOT NULL,
    date                DATE          NOT NULL,
    target_audience     VARCHAR(50),
    channel             VARCHAR(50),
    impressions         INT           DEFAULT 0,
    clicks              INT           DEFAULT 0,
    conversions         INT           DEFAULT 0,
    spend               DECIMAL(10,2) DEFAULT 0.00,
    revenue_generated   DECIMAL(10,2) DEFAULT 0.00,
    roas                DECIMAL(8,2)  DEFAULT 0.00
);

-- ── Customer Feedback ───────────────────────────────────────
CREATE TABLE customer_feedback (
    feedback_id       BIGINT       PRIMARY KEY,
    order_id          BIGINT       NOT NULL REFERENCES orders(order_id),
    customer_id       BIGINT       NOT NULL REFERENCES customers(customer_id),
    rating            INT          CHECK (rating BETWEEN 1 AND 5),
    feedback_text     TEXT,
    feedback_category VARCHAR(50),
    sentiment         VARCHAR(20)  CHECK (sentiment IN ('Positive','Neutral','Negative')),
    feedback_date     DATE
);

-- ── Indexes for performance ──────────────────────────────────
CREATE INDEX idx_orders_customer    ON orders(customer_id);
CREATE INDEX idx_orders_date        ON orders(order_date);
CREATE INDEX idx_orders_status      ON orders(delivery_status);
CREATE INDEX idx_order_items_order  ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE INDEX idx_delivery_order     ON delivery_performance(order_id);
CREATE INDEX idx_delivery_partner   ON delivery_performance(delivery_partner_id);
CREATE INDEX idx_feedback_customer  ON customer_feedback(customer_id);
CREATE INDEX idx_inventory_product  ON inventory(product_id);
CREATE INDEX idx_marketing_date     ON marketing_performance(date);
