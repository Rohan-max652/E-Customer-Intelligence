-- DATA QUALITY REPORT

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
  AND order_delivered_customer_date < order_delivered_carrier_date;