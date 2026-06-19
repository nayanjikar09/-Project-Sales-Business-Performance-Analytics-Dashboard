-- ============================================================
-- OLIST SALES ANALYTICS — BUSINESS QUERIES
-- All queries run on SQLite (data/processed/olist.db)
-- ============================================================

-- ── Q1: Monthly Revenue Trend (MIS Core KPI) ─────────────────────────────────
-- Shows month-over-month revenue, order count, AOV, and growth %
SELECT
    o.order_yearmonth                                   AS month,
    ROUND(SUM(p.payment_value), 2)                     AS total_revenue,
    COUNT(DISTINCT o.order_id)                         AS total_orders,
    ROUND(AVG(p.payment_value), 2)                     AS avg_order_value,
    ROUND(
        SUM(p.payment_value) /
        LAG(SUM(p.payment_value), 1)
            OVER (ORDER BY o.order_yearmonth) * 100 - 100
    , 1)                                               AS mom_growth_pct
FROM orders  o
JOIN payments p ON o.order_id = p.order_id
GROUP BY o.order_yearmonth
ORDER BY o.order_yearmonth;


-- ── Q2: Top 10 Categories by Revenue with % Share ────────────────────────────
SELECT
    COALESCE(c.product_category_name_english, 'unknown') AS category,
    ROUND(SUM(i.price), 2)                               AS revenue,
    COUNT(i.order_item_id)                               AS units_sold,
    ROUND(AVG(i.price), 2)                               AS avg_price,
    ROUND(AVG(i.freight_value), 2)                       AS avg_freight,
    ROUND(
        SUM(i.price) * 100.0 / (SELECT SUM(price) FROM order_items)
    , 2)                                                 AS revenue_share_pct
FROM order_items i
JOIN products  p ON i.product_id = p.product_id
LEFT JOIN category c ON p.product_category_name = c.product_category_name
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;


-- ── Q3: Customer Retention (Repeat vs One-Time Buyers) ───────────────────────
SELECT
    CASE WHEN order_count > 1 THEN 'Repeat Buyer' ELSE 'One-Time Buyer' END AS customer_type,
    COUNT(*)                                                  AS customers,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)      AS percentage,
    ROUND(AVG(total_spent), 2)                               AS avg_lifetime_value
FROM (
    SELECT
        c.customer_unique_id,
        COUNT(o.order_id)    AS order_count,
        SUM(p.payment_value) AS total_spent
    FROM orders   o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN payments  p ON o.order_id    = p.order_id
    GROUP BY c.customer_unique_id
) sub
GROUP BY customer_type;


-- ── Q4: Seller Performance Ranking (RANK + NTILE window functions) ─────────
SELECT
    i.seller_id,
    s.seller_state,
    ROUND(SUM(i.price), 2)                                         AS total_revenue,
    COUNT(DISTINCT i.order_id)                                     AS orders_fulfilled,
    ROUND(AVG(i.price), 2)                                         AS avg_item_price,
    ROUND(AVG(r.review_score), 2)                                  AS avg_rating,
    RANK()   OVER (ORDER BY SUM(i.price) DESC)                     AS revenue_rank,
    NTILE(4) OVER (ORDER BY SUM(i.price) DESC)                     AS revenue_quartile
FROM order_items i
JOIN sellers s ON i.seller_id = s.seller_id
JOIN orders  o ON i.order_id  = o.order_id
JOIN reviews r ON o.order_id  = r.order_id
GROUP BY i.seller_id, s.seller_state
ORDER BY revenue_rank
LIMIT 20;


-- ── Q5: Delivery SLA vs Customer Satisfaction ────────────────────────────────
SELECT
    CASE
        WHEN o.delivery_delay_days < -3  THEN '1. Very Early (3+ days)'
        WHEN o.delivery_delay_days <  0  THEN '2. Early'
        WHEN o.delivery_delay_days =  0  THEN '3. On Time'
        WHEN o.delivery_delay_days <= 3  THEN '4. Slightly Late (1-3d)'
        WHEN o.delivery_delay_days <= 7  THEN '5. Late (4-7d)'
        ELSE                                  '6. Very Late (7+ days)'
    END                               AS delivery_status,
    COUNT(*)                          AS order_count,
    ROUND(AVG(r.review_score), 2)    AS avg_review_score,
    ROUND(COUNT(*) * 100.0 /
          SUM(COUNT(*)) OVER (), 2)  AS pct_of_orders
