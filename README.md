# 📦 Customer Delivery Excellence — Operational Performance Dashboard

**Author:** Khyathi Lakshmi Sri Ghantasala  
**Tools:** Python · SQL · Pandas · Matplotlib · Seaborn  
**Dataset:** 8,000 delivery orders | Jan 2023 – Dec 2024 | Simulated Amazon-style logistics data

---

## 🎯 Project Overview

This project replicates the core analytical work of an **Amazon Business Analyst on the Customer Delivery Excellence team** — analyzing operational delivery data across carriers, regions, product categories, and time periods to surface performance trends, identify root causes of delivery failures, and generate data-backed recommendations for improving on-time delivery rates and customer satisfaction.

The project covers the full analytics workflow:
- **Data generation & pipeline** — realistic logistics dataset with seasonal effects, carrier performance profiles, and regional variance
- **SQL analysis** — 12 production-quality queries using CTEs, window functions, aggregations, and CASE logic
- **Dashboard development** — two multi-panel dashboards replicating executive BI reporting
- **Business recommendations** — data-driven findings tied to operational improvement opportunities

---

## 📊 Dashboards

### Dashboard 1: Executive Overview
![Executive Overview](dashboard_executive_overview.png)

**KPI Cards tracked:**
- Total Orders | On-Time Rate | Avg CSAT | Return Rate
- Avg Delay Days | Total Revenue | Late Rate | Damage/Loss Rate

**Visualizations:**
- Monthly on-time rate trend vs. 80% target benchmark
- Monthly order volume (holiday surge clearly visible)
- Carrier performance — on-time rate comparison
- Region × Carrier heatmap (on-time rate matrix)
- Delivery status distribution (pie)
- On-time rate by product category

---

### Dashboard 2: Deep Dive Analysis
![Deep Dive Analysis](dashboard_deep_dive.png)

**Visualizations:**
- Late delivery delay distribution (mean/median markers)
- Shipping type on-time performance
- Holiday vs. regular season on-time rate comparison
- CSAT vs. delay days scatter (500-order sample)
- Revenue by product category
- Return rate by carrier
- Order volume & on-time rate by day of week

---

## 🗄️ Dataset

**File:** `delivery_operations_dataset.csv`  
**Rows:** 8,000 orders  
**Columns:** 22 fields

| Column | Description |
|--------|-------------|
| `order_id` | Unique order identifier |
| `order_date` | Date order was placed |
| `promised_delivery_date` | Committed delivery date |
| `actual_delivery_date` | Actual delivery date |
| `carrier` | Shipping carrier (FedEx, UPS, USPS, OnTrac, Amazon Logistics) |
| `region` | Delivery region (Northeast, Southeast, Midwest, Southwest, West) |
| `product_category` | Product category |
| `shipping_type` | Standard / Express / Same-Day / Overnight |
| `promised_days` | Days promised at order |
| `actual_days` | Actual days to deliver |
| `delay_days` | Delay vs. promise (negative = early) |
| `delivery_status` | Delivered On-Time / Late / Damaged / Lost |
| `order_value_usd` | Order value in USD |
| `shipping_cost_usd` | Shipping cost |
| `customer_satisfaction` | CSAT score (1.0–5.0) |
| `return_flag` | 1 = returned, 0 = kept |
| `year` / `month` / `quarter` | Time dimensions |
| `month_name` / `day_of_week` | Label fields |
| `is_holiday_season` | 1 = Nov–Dec, 0 = other |

---

## 🔍 SQL Analysis

**File:** `analysis_queries.sql`  
**12 production-quality queries covering:**

| # | Query | Technique |
|---|-------|-----------|
| 1 | Overall KPI Summary | Aggregation, CASE |
| 2 | Monthly On-Time Trend with MoM Change | CTE, Window Function (LAG) |
| 3 | Carrier Performance Scorecard | Multi-metric aggregation |
| 4 | Regional Performance Analysis | GROUP BY |
| 5 | Carrier × Region Performance Matrix | Multi-dimensional analysis |
| 6 | Holiday Season Impact | CASE segmentation |
| 7 | Shipping Type Comparison | GROUP BY |
| 8 | Product Category Performance | Revenue + ops metrics |
| 9 | Delay Distribution Buckets | CASE bucketing |
| 10 | CSAT Impact by Status | Statistical summary |
| 11 | Cumulative On-Time Rate | Window Function (SUM OVER) |
| 12 | Worst Carrier-Region Combinations | HAVING filter, ranked output |

---

## 📈 Key Findings

| Finding | Insight |
|---------|---------|
| **Overall On-Time Rate: 46.1%** | Significantly below 80% target — primary improvement opportunity |
| **Holiday Season Gap: 36.1 pp** | On-time rate drops from 60% → 24% in Nov–Dec; requires surge capacity planning |
| **Best Carrier: Amazon Logistics (57.8%)** | Outperforms third-party carriers; case for increasing share |
| **Worst Carrier: USPS (26.9%)** | Highest loss rate; recommend contract review |
| **Southwest Region (38.6%)** | Worst performing region; carrier-region matrix shows USPS+Southwest as critical failure point |
| **Same-Day delivery underperforms** | Highest customer expectation gap; review capacity vs. SLA commitments |
| **Return rate 11.7%** | Damaged + Lost orders drive majority of returns; address carrier accountability |

---

## 🏗️ Project Structure

```
delivery-excellence-dashboard/
│
├── README.md
├── delivery_operations_dataset.csv     ← Full dataset (8,000 rows)
├── generate_dataset.py                 ← Dataset generation script
├── build_dashboard.py                  ← Dashboard generation script
├── analysis_queries.sql                ← 12 SQL analysis queries
├── dashboard_executive_overview.png    ← Dashboard 1
└── dashboard_deep_dive.png             ← Dashboard 2
```

---

## 🛠️ How to Run

```bash
# Install dependencies
pip install pandas numpy matplotlib seaborn

# Generate dataset
python generate_dataset.py

# Build dashboards
python build_dashboard.py
```

---

## 💼 Business Context

This analysis directly supports the work of an Amazon **Customer Delivery Excellence Business Analyst**:

- **Dashboard maintenance** → refreshing KPI cards and trend charts as new data arrives
- **SQL investigation** → using CTEs and window functions to dig into anomalies flagged by leadership
- **Cross-functional reporting** → carrier scorecards shared with transportation partners
- **Executive presentations** → monthly business reviews with on-time trends and improvement recommendations
- **Operational improvement** → identifying the Southwest/USPS failure point for targeted remediation

---

*Built as a portfolio project demonstrating end-to-end analytical skills: data pipeline → SQL analysis → dashboard development → business recommendations.*
