"""
NOTEBOOK 01 — DATA CLEANING
Run: python3 notebooks/01_data_cleaning.py
"""

import pandas as pd
import numpy as np
import sqlite3
import os
import warnings
warnings.filterwarnings("ignore")

print("=" * 60)
print("  STEP 1: DATA CLEANING & DATABASE SETUP")
print("=" * 60)

RAW       = "data/raw"
PROCESSED = "data/processed"
os.makedirs(PROCESSED, exist_ok=True)

# ── LOAD ALL 9 TABLES ────────────────────────────────────────────────────────
print("\n📂 Loading raw datasets...")
orders      = pd.read_csv(f"{RAW}/olist_orders_dataset.csv")
order_items = pd.read_csv(f"{RAW}/olist_order_items_dataset.csv")
products    = pd.read_csv(f"{RAW}/olist_products_dataset.csv")
customers   = pd.read_csv(f"{RAW}/olist_customers_dataset.csv")
payments    = pd.read_csv(f"{RAW}/olist_order_payments_dataset.csv")
reviews     = pd.read_csv(f"{RAW}/olist_order_reviews_dataset.csv")
sellers     = pd.read_csv(f"{RAW}/olist_sellers_dataset.csv")
category    = pd.read_csv(f"{RAW}/product_category_name_translation.csv")
geo         = pd.read_csv(f"{RAW}/olist_geolocation_dataset.csv")

print(f"  orders:      {orders.shape}")
print(f"  order_items: {order_items.shape}")
print(f"  products:    {products.shape}")
print(f"  customers:   {customers.shape}")
print(f"  payments:    {payments.shape}")
print(f"  reviews:     {reviews.shape}")
print(f"  sellers:     {sellers.shape}")
print(f"  category:    {category.shape}")

# ── STEP 1: PARSE DATES ──────────────────────────────────────────────────────
print("\n📅 Parsing date columns...")
date_cols = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]
for col in date_cols:
    orders[col] = pd.to_datetime(orders[col], errors="coerce")

print(f"  Null purchase timestamps:  {orders['order_purchase_timestamp'].isna().sum()}")
print(f"  Null delivered dates:      {orders['order_delivered_customer_date'].isna().sum()}")

# ── STEP 2: HANDLE NULLS ─────────────────────────────────────────────────────
print("\n🔧 Handling null values...")

# Fill missing delivery date with estimated
before = orders["order_delivered_customer_date"].isna().sum()
orders["order_delivered_customer_date"].fillna(
    orders["order_estimated_delivery_date"], inplace=True
)
after = orders["order_delivered_customer_date"].isna().sum()
print(f"  Filled delivery dates: {before - after} rows")

# Fill missing product category names
products["product_category_name"].fillna("unknown", inplace=True)
print(f"  Product category nulls fixed: {products['product_category_name'].isna().sum()}")

# Fill missing product dimensions with median
for col in ["product_weight_g","product_length_cm","product_height_cm","product_width_cm"]:
    med = products[col].median()
    products[col].fillna(med, inplace=True)

# ── STEP 3: FILTER DELIVERED ORDERS ONLY ────────────────────────────────────
print("\n🔍 Filtering orders by status...")
status_counts = orders["order_status"].value_counts()
print(f"  Order status distribution:\n{status_counts.to_string()}")

orders_clean = orders[orders["order_status"] == "delivered"].copy()
print(f"\n  Total orders:     {len(orders)}")
print(f"  Delivered orders: {len(orders_clean)} ({len(orders_clean)/len(orders)*100:.1f}%)")

# ── STEP 4: FEATURE ENGINEERING ─────────────────────────────────────────────
print("\n⚙️  Engineering new features...")

# Delivery delay (negative = early delivery)
orders_clean["delivery_delay_days"] = (
    orders_clean["order_delivered_customer_date"] -
    orders_clean["order_estimated_delivery_date"]
).dt.days

