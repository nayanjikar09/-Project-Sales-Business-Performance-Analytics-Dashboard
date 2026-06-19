"""
NOTEBOOK 03 — SQL ANALYSIS
Run: python3 notebooks/03_sql_analysis.py
All SQL queries run against SQLite and results saved to CSV.
"""

import pandas as pd
import sqlite3
import os
import warnings
warnings.filterwarnings("ignore")

print("=" * 60)
print("  STEP 3: SQL BUSINESS ANALYSIS")
print("=" * 60)

conn = sqlite3.connect("data/processed/olist.db")
SQL_OUT = "data/processed/sql_results"
os.makedirs(SQL_OUT, exist_ok=True)

def run_query(name, sql, description):
    print(f"\n🔍 {description}")
    df = pd.read_sql_query(sql, conn)
    df.to_csv(f"{SQL_OUT}/{name}.csv", index=False)
    print(df.to_string(index=False, max_rows=10))
    print(f"   → Saved: {SQL_OUT}/{name}.csv ({len(df)} rows)")
    return df

# ── QUERY 1: Monthly Revenue Trend (MIS Core KPI) ────────────────────────────
q1 = run_query("01_monthly_revenue", """
    SELECT
        o.order_yearmonth                                  AS month,
        ROUND(SUM(p.payment_value), 2)                    AS total_revenue,
        COUNT(DISTINCT o.order_id)                        AS total_orders,
        ROUND(AVG(p.payment_value), 2)                    AS avg_order_value,
        ROUND(SUM(p.payment_value) /
              LAG(SUM(p.payment_value), 1) OVER
              (ORDER BY o.order_yearmonth) * 100 - 100, 1) AS mom_growth_pct
    FROM orders o
    JOIN payments p ON o.order_id = p.order_id
    GROUP BY o.order_yearmonth
    ORDER BY o.order_yearmonth
""", "Query 1: Monthly Revenue Trend with MoM Growth")

# ── QUERY 2: Top 10 Categories by Revenue ────────────────────────────────────
q2 = run_query("02_top_categories", """
    SELECT
        COALESCE(c.product_category_name_english, 'unknown') AS category,
        ROUND(SUM(i.price), 2)                               AS revenue,
        COUNT(i.order_item_id)                               AS units_sold,
        ROUND(AVG(i.price), 2)                               AS avg_price,
        ROUND(AVG(i.freight_value), 2)                       AS avg_freight,
        ROUND(SUM(i.price) * 100.0 /
              (SELECT SUM(price) FROM order_items), 2)       AS revenue_pct
    FROM order_items i
    JOIN products p  ON i.product_id = p.product_id
    LEFT JOIN category c ON p.product_category_name = c.product_category_name
    GROUP BY category
    ORDER BY revenue DESC
    LIMIT 10
""", "Query 2: Top 10 Product Categories by Revenue")

# ── QUERY 3: Customer Retention Analysis ─────────────────────────────────────
q3 = run_query("03_customer_retention", """
    SELECT
        CASE WHEN order_count > 1 THEN 'Repeat Buyer' ELSE 'One-Time Buyer' END AS customer_type,
        COUNT(*)                                                   AS customers,
        ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)       AS percentage,
        ROUND(AVG(total_spent), 2)                                AS avg_lifetime_value
    FROM (
        SELECT
            c.customer_unique_id,
            COUNT(o.order_id)           AS order_count,
            SUM(p.payment_value)        AS total_spent
        FROM orders o
        JOIN customers c  ON o.customer_id  = c.customer_id
        JOIN payments  p  ON o.order_id     = p.order_id
        GROUP BY c.customer_unique_id
    ) sub
    GROUP BY customer_type
""", "Query 3: Customer Retention — Repeat vs One-Time Buyers")

# ── QUERY 4: Seller Performance with Window Functions ─────────────────────────
q4 = run_query("04_seller_performance", """
    SELECT
        i.seller_id,
        s.seller_state,
        ROUND(SUM(i.price), 2)                                        AS total_revenue,
        COUNT(DISTINCT i.order_id)                                    AS orders_fulfilled,
        ROUND(AVG(i.price), 2)                                        AS avg_item_price,
        ROUND(AVG(r.review_score), 2)                                 AS avg_rating,
        RANK()  OVER (ORDER BY SUM(i.price) DESC)                     AS revenue_rank,
        NTILE(4) OVER (ORDER BY SUM(i.price) DESC)                    AS revenue_quartile
    FROM order_items i
    JOIN sellers s  ON i.seller_id  = s.seller_id
    JOIN orders  o  ON i.order_id   = o.order_id
    JOIN reviews r  ON o.order_id   = r.order_id
    GROUP BY i.seller_id, s.seller_state
    ORDER BY revenue_rank
    LIMIT 15
""", "Query 4: Seller Performance Ranking (Window Functions)")

