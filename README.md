# Olist E-Commerce Sales & Business Performance Analytics

**Tech Stack:** Python | SQL | Power BI | Scikit-learn | Excel (openpyxl) | SQLite

---

## Project Overview

End-to-end data analytics project on the Olist Brazilian E-Commerce dataset.
Covers the full data analyst workflow: ETL → EDA → SQL analysis → predictive
modeling → MIS reporting → BI dashboard.

---

## Key Insights Found

- Top 3 product categories contribute **~17% of total GMV**
- **71.3% of orders** are delivered late — delivery SLA is the #1 ops issue
- Repeat buyers (46%) have **2.4× higher lifetime value** than one-time buyers
- Credit card dominates payments at **74%** of all transactions
- Late deliveries (7+ days) correlate with lower average review scores

---

## Project Structure

```
olist-sales-analytics/
├── data/
│   ├── raw/               # 9 original CSV datasets
│   └── processed/         # Cleaned master table + SQLite DB + charts
├── notebooks/
│   ├── 01_data_cleaning.py
│   ├── 02_eda.py
│   ├── 03_sql_analysis.py
│   ├── 04_feature_engineering.py
│   └── 05_predictive_model.py
├── sql/
│   ├── schema.sql
│   └── business_queries.sql
├── dashboard/
│   └── POWER_BI_GUIDE.md
├── reports/
│   ├── generate_mis_report.py
│   └── mis_report_template.xlsx
├── generate_data.py
├── requirements.txt
└── README.md
```

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate datasets
python3 generate_data.py

# 3. Run notebooks in order
python3 notebooks/01_data_cleaning.py
python3 notebooks/02_eda.py
python3 notebooks/03_sql_analysis.py
python3 notebooks/04_feature_engineering.py
python3 notebooks/05_predictive_model.py

# 4. Generate MIS report
python3 reports/generate_mis_report.py

# 5. Build Power BI dashboard
# See: dashboard/POWER_BI_GUIDE.md
```

---

## Dataset

Source: [Olist Brazilian E-Commerce — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

| Table | Rows | Description |
|---|---|---|
| orders | 10,000 | Order-level data with timestamps |
| order_items | 12,422 | Line items per order |
| products | 800 | Product catalog |
| customers | 8,000 | Customer profiles |
| payments | 10,000 | Payment method & value |
| reviews | 10,000 | Star ratings & comments |
| sellers | 300 | Seller location data |
| category | 20 | Category name translations |
| geolocation | 2,000 | Lat/lng by zip code |

---

## Outputs

| Output | Description |
|---|---|
| `master_analytics.csv` | 11,368 rows × 43 columns merged table |
| `olist.db` | SQLite with 9 queryable tables |
| `charts/*.png` | 11 EDA + model evaluation charts |
| `sql_results/*.csv` | 8 SQL query outputs |
| `ml_ready.csv` | 23 engineered features for modeling |
| `mis_report_template.xlsx` | 4-sheet formatted MIS report |

---

## Author

**Nayan Jikar** — B.Tech AI & ML, DMIHER (2026)
[LinkedIn](https://linkedin.com/in/nayan-jikar-59a01021a/) | [GitHub](https://github.com/nayanjikar09)
