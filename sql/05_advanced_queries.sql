-- =============================================================================
-- 05_advanced_queries.sql
-- Advanced analytical queries (MySQL 8 window functions and CTEs).
-- These reproduce the headline findings of the project directly in SQL,
-- and show the techniques used underneath the Python layer.
-- =============================================================================

USE ecommerce_intelligence;

-- -----------------------------------------------------------------------------
-- Q1. RFM segmentation in pure SQL (mirrors python/09_customer_rfm.py and
--     10_customer_segmentation.py)
--     Recency = days since last purchase, Frequency = orders, Monetary = spend.
--     Quantile scores 1-5 use a positional split (ROW_NUMBER), which is what
--     pandas qcut does; F_Score follows the same explicit frequency bands.
--     NOTE: ties inside a quantile boundary can shift a handful of customers
--     versus the Python run (pandas breaks ties by row order).
-- -----------------------------------------------------------------------------
WITH delivered_orders AS (
    SELECT
        o.order_id,
        c.customer_unique_id,
        o.order_purchase_timestamp,
        pay.payment_value
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    LEFT JOIN (
        SELECT order_id, SUM(payment_value) AS payment_value
        FROM order_payments
        GROUP BY order_id
    ) pay ON pay.order_id = o.order_id
    WHERE o.order_status = 'delivered'
),
snapshot AS (
    SELECT DATE_ADD(MAX(order_purchase_timestamp), INTERVAL 1 DAY) AS snap
    FROM delivered_orders
),
customer_rfm AS (
    SELECT
        d.customer_unique_id,
        DATEDIFF(s.snap, MAX(d.order_purchase_timestamp)) AS recency_days,
        COUNT(DISTINCT d.order_id)                        AS frequency,
        SUM(d.payment_value)                              AS monetary
    FROM delivered_orders d
    CROSS JOIN snapshot s
    GROUP BY d.customer_unique_id, s.snap
),
positioned AS (
    SELECT
        *,
        ROW_NUMBER() OVER (ORDER BY recency_days ASC,  customer_unique_id) AS r_rank,
        ROW_NUMBER() OVER (ORDER BY monetary     ASC,  customer_unique_id) AS m_rank,
        COUNT(*)     OVER ()                                               AS customer_count
    FROM customer_rfm
),
scored AS (
    SELECT
        *,
        5 - FLOOR((r_rank - 1) * 5 / customer_count) AS r_score,
        1 + FLOOR((m_rank - 1) * 5 / customer_count) AS m_score,
        CASE
            WHEN frequency = 1 THEN 1
            WHEN frequency = 2 THEN 2
            WHEN frequency = 3 THEN 3
            WHEN frequency <= 5 THEN 4
            ELSE 5
        END AS f_score
    FROM positioned
)
SELECT
    CASE
        WHEN frequency >= 2 AND r_score >= 4 AND f_score >= 4 AND m_score >= 4
             THEN 'Champions'
        WHEN frequency >= 2 AND r_score >= 3 THEN 'Loyal Customers'
        WHEN frequency =  1 AND r_score >= 4 THEN 'Potential Loyalists'
        WHEN frequency >= 2 AND r_score <= 2 THEN 'At Risk'
        ELSE 'Others'
    END                         AS segment,
    COUNT(*)                    AS customers,
    ROUND(AVG(recency_days), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 2)    AS avg_frequency,
    ROUND(AVG(monetary), 2)     AS avg_spend,
    ROUND(SUM(monetary), 2)     AS total_revenue
FROM scored
GROUP BY segment
ORDER BY customers DESC;

-- -----------------------------------------------------------------------------
-- Q2. Monthly revenue: running total and month-over-month growth (LAG)
-- -----------------------------------------------------------------------------
WITH monthly AS (
    SELECT
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
        COUNT(DISTINCT o.order_id)                        AS orders,
        SUM(p.payment_value)                              AS revenue
    FROM orders o
    JOIN (
        SELECT order_id, SUM(payment_value) AS payment_value
        FROM order_payments GROUP BY order_id
    ) p ON p.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY month
)
SELECT
    month,
    orders,
    ROUND(revenue, 2) AS revenue,
    ROUND(SUM(revenue) OVER (ORDER BY month), 2) AS cumulative_revenue,
    ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY month))
          / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 2) AS mom_growth_pct
