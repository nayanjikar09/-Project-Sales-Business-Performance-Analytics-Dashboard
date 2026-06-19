"""
NOTEBOOK 02 — EXPLORATORY DATA ANALYSIS (EDA)
Run: python3 notebooks/02_eda.py
All charts saved to data/processed/charts/
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

print("=" * 60)
print("  STEP 2: EXPLORATORY DATA ANALYSIS")
print("=" * 60)

# ── Load data ─────────────────────────────────────────────────────────────────
master = pd.read_csv("data/processed/master_analytics.csv", parse_dates=["order_purchase_timestamp"])

CHARTS = "data/processed/charts"
os.makedirs(CHARTS, exist_ok=True)

# Style
sns.set_theme(style="whitegrid", palette="muted")
COLORS = ["#2196F3","#4CAF50","#FF9800","#E91E63","#9C27B0","#00BCD4","#FF5722","#607D8B"]

print(f"\n📊 Dataset: {master.shape[0]:,} rows × {master.shape[1]} columns")

# ── 1. MONTHLY REVENUE TREND ──────────────────────────────────────────────────
print("\n📈 Chart 1: Monthly Revenue Trend...")
monthly = (master.groupby("order_yearmonth")
           .agg(revenue=("payment_value","sum"),
                orders=("order_id","nunique"))
           .reset_index()
           .sort_values("order_yearmonth"))

fig, ax1 = plt.subplots(figsize=(14, 5))
ax2 = ax1.twinx()
ax1.fill_between(range(len(monthly)), monthly["revenue"], alpha=0.3, color=COLORS[0])
ax1.plot(range(len(monthly)), monthly["revenue"], color=COLORS[0], linewidth=2.5, marker="o", markersize=4, label="Revenue")
ax2.bar(range(len(monthly)), monthly["orders"], alpha=0.4, color=COLORS[2], label="Orders")
ax1.set_xticks(range(len(monthly)))
ax1.set_xticklabels(monthly["order_yearmonth"], rotation=45, ha="right", fontsize=8)
ax1.set_ylabel("Revenue (R$)", color=COLORS[0], fontsize=11)
ax2.set_ylabel("Order Count", color=COLORS[2], fontsize=11)
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"R${x:,.0f}"))
plt.title("Monthly Revenue & Order Volume Trend", fontsize=14, fontweight="bold", pad=15)
fig.tight_layout()
plt.savefig(f"{CHARTS}/01_monthly_revenue_trend.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 2. TOP CATEGORIES BY REVENUE ──────────────────────────────────────────────
print("📈 Chart 2: Top Categories by Revenue...")
cat_rev = (master.groupby("product_category_name_english")
           .agg(revenue=("price","sum"), orders=("order_id","nunique"))
           .reset_index()
           .sort_values("revenue", ascending=False)
           .head(12))

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(cat_rev["product_category_name_english"][::-1],
               cat_rev["revenue"][::-1], color=COLORS[0], edgecolor="white", linewidth=0.5)
for bar, val in zip(bars, cat_rev["revenue"][::-1]):
    ax.text(bar.get_width() + 500, bar.get_y() + bar.get_height()/2,
            f"R${val:,.0f}", va="center", fontsize=9)
ax.set_xlabel("Total Revenue (R$)", fontsize=11)
ax.set_title("Top 12 Product Categories by Revenue", fontsize=14, fontweight="bold", pad=15)
ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"R${x:,.0f}"))
plt.tight_layout()
plt.savefig(f"{CHARTS}/02_top_categories_revenue.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 3. DELIVERY DELAY DISTRIBUTION ───────────────────────────────────────────
print("📈 Chart 3: Delivery Delay Distribution...")
delay_data = master["delivery_delay_days"].clip(-10, 20).dropna()
fig, ax = plt.subplots(figsize=(11, 5))
ax.hist(delay_data, bins=40, color=COLORS[0], edgecolor="white", alpha=0.8)
ax.axvline(0, color=COLORS[3], linewidth=2, linestyle="--", label="On-time deadline")
ax.axvline(delay_data.mean(), color=COLORS[2], linewidth=2, linestyle="-.", label=f"Mean ({delay_data.mean():.1f} days)")
ax.set_xlabel("Delivery Delay (days) — Negative = Early", fontsize=11)
ax.set_ylabel("Number of Orders", fontsize=11)
ax.set_title("Distribution of Delivery Delays", fontsize=14, fontweight="bold", pad=15)
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig(f"{CHARTS}/03_delivery_delay_dist.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 4. REVIEW SCORE vs DELIVERY DELAY ────────────────────────────────────────
print("📈 Chart 4: Review Score vs Delivery Delay...")
delay_review = (master.groupby("delivery_delay_days")
                .agg(avg_score=("review_score","mean"),
                     count=("order_id","nunique"))
                .reset_index()
                .query("-10 <= delivery_delay_days <= 15"))

fig, ax = plt.subplots(figsize=(11, 5))
scatter = ax.scatter(delay_review["delivery_delay_days"],
                     delay_review["avg_score"],
                     s=delay_review["count"]*3,
                     c=delay_review["avg_score"], cmap="RdYlGn",
                     alpha=0.7, edgecolors="white", linewidth=0.5)
ax.axvline(0, color="gray", linestyle="--", alpha=0.5, label="On-time deadline")
plt.colorbar(scatter, ax=ax, label="Avg Review Score")
ax.set_xlabel("Delivery Delay (days)", fontsize=11)
ax.set_ylabel("Average Review Score", fontsize=11)
ax.set_title("Delivery Delay vs Customer Review Score\n(bubble size = order count)", fontsize=13, fontweight="bold")
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig(f"{CHARTS}/04_delay_vs_review.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 5. PAYMENT TYPE DISTRIBUTION ──────────────────────────────────────────────
print("📈 Chart 5: Payment Type Distribution...")
pay_dist = master["payment_type"].value_counts()
fig, ax = plt.subplots(figsize=(7, 7))
wedges, texts, autotexts = ax.pie(
    pay_dist.values, labels=pay_dist.index,
    autopct="%1.1f%%", colors=COLORS[:len(pay_dist)],
    startangle=140, pctdistance=0.82,
    wedgeprops={"edgecolor":"white","linewidth":2})
for t in autotexts: t.set_fontsize(11); t.set_fontweight("bold")
ax.set_title("Payment Type Distribution", fontsize=14, fontweight="bold", pad=20)
plt.tight_layout()
plt.savefig(f"{CHARTS}/05_payment_types.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 6. SELLER STATE REVENUE MAP ───────────────────────────────────────────────
print("📈 Chart 6: Revenue by Seller State...")
state_rev = (master.groupby("seller_state")["payment_value"]
             .sum().sort_values(ascending=False).head(10).reset_index())

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(state_rev["seller_state"], state_rev["payment_value"],
              color=COLORS[:10], edgecolor="white", linewidth=0.5)
for bar, val in zip(bars, state_rev["payment_value"]):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+200,
            f"R${val:,.0f}", ha="center", va="bottom", fontsize=8, rotation=30)
ax.set_xlabel("Seller State", fontsize=11)
ax.set_ylabel("Total Revenue (R$)", fontsize=11)
ax.set_title("Top 10 States by Seller Revenue", fontsize=14, fontweight="bold", pad=15)
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f"R${x:,.0f}"))
plt.tight_layout()
plt.savefig(f"{CHARTS}/06_revenue_by_state.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 7. ORDER VOLUME BY WEEKDAY ────────────────────────────────────────────────
print("📈 Chart 7: Orders by Day of Week...")
dow = master.groupby("order_dayofweek")["order_id"].nunique().reset_index()
dow["day"] = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(dow["day"], dow["order_id"], color=COLORS[1], edgecolor="white")
ax.set_xlabel("Day of Week", fontsize=11)
ax.set_ylabel("Number of Orders", fontsize=11)
ax.set_title("Order Volume by Day of Week", fontsize=14, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig(f"{CHARTS}/07_orders_by_weekday.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 8. CUSTOMER REVIEW SCORE DISTRIBUTION ────────────────────────────────────
print("📈 Chart 8: Review Score Distribution...")
rev_dist = master.groupby("review_score")["order_id"].nunique().reset_index()
colors_rev = ["#E53935","#FB8C00","#FDD835","#43A047","#1E88E5"]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(rev_dist["review_score"].astype(str), rev_dist["order_id"],
              color=colors_rev, edgecolor="white", linewidth=0.5)
for bar, val in zip(bars, rev_dist["order_id"]):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+20,
            f"{val:,}", ha="center", va="bottom", fontsize=10, fontweight="bold")
ax.set_xlabel("Review Score (1–5 stars)", fontsize=11)
ax.set_ylabel("Number of Orders", fontsize=11)
ax.set_title("Customer Review Score Distribution", fontsize=14, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig(f"{CHARTS}/08_review_distribution.png", dpi=150, bbox_inches="tight")
plt.close()

# ── PRINT KEY INSIGHTS ────────────────────────────────────────────────────────
total_revenue  = master["payment_value"].sum()
avg_order_val  = master.groupby("order_id")["payment_value"].first().mean()
top_cat        = cat_rev.iloc[0]["product_category_name_english"]
top_cat_pct    = cat_rev.iloc[0]["revenue"] / master["price"].sum() * 100
late_pct       = master["is_late"].mean() * 100
avg_score      = master["review_score"].mean()

print(f"""
{'=' * 60}
  ✅ STEP 2 COMPLETE — 8 Charts Saved
{'=' * 60}

  KEY BUSINESS INSIGHTS:
  ─────────────────────────────────────────────────────────
  💰 Total Revenue          : R${total_revenue:,.2f}
  🛒 Avg Order Value (AOV)  : R${avg_order_val:,.2f}
  🏆 Top Category           : {top_cat} ({top_cat_pct:.1f}% of revenue)
  ⏰ Late Delivery Rate     : {late_pct:.1f}%
  ⭐ Avg Review Score       : {avg_score:.2f} / 5.0
  📦 Total Line Items       : {len(master):,}

  Charts saved to: data/processed/charts/
  01_monthly_revenue_trend.png
  02_top_categories_revenue.png
  03_delivery_delay_dist.png
  04_delay_vs_review.png
  05_payment_types.png
  06_revenue_by_state.png
  07_orders_by_weekday.png
  08_review_distribution.png
""")