# Time features
orders_clean["order_year"]       = orders_clean["order_purchase_timestamp"].dt.year
orders_clean["order_month"]      = orders_clean["order_purchase_timestamp"].dt.month
orders_clean["order_quarter"]    = orders_clean["order_purchase_timestamp"].dt.quarter
orders_clean["order_dayofweek"]  = orders_clean["order_purchase_timestamp"].dt.dayofweek
orders_clean["order_month_name"] = orders_clean["order_purchase_timestamp"].dt.strftime("%b")
orders_clean["order_yearmonth"]  = orders_clean["order_purchase_timestamp"].dt.to_period("M").astype(str)

# Is late?
orders_clean["is_late"] = (orders_clean["delivery_delay_days"] > 0).astype(int)

print(f"  Late deliveries: {orders_clean['is_late'].sum()} ({orders_clean['is_late'].mean()*100:.1f}%)")
print(f"  Avg delay days:  {orders_clean['delivery_delay_days'].mean():.2f}")

# ── STEP 5: BUILD MASTER TABLE ───────────────────────────────────────────────
print("\n🔗 Building master analytics table...")

# Aggregate payments per order
pay_agg = payments.groupby("order_id").agg(
    payment_value=("payment_value", "sum"),
    payment_installments=("payment_installments", "max"),
    payment_type=("payment_type", "first")
).reset_index()

# Aggregate reviews per order (keep latest)
rev_agg = reviews.groupby("order_id").agg(
    review_score=("review_score", "mean")
).reset_index()

# Merge all tables
master = (
    orders_clean
    .merge(order_items,  on="order_id",   how="left")
    .merge(products,     on="product_id", how="left")
    .merge(category,     on="product_category_name", how="left")
    .merge(customers,    on="customer_id", how="left")
    .merge(pay_agg,      on="order_id",   how="left")
    .merge(sellers,      on="seller_id",  how="left")
    .merge(rev_agg,      on="order_id",   how="left")
)

# Fill missing category translation
master["product_category_name_english"].fillna("other", inplace=True)
master["review_score"].fillna(master["review_score"].median(), inplace=True)

print(f"  Master table shape: {master.shape}")
print(f"  Columns: {list(master.columns)}")

# ── STEP 6: SAVE PROCESSED DATA ──────────────────────────────────────────────
print("\n💾 Saving processed data...")
master.to_csv(f"{PROCESSED}/master_analytics.csv", index=False)
orders_clean.to_csv(f"{PROCESSED}/orders_clean.csv", index=False)
print(f"  master_analytics.csv — {len(master)} rows")
print(f"  orders_clean.csv     — {len(orders_clean)} rows")

# ── STEP 7: LOAD INTO SQLITE ─────────────────────────────────────────────────
print("\n🗄️  Loading into SQLite database...")
conn = sqlite3.connect(f"{PROCESSED}/olist.db")

tables = {
    "orders":      orders_clean,
    "order_items": order_items,
    "products":    products,
    "customers":   customers,
    "payments":    pay_agg,
    "reviews":     rev_agg,
    "sellers":     sellers,
    "category":    category,
    "master":      master
}
for name, df in tables.items():
    df.to_sql(name, conn, if_exists="replace", index=False)
    print(f"  ✅ Table '{name}' loaded — {len(df)} rows")

conn.close()

# ── SUMMARY ──────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  ✅ STEP 1 COMPLETE")
print("=" * 60)
print(f"""
  Output files:
  → data/processed/master_analytics.csv  ({len(master)} rows, {master.shape[1]} cols)
  → data/processed/orders_clean.csv      ({len(orders_clean)} rows)
  → data/processed/olist.db              (SQLite with 9 tables)

  Key stats:
  → Total delivered orders : {len(orders_clean):,}
  → Total order line items : {len(order_items):,}
  → Unique products        : {master['product_id'].nunique():,}
  → Unique customers       : {master['customer_id'].nunique():,}
  → Unique sellers         : {master['seller_id'].nunique():,}
  → Late delivery rate     : {orders_clean['is_late'].mean()*100:.1f}%
  → Avg review score       : {master['review_score'].mean():.2f}
""")
