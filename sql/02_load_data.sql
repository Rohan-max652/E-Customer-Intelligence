-- =============================================================================
-- 02_load_data.sql
-- Bulk load the nine raw Olist CSVs into the schema from 01_create_database.sql.
--
-- Run from the mysql client with local infile enabled:
--     mysql --local-infile=1 -u root -p < 02_load_data.sql
--
-- Change @base to the folder that holds the raw CSVs on your machine.
-- =============================================================================

USE ecommerce_intelligence;

SET @base = 'C:/Users/Admin/Downloads/E-Customer-Intelligence/';

-- Empty strings in the date columns would otherwise raise
-- "Incorrect datetime value: ''" on load.
SET SESSION sql_mode = '';

DROP PROCEDURE IF EXISTS load_csv;

DELIMITER //
CREATE PROCEDURE load_csv(IN target_table VARCHAR(64), IN file_name VARCHAR(255))
BEGIN
    SET @stmt = CONCAT(
        'LOAD DATA LOCAL INFILE ''', @base, file_name, ''' ',
        'INTO TABLE ', target_table, ' ',
        'FIELDS TERMINATED BY '','' ENCLOSED BY ''"'' ',
        'LINES TERMINATED BY ''\n'' IGNORE 1 ROWS'
    );
    PREPARE load_stmt FROM @stmt;
    EXECUTE load_stmt;
    DEALLOCATE PREPARE load_stmt;
END //
DELIMITER ;

CALL load_csv('customers',            'olist_customers_dataset.csv');
CALL load_csv('orders',               'olist_orders_dataset.csv');
CALL load_csv('order_items',          'olist_order_items_dataset.csv');
CALL load_csv('payments',             'olist_order_payments_dataset.csv');
CALL load_csv('reviews',              'olist_order_reviews_dataset.csv');
CALL load_csv('products',             'olist_products_dataset.csv');
CALL load_csv('sellers',              'olist_sellers_dataset.csv');
CALL load_csv('geolocation',          'olist_geolocation_dataset.csv');
CALL load_csv('category_translation', 'product_category_name_translation.csv');

DROP PROCEDURE load_csv;

-- Empty date strings land as zero-dates; convert them to NULL.
UPDATE orders SET order_approved_at             = NULL WHERE order_approved_at             = '0000-00-00 00:00:00';
UPDATE orders SET order_delivered_carrier_date  = NULL WHERE order_delivered_carrier_date  = '0000-00-00 00:00:00';
UPDATE orders SET order_delivered_customer_date = NULL WHERE order_delivered_customer_date = '0000-00-00 00:00:00';
UPDATE orders SET order_estimated_delivery_date = NULL WHERE order_estimated_delivery_date = '0000-00-00 00:00:00';

UPDATE order_items SET shipping_limit_date = NULL WHERE shipping_limit_date = '0000-00-00 00:00:00';
UPDATE reviews     SET review_creation_date = NULL WHERE review_creation_date = '0000-00-00 00:00:00';

-- Load verification
SELECT 'customers'            AS table_name, COUNT(*) AS rows_loaded FROM customers
UNION ALL SELECT 'orders',               COUNT(*) FROM orders
UNION ALL SELECT 'order_items',          COUNT(*) FROM order_items
UNION ALL SELECT 'payments',             COUNT(*) FROM payments
UNION ALL SELECT 'reviews',              COUNT(*) FROM reviews
UNION ALL SELECT 'products',             COUNT(*) FROM products
UNION ALL SELECT 'sellers',              COUNT(*) FROM sellers
UNION ALL SELECT 'geolocation',          COUNT(*) FROM geolocation
UNION ALL SELECT 'category_translation', COUNT(*) FROM category_translation;
