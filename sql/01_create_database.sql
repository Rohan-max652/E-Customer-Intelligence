-- =============================================================================
-- 01_create_database.sql
-- Schema for the Olist Brazilian E-Commerce dataset.
-- Nine source tables, typed and indexed for analytical querying.
--
-- WARNING: this script drops and recreates the database, so it deletes any
-- existing data in `ecommerce_intelligence`. Run it before 02_load_data.sql,
-- not after.
-- =============================================================================

DROP DATABASE IF EXISTS ecommerce_intelligence;
CREATE DATABASE ecommerce_intelligence
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE ecommerce_intelligence;

-- -----------------------------------------------------------------------------
-- customers: one row per order-level customer record.
-- customer_unique_id is the real person; customer_id changes every order.
-- -----------------------------------------------------------------------------
CREATE TABLE customers (
    customer_id               VARCHAR(32)  NOT NULL,
    customer_unique_id        VARCHAR(32)  NOT NULL,
    customer_zip_code_prefix  INT          NULL,
    customer_city             VARCHAR(64)  NULL,
    customer_state            CHAR(2)      NULL,
    PRIMARY KEY (customer_id),
    KEY idx_customers_unique  (customer_unique_id),
    KEY idx_customers_state   (customer_state)
) ENGINE = InnoDB;

-- -----------------------------------------------------------------------------
-- orders: order status and the five lifecycle timestamps.
-- -----------------------------------------------------------------------------
CREATE TABLE orders (
    order_id                       VARCHAR(32) NOT NULL,
    customer_id                    VARCHAR(32) NOT NULL,
    order_status                   VARCHAR(20) NULL,
    order_purchase_timestamp       DATETIME    NULL,
    order_approved_at              DATETIME    NULL,
    order_delivered_carrier_date   DATETIME    NULL,
    order_delivered_customer_date  DATETIME    NULL,
    order_estimated_delivery_date  DATETIME    NULL,
    PRIMARY KEY (order_id),
    KEY idx_orders_customer        (customer_id),
    KEY idx_orders_status          (order_status),
    KEY idx_orders_purchase        (order_purchase_timestamp)
) ENGINE = InnoDB;

-- -----------------------------------------------------------------------------
-- order_items: one row per line item. Composite key (order_id, order_item_id).
-- -----------------------------------------------------------------------------
CREATE TABLE order_items (
    order_id            VARCHAR(32)   NOT NULL,
    order_item_id       INT           NOT NULL,
    product_id          VARCHAR(32)   NOT NULL,
    seller_id           VARCHAR(32)   NOT NULL,
    shipping_limit_date DATETIME      NULL,
    price               DECIMAL(10,2) NULL,
    freight_value       DECIMAL(10,2) NULL,
    PRIMARY KEY (order_id, order_item_id),
    KEY idx_items_product (product_id),
    KEY idx_items_seller  (seller_id)
) ENGINE = InnoDB;

-- -----------------------------------------------------------------------------
-- payments: one row per payment attempt. An order can have several rows.
-- -----------------------------------------------------------------------------
CREATE TABLE order_payments (
    order_id             VARCHAR(32)   NOT NULL,
    payment_sequential   INT           NOT NULL,
    payment_type         VARCHAR(20)   NULL,
    payment_installments INT           NULL,
    payment_value        DECIMAL(10,2) NULL,
    PRIMARY KEY (order_id, payment_sequential),
    KEY idx_order_payments_type (payment_type)
) ENGINE = InnoDB;

-- -----------------------------------------------------------------------------
-- reviews: no primary key on load - the raw file contains duplicate
-- review_id values. 03_clean_data.sql de-duplicates and adds a unique index.
-- -----------------------------------------------------------------------------
CREATE TABLE order_reviews (
    review_id              VARCHAR(32)  NOT NULL,
    order_id               VARCHAR(32)  NOT NULL,
    review_score           TINYINT      NULL,
    review_comment_title   VARCHAR(255) NULL,
    review_comment_message TEXT         NULL,
    review_creation_date   DATETIME     NULL,
    review_answer_timestamp DATETIME    NULL,
    KEY idx_order_reviews_order (order_id),
    KEY idx_order_reviews_score (review_score)
) ENGINE = InnoDB;

-- -----------------------------------------------------------------------------
-- products: column names keep the original Olist spelling ("lenght").
-- -----------------------------------------------------------------------------
CREATE TABLE products (
    product_id                 VARCHAR(32) NOT NULL,
    product_category_name      VARCHAR(64) NULL,
    product_name_lenght        INT         NULL,
    product_description_lenght INT         NULL,
    product_photos_qty         INT         NULL,
    product_weight_g           INT         NULL,
    product_length_cm          INT         NULL,
    product_height_cm          INT         NULL,
    product_width_cm           INT         NULL,
    PRIMARY KEY (product_id),
    KEY idx_products_category (product_category_name)
) ENGINE = InnoDB;

-- -----------------------------------------------------------------------------
-- sellers
-- -----------------------------------------------------------------------------
CREATE TABLE sellers (
    seller_id              VARCHAR(32) NOT NULL,
    seller_zip_code_prefix INT         NULL,
    seller_city            VARCHAR(64) NULL,
    seller_state           CHAR(2)     NULL,
    PRIMARY KEY (seller_id),
    KEY idx_sellers_state (seller_state)
) ENGINE = InnoDB;

-- -----------------------------------------------------------------------------
-- geolocation: many rows per zip code, one per observed lat/lng pair.
-- -----------------------------------------------------------------------------
CREATE TABLE geolocation (
    geolocation_zip_code_prefix INT           NULL,
    geolocation_lat             DECIMAL(10,6) NULL,
    geolocation_lng             DECIMAL(10,6) NULL,
    geolocation_city            VARCHAR(64)   NULL,
    geolocation_state           CHAR(2)       NULL,
    KEY idx_geo_zip (geolocation_zip_code_prefix)
) ENGINE = InnoDB;

-- -----------------------------------------------------------------------------
-- category_translation: Portuguese -> English category names.
-- -----------------------------------------------------------------------------
CREATE TABLE product_category_translation (
    product_category_name         VARCHAR(64) NOT NULL,
    product_category_name_english VARCHAR(64) NULL,
    PRIMARY KEY (product_category_name)
) ENGINE = InnoDB;