# ── QUERY 5: Delivery SLA & Review Impact ────────────────────────────────────
q5 = run_query("05_delivery_sla", """
    SELECT
        CASE
            WHEN o.delivery_delay_days < -3 THEN 'Very Early (3+ days)'
            WHEN o.delivery_delay_days < 0  THEN 'Early'
            WHEN o.delivery_delay_days = 0  THEN 'On Time'
            WHEN o.delivery_delay_days <= 3 THEN 'Slightly Late (1-3 days)'
            WHEN o.delivery_delay_days <= 7 THEN 'Late (4-7 days)'
            ELSE 'Very Late (7+ days)'
        END                              AS delivery_status,
        COUNT(*)                         AS order_count,
        ROUND(AVG(r.review_score), 2)   AS avg_review_score,
        ROUND(COUNT(*) * 100.0 /
              SUM(COUNT(*)) OVER (), 2) AS pct_of_orders
    FROM orders  o
    JOIN reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY delivery_status
    ORDER BY avg_review_score DESC
""", "Query 5: Delivery SLA Performance vs Customer Satisfaction")

# ── QUERY 6: Quarterly P&L Summary ───────────────────────────────────────────
q6 = run_query("06_quarterly_pnl", """
    SELECT
        o.order_year                           AS year,
        o.order_quarter                        AS quarter,
        ROUND(SUM(p.payment_value), 2)         AS gross_revenue,
        ROUND(SUM(i.freight_value), 2)         AS total_freight_cost,
        ROUND(SUM(p.payment_value)
              - SUM(i.freight_value), 2)       AS net_revenue_proxy,
        COUNT(DISTINCT o.order_id)             AS total_orders,
        ROUND(AVG(p.payment_value), 2)         AS aov,
        ROUND(AVG(r.review_score), 2)          AS avg_satisfaction
    FROM orders o
    JOIN payments   p ON o.order_id = p.order_id
    JOIN order_items i ON o.order_id = i.order_id
    JOIN reviews    r ON o.order_id = r.order_id
    GROUP BY o.order_year, o.order_quarter
    ORDER BY o.order_year, o.order_quarter
""", "Query 6: Quarterly P&L Summary (Revenue, Freight, Net)")

# ── QUERY 7: Payment Method Analysis ─────────────────────────────────────────
q7 = run_query("07_payment_analysis", """
    SELECT
        payment_type,
        COUNT(*)                                    AS transactions,
        ROUND(SUM(payment_value), 2)               AS total_value,
        ROUND(AVG(payment_value), 2)               AS avg_value,
        ROUND(AVG(payment_installments), 2)        AS avg_installments,
        ROUND(COUNT(*) * 100.0 /
              SUM(COUNT(*)) OVER (), 2)            AS share_pct
    FROM payments
    GROUP BY payment_type
    ORDER BY total_value DESC
""", "Query 7: Payment Method Distribution & Value")

# ── QUERY 8: CTE — Running Revenue Total ─────────────────────────────────────
q8 = run_query("08_running_revenue", """
    WITH monthly_rev AS (
        SELECT
            o.order_yearmonth AS month,
            ROUND(SUM(p.payment_value), 2) AS monthly_revenue
        FROM orders o
        JOIN payments p ON o.order_id = p.order_id
        GROUP BY o.order_yearmonth
    )
    SELECT
        month,
        monthly_revenue,
        ROUND(SUM(monthly_revenue) OVER
              (ORDER BY month ROWS UNBOUNDED PRECEDING), 2) AS running_total,
        ROUND(AVG(monthly_revenue) OVER
              (ORDER BY month ROWS 2 PRECEDING), 2)         AS rolling_3m_avg
    FROM monthly_rev
    ORDER BY month
""", "Query 8: CTE — Running Revenue Total & 3-Month Rolling Average")

conn.close()

print(f"""
{'=' * 60}
  ✅ STEP 3 COMPLETE — 8 SQL Queries Run
{'=' * 60}

  Results saved to: data/processed/sql_results/
  01_monthly_revenue.csv    — Revenue trend + MoM growth
  02_top_categories.csv     — Top 10 categories by GMV
  03_customer_retention.csv — Repeat vs one-time buyers
  04_seller_performance.csv — Seller rankings (window funcs)
  05_delivery_sla.csv       — Delivery status vs review score
  06_quarterly_pnl.csv      — Quarterly P&L summary
  07_payment_analysis.csv   — Payment method breakdown
  08_running_revenue.csv    — CTE + rolling averages

  SQL concepts used:
  ✅ JOINs (INNER, LEFT)   ✅ GROUP BY + aggregations
  ✅ Window functions       ✅ CTEs (WITH clause)
  ✅ CASE WHEN              ✅ Subqueries
  ✅ OVER() with PARTITION  ✅ RANK(), NTILE(), LAG()
""")
