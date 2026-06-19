"""
NOTEBOOK 04 — FEATURE ENGINEERING
Run: python3 notebooks/04_feature_engineering.py
Prepares ML-ready dataset for predictive modeling.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings("ignore")

print("=" * 60)
print("  STEP 4: FEATURE ENGINEERING")
print("=" * 60)

master = pd.read_csv("data/processed/master_analytics.csv",
                     parse_dates=["order_purchase_timestamp"])

print(f"\n📂 Loaded master table: {master.shape}")

# ── 1. SELECT RELEVANT COLUMNS ────────────────────────────────────────────────
print("\n⚙️  Selecting and building ML features...")

ml_cols = [
    # Target
    "is_late",
    # Numerical
    "price", "freight_value", "product_weight_g",
    "product_volume_cm3", "product_photos_qty",
    "payment_value", "payment_installments",
    "product_name_lenght", "product_description_lenght",
    # Time features
    "order_month", "order_quarter", "order_dayofweek", "order_year",
    # Categorical
    "payment_type", "seller_state", "customer_state",
    "product_category_name_english"
]

df = master[ml_cols].copy()
print(f"  Selected {len(ml_cols)} features")

# ── 2. HANDLE NULLS ───────────────────────────────────────────────────────────
print(f"\n  Missing values before:")
print(df.isnull().sum()[df.isnull().sum() > 0].to_string())

for col in df.select_dtypes(include="number").columns:
    df[col].fillna(df[col].median(), inplace=True)
for col in df.select_dtypes(include="object").columns:
    df[col].fillna("unknown", inplace=True)

print(f"  Missing values after: {df.isnull().sum().sum()}")

# ── 3. ENCODE CATEGORICALS ────────────────────────────────────────────────────
print("\n🔢 Encoding categorical variables...")
le = LabelEncoder()
cat_cols = ["payment_type","seller_state","customer_state","product_category_name_english"]
for col in cat_cols:
    df[col + "_enc"] = le.fit_transform(df[col].astype(str))
    print(f"  {col}: {df[col].nunique()} unique values → encoded")

# ── 4. DERIVED FEATURES ───────────────────────────────────────────────────────
print("\n🔧 Creating derived features...")

# Price-to-freight ratio
df["price_freight_ratio"] = df["price"] / (df["freight_value"] + 1)

# Weight-volume density
df["weight_density"] = df["product_weight_g"] / (df["product_volume_cm3"] + 1)

# Is weekend?
df["is_weekend"] = (df["order_dayofweek"] >= 5).astype(int)

# Is Q4 (holiday season)?
df["is_q4"] = (df["order_quarter"] == 4).astype(int)

# High value order?
df["is_high_value"] = (df["price"] > df["price"].quantile(0.75)).astype(int)

print(f"  Added: price_freight_ratio, weight_density, is_weekend, is_q4, is_high_value")

# ── 5. CORRELATION ANALYSIS ───────────────────────────────────────────────────
print("\n📊 Correlation analysis with target (is_late)...")
num_df = df.select_dtypes(include="number")
correlations = num_df.corr()["is_late"].sort_values(ascending=False)
print(correlations.to_string())

# Save correlation heatmap
fig, ax = plt.subplots(figsize=(12, 10))
top_features = correlations.index[:15].tolist()
corr_matrix = num_df[top_features].corr()
sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm",
            center=0, ax=ax, linewidths=0.5, annot_kws={"size":8})
ax.set_title("Feature Correlation Matrix (Top 15 Features)", fontsize=13, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig("data/processed/charts/09_correlation_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()

# ── 6. FINAL ML DATASET ───────────────────────────────────────────────────────
# Drop original categorical columns (keep encoded ones)
drop_cols = cat_cols
ml_ready = df.drop(columns=drop_cols)

print(f"\n💾 Saving ML-ready dataset...")
print(f"  Shape: {ml_ready.shape}")
print(f"  Target distribution:\n{ml_ready['is_late'].value_counts().to_string()}")
print(f"  Class balance: {ml_ready['is_late'].mean()*100:.1f}% late")

ml_ready.to_csv("data/processed/ml_ready.csv", index=False)

# ── FEATURE IMPORTANCE PREVIEW ────────────────────────────────────────────────
print(f"""
{'=' * 60}
  ✅ STEP 4 COMPLETE
{'=' * 60}

  ML-ready dataset: data/processed/ml_ready.csv
  Shape: {ml_ready.shape[0]:,} rows × {ml_ready.shape[1]} features

  Features created:
  ✅ Numerical: price, freight, weight, volume, payment value
  ✅ Time:      month, quarter, day of week, year
  ✅ Encoded:   payment_type, seller_state, customer_state, category
  ✅ Derived:   price_freight_ratio, weight_density, is_weekend, is_q4

  Target: is_late (1 = delivered late, 0 = on time / early)
  Class: {ml_ready['is_late'].value_counts().to_dict()}
""")
