-- =============================================================================
-- 02_load_data.sql
-- Bulk load the nine raw Olist CSVs into the schema from 01_create_database.sql.
--
-- Run with local infile enabled:
--     mysql --local-infile=1 -u root -p < 02_load_data.sql
-- and make sure the server allows it:
--     SET GLOBAL local_infile = 1;
--
-- If the CSVs live somewhere else, change the path prefix below (9 lines).
-- =============================================================================

USE ecommerce_intelligence;

-- Empty strings in the date columns would otherwise raise
-- "Incorrect datetime value: ''" on load.
SET SESSION sql_mode = '';

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_customers_dataset.csv'
INTO TABLE customers
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_orders_dataset.csv'
INTO TABLE orders
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_order_items_dataset.csv'
INTO TABLE order_items
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_order_payments_dataset.csv'
INTO TABLE order_payments
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

-- The reviews file contains raw line breaks inside quoted comment fields.
-- MySQL respects the quoting, but one record still fails to import, so this
-- table loads 99,223 of the 99,224 rows. Nothing downstream depends on it.
LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_order_reviews_dataset.csv'
INTO TABLE order_reviews
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_products_dataset.csv'
INTO TABLE products
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_sellers_dataset.csv'
INTO TABLE sellers
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_geolocation_dataset.csv'
INTO TABLE geolocation
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/product_category_name_translation.csv'
INTO TABLE product_category_translation
FIELDS TERMINATED BY ',' ENCLOSED BY '"'
LINES TERMINATED BY '\n' IGNORE 1 ROWS;

-- Empty date strings land as zero-dates; convert them to NULL.
UPDATE orders SET order_approved_at             = NULL WHERE order_approved_at             = '0000-00-00 00:00:00';
UPDATE orders SET order_delivered_carrier_date  = NULL WHERE order_delivered_carrier_date  = '0000-00-00 00:00:00';
UPDATE orders SET order_delivered_customer_date = NULL WHERE order_delivered_customer_date = '0000-00-00 00:00:00';
UPDATE orders SET order_estimated_delivery_date = NULL WHERE order_estimated_delivery_date = '0000-00-00 00:00:00';

UPDATE order_items SET shipping_limit_date  = NULL WHERE shipping_limit_date  = '0000-00-00 00:00:00';
UPDATE order_reviews SET review_creation_date    = NULL WHERE review_creation_date    = '0000-00-00 00:00:00';
UPDATE order_reviews SET review_answer_timestamp = NULL WHERE review_answer_timestamp = '0000-00-00 00:00:00';

-- Load verification
SELECT 'customers'                    AS table_name, COUNT(*) AS rows_loaded FROM customers
UNION ALL SELECT 'orders',                        COUNT(*) FROM orders
UNION ALL SELECT 'order_items',                   COUNT(*) FROM order_items
UNION ALL SELECT 'order_payments',                COUNT(*) FROM order_payments
UNION ALL SELECT 'order_reviews',                 COUNT(*) FROM order_reviews
UNION ALL SELECT 'products',                      COUNT(*) FROM products
UNION ALL SELECT 'sellers',                       COUNT(*) FROM sellers
UNION ALL SELECT 'geolocation',                   COUNT(*) FROM geolocation
UNION ALL SELECT 'product_category_translation',  COUNT(*) FROM product_category_translation;
