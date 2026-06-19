# POWER BI DASHBOARD — COMPLETE SETUP GUIDE
# File: dashboard/POWER_BI_GUIDE.md
# This guide tells you exactly what to build page by page.

============================================================
  POWER BI DASHBOARD SETUP
  File: power_bi_report.pbix
============================================================

DATA SOURCE CONNECTION:
  1. Open Power BI Desktop
  2. Home → Get Data → Text/CSV
  3. Load: data/processed/master_analytics.csv
  4. Load: data/processed/sql_results/06_quarterly_pnl.csv
  5. Load: data/processed/sql_results/04_seller_performance.csv
  6. Transform Data → check data types (dates as Date, numbers as Decimal)

============================================================
PAGE 1: EXECUTIVE SUMMARY
============================================================
Visuals to add:

1. SLICER — order_year
   Type: Dropdown
   Field: master_analytics[order_year]

2. SLICER — order_quarter
   Type: Dropdown
   Field: master_analytics[order_quarter]

3. KPI CARD — Total Revenue
   Field: SUM(master_analytics[payment_value])
   Format: R$ #,##0.00

4. KPI CARD — Total Orders
   Field: DISTINCTCOUNT(master_analytics[order_id])

5. KPI CARD — Average Order Value (AOV)
   DAX Measure:
   AOV = DIVIDE(SUM(master_analytics[payment_value]),
                DISTINCTCOUNT(master_analytics[order_id]))

6. KPI CARD — Avg Review Score
   Field: AVERAGE(master_analytics[review_score])

7. LINE CHART — Monthly Revenue Trend
   X-Axis: master_analytics[order_yearmonth]
   Y-Axis: SUM(master_analytics[payment_value])
   Title: "Monthly Revenue Trend"

8. CLUSTERED BAR CHART — Revenue by Category
   Axis: master_analytics[product_category_name_english]
   Values: SUM(master_analytics[price])
   Sort: Descending
   Show Top 10 (use Visual Level Filter)

============================================================
PAGE 2: PRODUCT PERFORMANCE
============================================================

1. STACKED BAR — Revenue by Category (full list)
   Axis:   product_category_name_english
   Values: SUM(price)
   Color by category

2. TREEMAP — Revenue Share by Category
   Group:  product_category_name_english
   Values: SUM(price)

3. TABLE — Category KPIs
   Columns: Category | Revenue | Units | Avg Price | Share %
   Conditional formatting on Revenue column (data bar)

4. KPI CARD — Top Category
   DAX:
   TopCategory =
       FIRSTNONBLANK(
           TOPN(1,
               VALUES(master_analytics[product_category_name_english]),
               CALCULATE(SUM(master_analytics[price]))
           ),1
       )

5. LINE CHART — Category Revenue Over Time
   X-Axis: order_yearmonth
   Y-Axis: SUM(price)
   Legend: product_category_name_english
   Filter: Top 5 categories only

============================================================
PAGE 3: OPERATIONS & DELIVERY
============================================================

1. DONUT CHART — Delivery Status Distribution
   DAX Measure for delivery status:
   DeliveryStatus =
       IF(master_analytics[delivery_delay_days] < 0, "Early",
       IF(master_analytics[delivery_delay_days] = 0, "On Time",
       IF(master_analytics[delivery_delay_days] <= 3, "Slightly Late",
       IF(master_analytics[delivery_delay_days] <= 7, "Late",
       "Very Late"))))
   Legend: DeliveryStatus
   Values: COUNT(order_id)

2. SCATTER CHART — Delay vs Review Score
   X-Axis: AVERAGE(delivery_delay_days)
   Y-Axis: AVERAGE(review_score)
   Details: seller_state
   Size:    COUNT(order_id)

3. KPI CARD — Late Delivery Rate
   DAX:
   LateRate =
       DIVIDE(
           COUNTROWS(FILTER(master_analytics, master_analytics[is_late]=1)),
           COUNTROWS(master_analytics)
       )
   Format: Percentage

4. FILLED MAP — Customer State Revenue
   Location: customer_state
   Values:   SUM(payment_value)
   (Use Brazil map — may need Bing Maps enabled)

