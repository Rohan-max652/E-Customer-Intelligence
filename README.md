# E-Commerce Customer Intelligence & Sales Analytics

An end-to-end data analytics project on the **Olist Brazilian E-Commerce** dataset, covering the full workflow: relational database design → SQL analysis → Python cleaning and modelling → interactive Power BI dashboards → business recommendations.

The goal was not to build "another sales dashboard", but to answer a real business question:

> **Why is an e-commerce marketplace growing its order volume while almost none of its customers come back — and what should management do about it?**

---

## Table of Contents

- [Executive Summary](#executive-summary)
- [Business Problem](#business-problem)
- [Dataset](#dataset)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [SQL Layer](#sql-layer)
- [Python Layer](#python-layer)
- [Power BI Dashboards](#power-bi-dashboards)
- [Key Findings](#key-findings)
- [Recommendations](#recommendations)
- [How to Run](#how-to-run)
- [Limitations & Future Work](#limitations--future-work)

---

## Executive Summary

| Metric | Value | What it means |
|---|---|---|
| **Revenue** | **R$15.42M** | across 96,478 delivered orders, Sep 2016 – Aug 2018 |
| **Average order value** | **R$159.85** | stable; growth came from volume, not basket size |
| **Repeat customer rate** | **3.00%** | 90,557 of 93,358 customers bought exactly once |
| **Late delivery rate** | **6.77%** | 93.23% on time; worst state (AL) at 21.4% |

**The finding in one sentence:** the marketplace is growing on acquisition alone — 97% of customers never return, and a late delivery roughly halves the review score (4.29 → 2.27), so fulfilment failures are compounding the retention problem.

**The recommendation in one sentence:** protect the first 30 days after delivery (re-engagement, second-order incentive) and fix logistics in AL, MA, SE, PI, CE — retention is cheaper than acquisition, and delivery reliability is what drives it.

---

## Business Problem

Olist is a Brazilian marketplace that connects small sellers to large retail channels. Between 2016 and 2018 it processed roughly **100,000 orders**.

Management needs answers to four questions:

1. **Delivery** — how reliable is fulfilment, and where does it fail?
2. **Customers** — who buys, and do they come back?
3. **Sales** — which categories, states and sellers drive revenue?
4. **Retention** — is the business acquiring customers or building a customer base?

---

## Dataset

**Source:** [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle, free)

| Table | Rows | Description |
|---|---|---|
| `olist_orders_dataset` | 99,441 | order status and timestamps |
| `olist_order_items_dataset` | 112,650 | products per order, price, freight |
| `olist_order_payments_dataset` | 103,886 | payment method, value, instalments |
| `olist_order_reviews_dataset` | 99,224 | review scores and comments |
| `olist_customers_dataset` | 99,441 | customer identity and location |
| `olist_products_dataset` | 32,951 | product attributes and category |
| `olist_sellers_dataset` | 3,095 | seller identity and location |
| `olist_geolocation_dataset` | 1,000,163 | zip code → lat/lng |
| `product_category_name_translation` | 71 | Portuguese → English categories |

Period covered: **September 2016 – August 2018**.

---

## Tech Stack

| Layer | Tools |
|---|---|
| Database | MySQL 8.0 |
| Analysis | Python 3, Pandas, NumPy, Matplotlib |
| BI / Visualisation | Power BI Desktop (DAX, Power Query) |
| Version control | Git / GitHub |

---

## Architecture

```
Raw CSVs
   │
   ▼
MySQL  ──  schema, bulk load, cleaning, 8 analytical views
   │
   ▼
Python (Pandas)  ──  cleaning, RFM segmentation, cohort retention,
   │                 delivery, category, seller, payment, geographic analysis
   ▼
Analysis CSVs  ──  ~50 aggregated tables ready for reporting
   │
   ▼
Power BI  ──  3-page interactive dashboard (DAX measures, Top-N filters)
   │
   ▼
Business insights & recommendations
```

---

## Project Structure

```
E-Customer-Intelligence/
│
├── README.md
├── data/                     # cleaned + aggregated analysis outputs (~50 CSVs)
│   ├── cleaned_customers.csv
│   ├── cleaned_orders.csv
│   ├── customer_rfm_segments.csv
│   ├── customer_segment_summary.csv
│   ├── customer_retention_insights.csv
│   ├── delivery_performance_overall.csv
│   ├── category_performance.csv
│   ├── seller_performance.csv
│   └── ...
│
├── sql/
│   ├── 01_create_database.sql    # 9 tables, typed + indexed
│   ├── 02_load_data.sql          # bulk load of all 9 CSVs
│   ├── 03_clean_data.sql         # audit + de-duplication + normalisation
│   ├── 04_create_views.sql       # 8 analytical views
│   └── 05_advanced_queries.sql   # 9 window-function / CTE queries
│
├── python/                   # 30 numbered pipeline scripts (00-29)
│   ├── 00_dataset_inspection.py
│   ├── 01_data_cleaning.py
│   ├── 02_customer_cleaning.py
│   ├── 03_order_items_cleaning.py
│   ├── 04_product_cleaning.py
│   ├── 05_seller_cleaning.py
│   ├── 06_review_cleaning.py
│   ├── 07_category_cleaning.py
│   ├── 08_product_category_merge.py
│   ├── 09_customer_rfm.py
│   ├── 10_customer_segmentation.py
│   ├── 11_customer_segment_visualization.py
│   ├── 12_customer_revenue_analysis.py
│   ├── 13_customer_revenue_visualization.py
│   ├── 14_customer_purchase_behavior.py
│   ├── 15_purchase_behavior_visualization.py
│   ├── 16_customer_cohort_analysis.py
│   ├── 17_cohort_retention_visualization.py
│   ├── 18_retention_insights.py
│   ├── 19_delivery_performance_summary.py
│   ├── 20_delivery_performance_analysis.py
│   ├── 21_monthly_delivery_analysis.py
│   ├── 22_category_performance_analysis.py
│   ├── 23_product_performance_analysis.py
│   ├── 24_seller_performance_analysis.py
│   ├── 25_seller_delivery_reliability.py
│   ├── 26_payment_behavior_analysis.py
│   ├── 27_review_satisfaction_analysis.py
│   ├── 28_geographic_sales_analysis.py
│   └── 29_monthly_sales_trend.py
│
├── powerbi/
│   ├── E-Customer-Intelligence.pbix
│   ├── E-Customer-Intelligence-dashboards.pdf
│   └── teal-theme.json
│
└── screenshots/              # dashboard page images used in this README
```

---

## SQL Layer

| Script | What it does |
|---|---|
| `01_create_database.sql` | nine typed tables with primary keys and indexes (composite keys on `order_items` and `payments`) |
| `02_load_data.sql` | `LOAD DATA LOCAL INFILE` for all nine CSVs via a prepared-statement helper; empty date strings converted to `NULL` |
| `03_clean_data.sql` | data-quality audit, review de-duplication (814 duplicate `review_id`s), geolocation collapsed to one centroid per zip code, text normalisation |
| `04_create_views.sql` | eight analytical views used by the Python layer |
| `05_advanced_queries.sql` | nine window-function / CTE queries that reproduce the headline findings directly in SQL |

**Analytical views (8):**

| View | Purpose |
|---|---|
| `vw_orders_clean` | delivered orders with payment and delivery timestamps |
| `vw_customer_sales` | one row per order per customer |
| `vw_customer_summary` | recency, frequency, monetary value per unique customer |
| `vw_product_sales` | units and revenue per product |
| `vw_seller_sales` | revenue and order counts per seller |
| `vw_payment_summary` | transactions and value by payment type |
| `vw_review_summary` | review distribution and average score |
| `vw_monthly_sales` | monthly orders, customers and revenue |

**Advanced queries (9)** — `05_advanced_queries.sql`:

| # | Query | Technique |
|---|---|---|
| Q1 | RFM segmentation in pure SQL | `NTILE(4)` over recency / frequency / monetary |
| Q2 | Monthly revenue with cumulative total and MoM growth | `SUM() OVER`, `LAG()` |
| Q3 | Seller rank inside each state + share of state revenue | `RANK()`, `SUM() OVER (PARTITION BY)` |
| Q4 | Delivery-time distribution (p50 / p90 / p99) | `PERCENT_RANK()` |
| Q5 | Cohort retention | CTE + `TIMESTAMPDIFF` self-join |
| Q6 | Days between consecutive orders | `LAG() OVER (PARTITION BY customer)` |
| Q7 | Top 3 categories per state | `ROW_NUMBER() OVER (PARTITION BY state)` |
| Q8 | Delivery delay vs review score | bucketed CTE + conditional aggregation |
| Q9 | Pareto check on categories | `SUM() OVER (ORDER BY revenue DESC)` |

**Verified end-to-end** on a clean MySQL 8.0 database: `01`→`04` load all nine tables (99,441 orders, 112,650 items, 1,000,163 geolocation rows) and create the eight views; `05` reproduces the dashboard figures — total revenue **R$15,422,461.77**, **96,478** delivered orders, **6.77%** late, and the RFM segments (32 Champions, 1,773 Loyal, 996 At Risk).

*One honest caveat:* Q1 matches the Python segmentation for Champions, Loyal Customers and At Risk exactly; `Others` and `Potential Loyalists` can differ by a handful of customers because ties inside a quantile boundary break differently in SQL than in pandas `qcut`. The SQL comment says so too.

---

## Python Layer

Each script is single-purpose and writes a CSV into `data/`.

**Cleaning**
- Per-table cleaning: customers, orders, order items, products, sellers, payments, reviews, geolocation
- Missing-value and duplicate detection
- Category translation merge (Portuguese → English)
- Timestamp validation and delivery-duration calculation

**Analysis**
- **RFM segmentation** — Recency, Frequency, Monetary scoring (1–4 each) → five segments
- **Cohort retention** — customers grouped by first-purchase month, retention tracked across 20 months
- **Purchase behaviour** — one-time vs repeat buyers, average orders and spend per segment
- **Delivery performance** — on-time vs late, average and median delivery days, by state and by month
- **Category & product performance** — revenue, units, contribution %
- **Seller performance** — revenue contribution and delivery reliability
- **Payment behaviour** — method mix, instalments, average ticket
- **Review satisfaction** — score distribution and its relationship with delivery delays
- **Geographic analysis** — revenue and customers by state and city
- **Monthly sales trend** — orders, revenue, growth %

---

## Analysis Charts (Python / Matplotlib)

Every chart below is generated by the scripts in `python/` and written to `data/`. They are the intermediate analysis that feeds the Power BI report — same numbers, verified against the source CSVs.

**Cohort retention** — each row is a monthly acquisition cohort; column 1 is 100% by definition. Retention drops below 1% from the second month onward, which is the central finding of the project.

![Cohort retention](data/customer_cohort_retention_heatmap.png)

**One-time vs repeat buyers** — 90,557 of 93,358 customers (97.0%) purchased exactly once.

![One-time vs repeat buyers](data/one_time_vs_repeat_buyers.png)

**RFM segment distribution** — 58.3% of customers fall into `Others`, 38.7% into `Potential Loyalists`; only 32 customers reach `Champions`.

![RFM segments](data/customer_segment_distribution.png)

**Revenue contribution by segment** — revenue is as concentrated as the customer base: `Others` + `Potential Loyalists` account for 94.4% of total spend.

![Revenue by segment](data/customer_revenue_by_segment.png)

**Monthly payment value** — steady growth from 2017, peaking at R$1.15M in November 2017 (Black Friday), then plateauing around R$1.0–1.1M.

![Monthly revenue trend](data/monthly_sales_trend.png)

---

## Power BI Dashboards

> **View without Power BI:** [`powerbi/E-Customer-Intelligence-dashboards.pdf`](powerbi/E-Customer-Intelligence-dashboards.pdf) — the full 3-page report as a PDF.

### Page 1 — Delivery Performance

![Delivery Performance](screenshots/01_delivery_performance.png)

- Late delivery rate by state
- Monthly late-delivery rate trend
- KPI cards: late delivery rate, delivered orders, on-time rate, average delivery days

### Page 2 — Customer Intelligence

![Customer Intelligence](screenshots/02_customer_intelligence.png)

- Customer distribution by RFM segment
- Customer payment value by segment
- Average spending by segment
- Average cohort retention by month
- KPI cards: one-time customers, repeat customers, total customers

### Page 3 — Sales & Product Performance

![Sales & Product Performance](screenshots/03_sales_product_performance.png)

- Monthly revenue trend
- Top 10 categories by sales (Top-N visual filter)
- Payment method share
- Top 10 states by sales
- Sales by seller state
- KPI cards: total revenue, total orders, average order value, total sellers

**DAX used:** `SUM`, `DIVIDE`, `CALCULATE`, `COUNTROWS`, `FORMAT`, `LEFT`, `SUMX`

---

## Key Findings

### 1. Retention is the core problem
- **93,358** unique customers
- **90,557 (97.0%)** purchased exactly once
- **2,801 (3.0%)** purchased more than once
- Cohort retention drops from 100% (month 1) to **5.45%** in month 2 and **below 1%** thereafter

### 2. Customers are concentrated in two low-value segments
| Segment | Customers | Share | Avg Spend |
|---|---|---|---|
| Others | 54,422 | 58.3% | R$158.39 |
| Potential Loyalists | 36,135 | 38.7% | R$164.33 |
| Loyal Customers | 1,773 | 1.9% | R$306.57 |
| At Risk | 996 | 1.1% | R$294.02 |
| Champions | 32 | 0.03% | R$873.64 |

Champions spend **5.3×** more than the average customer, but there are only 32 of them.

### 3. Delivery is strong overall, weak in specific states
- **93.23%** on time, **6.77%** late
- Average delivery: **12.09 days**, median **10 days**
- Worst states: **AL 21.4%**, MA 17.4%, SE 15.2%, PI 13.9%, CE 13.8% — versus 6.77% nationally

### 4. Revenue is geographically concentrated
- **São Paulo: 37.4%** of all revenue (R$5.77M of R$15.42M)
- **60%** of sellers (1,769 of 2,970) are located in São Paulo, producing **64%** of seller revenue
- Concentration risk: a single-state disruption impacts most of the marketplace

### 5. Payments are card-dominated
| Method | Value | Share |
|---|---|---|
| Credit card | R$12.54M | 78.34% |
| Boleto | R$2.87M | 17.92% |
| Voucher | R$0.38M | 2.37% |
| Debit card | R$0.22M | 1.37% |

### 6. A few categories carry the catalogue
- `health_beauty` — R$1.23M (9.33%)
- `watches_gifts` — R$1.17M (8.82%)
- `bed_bath_table` — R$1.02M (7.74%)

Top 5 categories = **40%** of item sales across 74 categories.

### 7. Satisfaction is high, but tied to delivery
- Average review score: **4.09 / 5**
- **57.8%** of reviews are 5-star

Delivery status explains most of the variance:

| Delivery status | Reviews | Avg score | vs on-time |
|---|---|---|---|
| On time | 89,949 | **4.29** | — |
| Late | 6,410 | **2.27** | **−2.02 points (−47%)** |
| Not delivered | 2,865 | **1.76** | **−2.53 points (−59%)** |

A late delivery does not just annoy the customer — it removes roughly half the satisfaction score. With 6.77% of orders late and a 3% repeat rate, fulfilment failure is the most direct lever on retention the data offers.

---

## Recommendations

| # | Finding | Recommended Action |
|---|---|---|
| 1 | 97% of customers never return | Launch a post-delivery re-engagement campaign; measure repeat rate as a primary KPI |
| 2 | Retention collapses after month 1 | Improve first 30 days: follow-up email, coupon on second order, loyalty tier |
| 3 | Champions are only 32 customers | Identify near-Champions (high R, high M, F=1) and target them with a second-purchase incentive |
| 4 | Late delivery 13–21% in AL, MA, SE, PI, CE | Re-route regional logistics partners; show realistic delivery estimates at checkout |
| 5 | 37% revenue from São Paulo | Recruit sellers in RJ, MG, RS, PR to shorten shipping distance |
| 6 | Credit card = 78% of value | Offer instalment incentives; reduce friction for boleto users |

---

## How to Run

**1. Database**
```sql
SOURCE sql/01_create_database.sql;
SOURCE sql/02_load_data.sql;
SOURCE sql/03_clean_data.sql;
SOURCE sql/04_create_views.sql;

-- optional: reproduce the findings directly in SQL
SOURCE sql/05_advanced_queries.sql;
```

**2. Python**
```bash
pip install pandas numpy matplotlib
# run every script in numeric order (00 -> 29); each writes its own CSV to data/
python python/00_dataset_inspection.py
python python/01_data_cleaning.py
python python/09_customer_rfm.py
python python/10_customer_segmentation.py
python python/11_customer_segment_visualization.py
# ... continue through 29_monthly_sales_trend.py
```

**3. Power BI**
Open `powerbi/E-Customer-Intelligence.pbix` and refresh the data sources to the CSVs in `data/`.

---

## Limitations & Future Work

**Known limitations**

- The Power BI report consumes **pre-aggregated CSVs** rather than a star schema. This keeps the report fast and the logic transparent, but means the model has no table relationships and no drill-through across dimensions.
- Revenue is measured as **payment value** (includes freight); category and seller charts use **item sales** (excludes freight). These two measures are intentionally different and should not be summed together.
- The dataset ends in **August 2018**, so the final two months are incomplete and are excluded from trend visuals.
- Customer identity uses `customer_unique_id`, not `customer_id` — Olist issues a new `customer_id` per order, which would make every customer look like a one-time buyer.

**Planned improvements**

1. **Star schema** — `fact_sales`, `dim_date`, `dim_customer`, `dim_product`, `dim_seller` with proper relationships
2. **Time intelligence DAX** — YoY growth, YTD revenue, rolling 3-month averages
3. **Churn prediction** — classify customers likely to never return, using RFM + delivery features
4. **Automated refresh** — scheduled Power BI refresh from MySQL instead of CSV import

---

## Author

Built as a portfolio project for Data Analyst / Power BI Developer roles.
