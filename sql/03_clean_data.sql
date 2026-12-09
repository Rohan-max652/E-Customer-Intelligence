-- =============================================================================
-- 03_clean_data.sql
-- Data quality audit + the cleaning steps applied before analysis.
--
-- Run once on a freshly loaded database. Section 1 (audit) and section 7
-- (verification) are read-only and can be re-run at any time.
-- =============================================================================

USE ecommerce_intelligence;

-- Zero-dates ('0000-00-00') in the review timestamps would break MAX() and
-- comparisons under the default strict mode; this script runs non-strict.
SET SESSION sql_mode = '';

-- -----------------------------------------------------------------------------
-- 1. DATA QUALITY REPORT (run before cleaning, keep for the record)
-- -----------------------------------------------------------------------------
SELECT
    'Orders with invalid delivery sequence' AS issue,
    COUNT(*) AS issue_count
FROM orders
WHERE order_delivered_customer_date IS NOT NULL
  AND order_delivered_customer_date < order_purchase_timestamp

UNION ALL

SELECT
    'Orders with invalid approval date',
    COUNT(*)
FROM orders
WHERE order_approved_at IS NOT NULL
  AND order_approved_at < order_purchase_timestamp

UNION ALL

SELECT
    'Orders with invalid carrier date',
    COUNT(*)
FROM orders
WHERE order_delivered_carrier_date IS NOT NULL
  AND order_approved_at IS NOT NULL
  AND order_delivered_carrier_date < order_approved_at

UNION ALL

SELECT
    'Orders with customer delivery before carrier delivery',
    COUNT(*)
FROM orders
WHERE order_delivered_customer_date IS NOT NULL
  AND order_delivered_carrier_date IS NOT NULL
  AND order_delivered_customer_date < order_delivered_carrier_date

UNION ALL

SELECT
    'Duplicate review_id rows',
    COUNT(*) - COUNT(DISTINCT review_id)
FROM order_reviews

UNION ALL

SELECT
    'Products with no category',
    COUNT(*)
FROM products
WHERE product_category_name IS NULL OR product_category_name = ''

UNION ALL

SELECT
    'Payments with zero value',
    COUNT(*)
FROM order_payments
WHERE payment_value = 0;

-- -----------------------------------------------------------------------------
-- 2. REVIEWS: 814 duplicate review_id rows in the raw file.
--    Keep the most recently answered row per review_id, then enforce uniqueness.
-- -----------------------------------------------------------------------------
-- Pass 1: drop every row that is older than the latest answer for its review_id
DELETE r
FROM order_reviews r
JOIN (
    SELECT review_id, MAX(review_answer_timestamp) AS latest_answer
    FROM order_reviews
    GROUP BY review_id
) latest
  ON latest.review_id = r.review_id
WHERE r.review_answer_timestamp < latest.latest_answer;

-- Pass 2: rows that share review_id AND the same answer timestamp
DELETE r
FROM order_reviews r
JOIN (
    SELECT review_id, MIN(order_id) AS keep_order_id
    FROM order_reviews
    GROUP BY review_id
    HAVING COUNT(*) > 1
) dup
  ON dup.review_id = r.review_id
WHERE r.order_id <> dup.keep_order_id;

ALTER TABLE order_reviews ADD PRIMARY KEY (review_id);

-- -----------------------------------------------------------------------------
-- 3. ORDERS: drop rows whose timestamps are logically impossible.
--    Only 3 rows in the whole dataset; they break every delivery calculation.
-- -----------------------------------------------------------------------------
DELETE FROM orders
WHERE order_delivered_customer_date IS NOT NULL
  AND order_delivered_customer_date < order_purchase_timestamp;

-- -----------------------------------------------------------------------------
-- 4. GEOLOCATION: 1,000,163 rows, but only ~19k distinct zip codes.
--    Collapse to one centroid per zip code - that is all the analysis needs.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS geolocation_centroid (
    geolocation_zip_code_prefix INT           NOT NULL,
    geolocation_lat             DECIMAL(10,6) NULL,
    geolocation_lng             DECIMAL(10,6) NULL,
    geolocation_city            VARCHAR(64)   NULL,
    geolocation_state           CHAR(2)       NULL,
    PRIMARY KEY (geolocation_zip_code_prefix)
) ENGINE = InnoDB;

TRUNCATE TABLE geolocation_centroid;

INSERT INTO geolocation_centroid
SELECT
    geolocation_zip_code_prefix,
    AVG(geolocation_lat) AS geolocation_lat,
    AVG(geolocation_lng) AS geolocation_lng,
    MIN(geolocation_city) AS geolocation_city,
    MIN(geolocation_state) AS geolocation_state
FROM geolocation
GROUP BY geolocation_zip_code_prefix;

-- -----------------------------------------------------------------------------
-- 5. TEXT NORMALISATION: city names arrive in mixed case with accents.
-- -----------------------------------------------------------------------------
UPDATE customers SET customer_city = TRIM(LOWER(customer_city));
UPDATE sellers   SET seller_city   = TRIM(LOWER(seller_city));

UPDATE customers SET customer_state = UPPER(TRIM(customer_state));
UPDATE sellers   SET seller_state   = UPPER(TRIM(seller_state));

-- -----------------------------------------------------------------------------
-- 6. PRODUCTS: label missing categories instead of leaving NULL,
--    so that "uncategorised" is visible in the analysis rather than dropped.
-- -----------------------------------------------------------------------------
UPDATE products
SET product_category_name = 'not_defined'
WHERE product_category_name IS NULL OR product_category_name = '';

-- -----------------------------------------------------------------------------
-- 7. POST-CLEAN VERIFICATION
-- -----------------------------------------------------------------------------
SELECT 'orders'                AS table_name, COUNT(*) AS rows_after_cleaning FROM orders
UNION ALL SELECT 'order_reviews',               COUNT(*) FROM order_reviews
UNION ALL SELECT 'geolocation_centroid',  COUNT(*) FROM geolocation_centroid
UNION ALL SELECT 'products (not_defined)', COUNT(*) FROM products WHERE product_category_name = 'not_defined';