FROM monthly
ORDER BY month;

-- -----------------------------------------------------------------------------
-- Q3. Seller ranking inside each state + share of that state's revenue
--     Window functions only: no self-join, no correlated subquery.
-- -----------------------------------------------------------------------------
WITH seller_revenue AS (
    SELECT
        s.seller_id,
        s.seller_state,
        COUNT(DISTINCT oi.order_id) AS orders,
        SUM(oi.price)               AS revenue
    FROM order_items oi
    JOIN sellers s ON s.seller_id = oi.seller_id
    JOIN orders  o ON o.order_id  = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY s.seller_id, s.seller_state
)
SELECT
    seller_state,
    seller_id,
    orders,
    ROUND(revenue, 2) AS revenue,
    RANK() OVER (PARTITION BY seller_state ORDER BY revenue DESC) AS rank_in_state,
    ROUND(100 * revenue / SUM(revenue) OVER (PARTITION BY seller_state), 2) AS pct_of_state_revenue
FROM seller_revenue
ORDER BY seller_state, rank_in_state
LIMIT 30;

-- -----------------------------------------------------------------------------
-- Q4. Delivery-time distribution by percentile bucket
--     Answers "how bad is the tail?" - the average hides it.
--     Late = delivered on a later calendar day than the estimate (same rule
--     as python/01_data_cleaning.py: estimated_delay_days > 0).
-- -----------------------------------------------------------------------------
WITH delivery AS (
    SELECT
        FLOOR(TIMESTAMPDIFF(SECOND, order_purchase_timestamp,
                            order_delivered_customer_date) / 86400) AS delivery_days,
        CASE WHEN DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)
             THEN 1 ELSE 0 END AS is_late
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL
)
SELECT
    COUNT(*)                                                    AS delivered_orders,
    ROUND(AVG(delivery_days), 2)                                AS avg_days,
    ROUND(100 * SUM(is_late) / COUNT(*), 2)                     AS late_rate_pct,
    MAX(CASE WHEN pct <= 0.50 THEN delivery_days END)           AS p50_days,
    MAX(CASE WHEN pct <= 0.90 THEN delivery_days END)           AS p90_days,
    MAX(CASE WHEN pct <= 0.99 THEN delivery_days END)           AS p99_days,
    MAX(delivery_days)                                          AS worst_case_days
FROM (
    SELECT delivery_days, is_late,
           PERCENT_RANK() OVER (ORDER BY delivery_days) AS pct
    FROM delivery
) ranked;