FROM orders  o
JOIN reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
GROUP BY delivery_status
ORDER BY delivery_status;


-- ── Q6: Quarterly P&L Summary ────────────────────────────────────────────────
SELECT
    o.order_year                            AS year,
    o.order_quarter                         AS quarter,
    ROUND(SUM(p.payment_value), 2)          AS gross_revenue,
    ROUND(SUM(i.freight_value), 2)          AS total_freight_cost,
    ROUND(SUM(p.payment_value)
          - SUM(i.freight_value), 2)        AS net_revenue_proxy,
    COUNT(DISTINCT o.order_id)             AS total_orders,
    ROUND(AVG(p.payment_value), 2)          AS aov,
    ROUND(AVG(r.review_score), 2)           AS avg_satisfaction
FROM orders      o
JOIN payments    p ON o.order_id = p.order_id
JOIN order_items i ON o.order_id = i.order_id
JOIN reviews     r ON o.order_id = r.order_id
GROUP BY o.order_year, o.order_quarter
ORDER BY o.order_year, o.order_quarter;


-- ── Q7: Payment Method Analysis ──────────────────────────────────────────────
SELECT
    payment_type,
    COUNT(*)                                     AS transactions,
    ROUND(SUM(payment_value), 2)                AS total_value,
    ROUND(AVG(payment_value), 2)                AS avg_value,
    ROUND(AVG(payment_installments), 2)         AS avg_installments,
    ROUND(COUNT(*) * 100.0 /
          SUM(COUNT(*)) OVER (), 2)             AS share_pct
FROM payments
GROUP BY payment_type
ORDER BY total_value DESC;


-- ── Q8: CTE — Running Total + 3-Month Rolling Average ───────────────────────
WITH monthly_rev AS (
    SELECT
        o.order_yearmonth                    AS month,
        ROUND(SUM(p.payment_value), 2)       AS monthly_revenue
    FROM orders   o
    JOIN payments p ON o.order_id = p.order_id
    GROUP BY o.order_yearmonth
)
SELECT
    month,
    monthly_revenue,
    ROUND(SUM(monthly_revenue)
          OVER (ORDER BY month
                ROWS UNBOUNDED PRECEDING), 2)  AS running_total,
    ROUND(AVG(monthly_revenue)
          OVER (ORDER BY month
                ROWS 2 PRECEDING), 2)          AS rolling_3m_avg
FROM monthly_rev
ORDER BY month;


-- ── Q9: Subquery — Orders Above Average Value ────────────────────────────────
SELECT
    o.order_id,
    o.order_yearmonth,
    p.payment_value,
    o.delivery_delay_days,
    r.review_score
FROM orders   o
JOIN payments p ON o.order_id = p.order_id
JOIN reviews  r ON o.order_id = r.order_id
WHERE p.payment_value > (SELECT AVG(payment_value) FROM payments)
ORDER BY p.payment_value DESC
LIMIT 20;


-- ── Q10: State-Level Revenue & Delivery Performance ──────────────────────────
SELECT
    s.seller_state,
    COUNT(DISTINCT i.order_id)              AS total_orders,
    ROUND(SUM(i.price), 2)                  AS total_revenue,
    ROUND(AVG(o.delivery_delay_days), 1)    AS avg_delay_days,
    ROUND(AVG(r.review_score), 2)           AS avg_review,
    SUM(o.is_late)                          AS late_orders,
    ROUND(SUM(o.is_late) * 100.0 /
          COUNT(*), 1)                      AS late_pct
FROM order_items i
JOIN sellers  s ON i.seller_id = s.seller_id
JOIN orders   o ON i.order_id  = o.order_id
JOIN reviews  r ON o.order_id  = r.order_id
GROUP BY s.seller_state
ORDER BY total_revenue DESC;
