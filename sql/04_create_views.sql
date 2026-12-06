USE ecommerce_intelligence;

USE ecommerce_intelligence;

-- 1. Orders and delivery analysis
CREATE OR REPLACE VIEW vw_orders_clean AS
SELECT
    order_id,
    customer_id,
    order_status,
    order_purchase_timestamp,
    order_approved_at,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    order_estimated_delivery_date,
    DATEDIFF(
        order_delivered_customer_date,
        order_purchase_timestamp
    ) AS delivery_days,
    CASE
        WHEN order_delivered_customer_date IS NULL THEN 'Not Delivered'
        WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 'Late'
        ELSE 'On Time'
    END AS delivery_status
FROM orders;


-- 2. Customer sales
CREATE OR REPLACE VIEW vw_customer_sales AS
SELECT
    c.customer_unique_id,
    o.order_id,
    o.order_purchase_timestamp,
    oi.product_id,
    oi.seller_id,
    oi.price,
    oi.freight_value,
    (oi.price + oi.freight_value) AS item_total_value
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_items oi
    ON o.order_id = oi.order_id;


-- 3. Customer summary
CREATE OR REPLACE VIEW vw_customer_summary AS
SELECT
    customer_unique_id,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(item_total_value) AS total_spent,
    AVG(item_total_value) AS avg_item_value,
    MAX(order_purchase_timestamp) AS last_purchase_date,
    MIN(order_purchase_timestamp) AS first_purchase_date
FROM vw_customer_sales
GROUP BY customer_unique_id;


-- 4. Product sales
CREATE OR REPLACE VIEW vw_product_sales AS
SELECT
    oi.product_id,
    p.product_category_name,
    COUNT(*) AS units_sold,
    COUNT(DISTINCT oi.order_id) AS orders_count,
    SUM(oi.price) AS product_revenue,
    SUM(oi.freight_value) AS freight_revenue,
    SUM(oi.price + oi.freight_value) AS total_sales_value
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
GROUP BY
    oi.product_id,
    p.product_category_name;


-- 5. Seller sales
CREATE OR REPLACE VIEW vw_seller_sales AS
SELECT
    oi.seller_id,
    s.seller_city,
    s.seller_state,
    COUNT(*) AS units_sold,
    COUNT(DISTINCT oi.order_id) AS orders_count,
    SUM(oi.price) AS product_revenue,
    SUM(oi.freight_value) AS freight_revenue,
    SUM(oi.price + oi.freight_value) AS total_sales_value
FROM order_items oi
JOIN sellers s
    ON oi.seller_id = s.seller_id
GROUP BY
    oi.seller_id,
    s.seller_city,
    s.seller_state;


-- 6. Payment summary
CREATE OR REPLACE VIEW vw_payment_summary AS
SELECT
    payment_type,
    COUNT(*) AS payment_records,
    COUNT(DISTINCT order_id) AS orders_count,
    SUM(payment_value) AS total_payment_value,
    AVG(payment_value) AS avg_payment_value,
    AVG(payment_installments) AS avg_installments
FROM order_payments
GROUP BY payment_type;


-- 7. Review summary
CREATE OR REPLACE VIEW vw_review_summary AS
SELECT
    review_score,
    COUNT(*) AS review_count
FROM order_reviews
GROUP BY review_score
ORDER BY review_score;


-- 8. Monthly sales
CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS sales_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(oi.order_item_id) AS total_items,
    SUM(oi.price) AS product_revenue,
    SUM(oi.freight_value) AS freight_revenue,
    SUM(oi.price + oi.freight_value) AS total_sales_value
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
ORDER BY sales_month;