-- -----------------------------------------------------------------------------
-- Q5. Cohort retention: month 1 = acquisition month, then follow the cohort
--     forward and measure how many return in month 2, 3, ...
-- -----------------------------------------------------------------------------
WITH first_purchase AS (
    SELECT
        c.customer_unique_id,
        DATE_FORMAT(MIN(o.order_purchase_timestamp), '%Y-%m-01') AS cohort_month
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
activity AS (
    SELECT DISTINCT
        c.customer_unique_id,
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m-01') AS activity_month
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
)
SELECT
    fp.cohort_month,
    TIMESTAMPDIFF(MONTH, fp.cohort_month, a.activity_month) AS month_number,
    COUNT(DISTINCT a.customer_unique_id)                    AS active_customers
FROM first_purchase fp
JOIN activity a ON a.customer_unique_id = fp.customer_unique_id
GROUP BY fp.cohort_month, month_number
HAVING month_number BETWEEN 0 AND 6
ORDER BY fp.cohort_month, month_number;

-- -----------------------------------------------------------------------------
-- Q6. Time between consecutive orders (LAG)
--     Shows whether repeat buyers come back quickly or years later.
-- -----------------------------------------------------------------------------
WITH order_dates AS (
    SELECT
        c.customer_unique_id,
        o.order_purchase_timestamp,
        LAG(o.order_purchase_timestamp) OVER (
            PARTITION BY c.customer_unique_id
            ORDER BY o.order_purchase_timestamp
        ) AS previous_order
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
),
gaps AS (
    SELECT DATEDIFF(order_purchase_timestamp, previous_order) AS days_between_orders
    FROM order_dates
    WHERE previous_order IS NOT NULL
)
SELECT
    CASE
        WHEN days_between_orders <= 30  THEN '01-30 days'
        WHEN days_between_orders <= 90  THEN '31-90 days'
        WHEN days_between_orders <= 180 THEN '91-180 days'
        WHEN days_between_orders <= 365 THEN '181-365 days'
        ELSE '365+ days'
    END            AS gap_bucket,
    COUNT(*)       AS repeat_purchases,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_repeat_purchases,
    ROUND(AVG(days_between_orders), 1) AS avg_days
FROM gaps
GROUP BY gap_bucket
ORDER BY gap_bucket;

-- -----------------------------------------------------------------------------
-- Q7. Top 3 categories per customer state (ROW_NUMBER + PARTITION BY)
-- -----------------------------------------------------------------------------
WITH state_category AS (
    SELECT
        c.customer_state,
        COALESCE(ct.product_category_name_english, p.product_category_name, 'not_defined') AS category,
        SUM(oi.price) AS revenue
    FROM order_items oi
    JOIN orders   o  ON o.order_id  = oi.order_id
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN products p  ON p.product_id  = oi.product_id
    LEFT JOIN product_category_translation ct
           ON ct.product_category_name = p.product_category_name
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_state, category
),
ranked AS (
    SELECT
        customer_state, category, revenue,
        ROW_NUMBER() OVER (PARTITION BY customer_state ORDER BY revenue DESC) AS rn
    FROM state_category
)
SELECT customer_state, category, ROUND(revenue, 2) AS revenue, rn AS rank_in_state
FROM ranked
WHERE rn <= 3
ORDER BY customer_state, rn;

-- -----------------------------------------------------------------------------
-- Q8. Delivery delay -> review score (the link quantified)
--     Buckets by days late, then reports the average score and 1-star share.
-- -----------------------------------------------------------------------------
WITH order_delivery AS (
    SELECT
        order_id,
        DATEDIFF(order_delivered_customer_date, order_estimated_delivery_date) AS days_vs_estimate
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL
)
SELECT
    CASE
        WHEN days_vs_estimate <= -10 THEN '4+ days early'
        WHEN days_vs_estimate <= -1  THEN '1-3 days early'
        WHEN days_vs_estimate = 0    THEN 'On the estimated date'
        WHEN days_vs_estimate <= 5   THEN '1-5 days late'
        WHEN days_vs_estimate <= 15  THEN '6-15 days late'
        ELSE '15+ days late'
    END                              AS delivery_vs_estimate,
    COUNT(*)                         AS reviews,
    ROUND(AVG(r.review_score), 2)    AS avg_review_score,
    ROUND(100 * SUM(r.review_score = 1) / COUNT(*), 2) AS one_star_pct,
    ROUND(100 * SUM(r.review_score = 5) / COUNT(*), 2) AS five_star_pct
FROM order_delivery d
JOIN order_reviews r ON r.order_id = d.order_id
GROUP BY delivery_vs_estimate
ORDER BY avg_review_score DESC;

-- -----------------------------------------------------------------------------
-- Q9. Pareto check: how much revenue do the top 10 categories carry?
--     Cumulative share via SUM() OVER (ORDER BY ...) - no loop needed.
-- -----------------------------------------------------------------------------
WITH category_revenue AS (
    SELECT
        COALESCE(ct.product_category_name_english, p.product_category_name, 'not_defined') AS category,
        SUM(oi.price) AS revenue
    FROM order_items oi
    JOIN orders   o ON o.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    LEFT JOIN product_category_translation ct
           ON ct.product_category_name = p.product_category_name
    WHERE o.order_status = 'delivered'
    GROUP BY category
),
ranked AS (
    SELECT
        category,
        revenue,
        ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rn,
        SUM(revenue) OVER ()                       AS total_revenue,
        SUM(revenue) OVER (ORDER BY revenue DESC)  AS running_revenue
    FROM category_revenue
)
SELECT
    rn,
    category,
    ROUND(revenue, 2)                                   AS revenue,
    ROUND(100 * running_revenue / total_revenue, 2)     AS cumulative_share_pct
FROM ranked
ORDER BY rn
LIMIT 15;