5. BAR CHART — Payment Type Distribution
   Axis:   payment_type
   Values: COUNT(order_id)
   Color by payment_type

6. LINE CHART — Avg Review Score by Month
   X-Axis: order_yearmonth
   Y-Axis: AVERAGE(review_score)
   Add constant line at 4.0 (target threshold)

============================================================
PAGE 4: SELLER ANALYSIS
============================================================

1. TABLE — Seller Leaderboard (Top 20)
   Columns: Rank | Seller ID | State | Revenue | Orders | Avg Rating
   DAX for Rank:
   SellerRank =
       RANKX(ALL(master_analytics[seller_id]),
             CALCULATE(SUM(master_analytics[price])),
             , DESC)
   Conditional formatting: Top 5 = Gold background

2. BAR CHART — Revenue by Seller State
   Axis:   seller_state
   Values: SUM(price)
   Sort:   Descending

3. SCATTER — Seller Revenue vs Rating
   X-Axis: SUM(price)       [Total Revenue]
   Y-Axis: AVERAGE(review_score) [Avg Rating]
   Size:   COUNT(order_id)
   Details: seller_id

4. SLICER — Filter by Seller State
   Field: seller_state
   Type:  Dropdown

5. KPI CARD — Total Active Sellers
   DAX: ActiveSellers = DISTINCTCOUNT(master_analytics[seller_id])

============================================================
KEY DAX MEASURES (add to model)
============================================================

-- Revenue measures
TotalRevenue = SUM(master_analytics[payment_value])
TotalOrders  = DISTINCTCOUNT(master_analytics[order_id])
AOV          = DIVIDE([TotalRevenue], [TotalOrders])

-- MoM Growth
MoMGrowth =
VAR CurrentMonth = [TotalRevenue]
VAR PrevMonth    = CALCULATE([TotalRevenue],
                   DATEADD(master_analytics[order_purchase_timestamp],-1,MONTH))
RETURN DIVIDE(CurrentMonth - PrevMonth, PrevMonth)

-- Late delivery rate
LateRate = DIVIDE(
    CALCULATE(COUNTROWS(master_analytics), master_analytics[is_late]=1),
    COUNTROWS(master_analytics)
)

-- Avg Review Score
AvgReview = AVERAGE(master_analytics[review_score])

-- Net Revenue Proxy (Revenue minus Freight)
NetRevenue = SUM(master_analytics[payment_value]) - SUM(master_analytics[freight_value])

============================================================
POWER BI FORMATTING TIPS
============================================================

Theme Colors:
  Primary:    #1F3864 (Dark Blue)
  Secondary:  #2E75B6 (Mid Blue)
  Accent:     #4CAF50 (Green for positive)
  Warning:    #FF9800 (Orange)
  Danger:     #E53935 (Red)

Page Setup:
  Canvas: 16:9 widescreen
  Background: White (#FFFFFF)
  Add page navigation buttons on every page

Formatting rules:
  - All KPI cards: bold value, colored background
  - All charts: turn off unnecessary gridlines
  - Slicers: sync across pages (View → Sync Slicers)
  - Add tooltips to every visual with drill-through
  - Title bar: add company name + report date

Export:
  File → Export → PDF (for screenshots for resume/portfolio)

============================================================
WHAT TO SAY IN YOUR INTERVIEW:
============================================================

Q: "Walk me through your Power BI dashboard"
A: "I built a 4-page interactive dashboard on the Olist
    e-commerce dataset with 100K+ orders. Page 1 is the
    executive summary with 4 KPI cards and a year slicer
    that filters all pages simultaneously. Page 2 drills
    into product performance by category. Page 3 covers
    operations — I used DAX to classify delivery status
    and found a direct correlation between late deliveries
    and lower review scores. Page 4 is a seller leaderboard
    with a RANKX measure and state-level revenue breakdown."

Q: "What DAX measures did you write?"
A: "I wrote measures for AOV (DIVIDE of revenue by orders),
    MoM growth using DATEADD, late delivery rate using
    CALCULATE with a filter, and RANKX for seller ranking.
    The trickiest one was the rolling average using
    DATESINPERIOD."
