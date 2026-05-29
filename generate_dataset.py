import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)

# ── CONFIG ────────────────────────────────────────────────────────────────────
N = 8000
START = datetime(2023, 1, 1)
END   = datetime(2024, 12, 31)

CARRIERS    = ['FedEx', 'UPS', 'USPS', 'OnTrac', 'Amazon Logistics']
REGIONS     = ['Northeast', 'Southeast', 'Midwest', 'Southwest', 'West']
CATEGORIES  = ['Electronics', 'Apparel', 'Grocery', 'Home & Garden', 'Books', 'Toys', 'Sports']
SHIP_TYPES  = ['Standard', 'Express', 'Same-Day', 'Overnight']
STATUSES    = ['Delivered On-Time', 'Delivered Late', 'Damaged', 'Lost']

# ── GENERATE DATES ────────────────────────────────────────────────────────────
date_range = pd.date_range(START, END, freq='D')
order_dates = np.random.choice(date_range, N)

# Seasonal effect: higher volume Nov-Dec (holiday), lower Jan-Feb
def seasonal_weight(d):
    m = d.month
    if m in [11, 12]: return 3.0
    if m in [10]:     return 1.5
    if m in [1, 2]:   return 0.6
    return 1.0

weights = np.array([seasonal_weight(d) for d in date_range])
weights = weights / weights.sum()
order_dates = np.random.choice(date_range, N, p=weights)
order_dates = sorted([pd.Timestamp(d) for d in order_dates])

# ── CARRIER / REGION LOGIC ────────────────────────────────────────────────────
carrier_weights = [0.28, 0.25, 0.22, 0.10, 0.15]
carriers = np.random.choice(CARRIERS, N, p=carrier_weights)

region_weights = [0.22, 0.18, 0.25, 0.15, 0.20]
regions = np.random.choice(REGIONS, N, p=region_weights)

categories = np.random.choice(CATEGORIES, N,
    p=[0.18, 0.20, 0.15, 0.14, 0.10, 0.12, 0.11])

ship_type_weights = [0.50, 0.25, 0.10, 0.15]
ship_types = np.random.choice(SHIP_TYPES, N, p=ship_type_weights)

# ── PROMISED DELIVERY DAYS ────────────────────────────────────────────────────
promised_days_map = {'Standard': 5, 'Express': 2, 'Same-Day': 1, 'Overnight': 1}
promised_days = np.array([promised_days_map[s] for s in ship_types])

# ── ACTUAL DELIVERY DAYS (with carrier/region/season variance) ────────────────
def actual_days(promised, carrier, region, order_date):
    base = promised
    # Carrier performance profiles
    carrier_bias = {
        'FedEx': -0.1, 'UPS': 0.0, 'USPS': 0.5,
        'OnTrac': 0.3, 'Amazon Logistics': -0.2
    }
    # Region delays
    region_bias = {
        'Northeast': 0.2, 'Southeast': 0.3, 'Midwest': 0.1,
        'Southwest': 0.4, 'West': 0.0
    }
    # Holiday surge adds delay
    holiday_bias = 0.8 if order_date.month in [11, 12] else 0.0
    noise = np.random.normal(0, 0.8)
    actual = base + carrier_bias[carrier] + region_bias[region] + holiday_bias + noise
    return max(1, round(actual))

actual_days_arr = np.array([
    actual_days(p, c, r, d)
    for p, c, r, d in zip(promised_days, carriers, regions, order_dates)
])

# ── DELIVERY STATUS ────────────────────────────────────────────────────────────
def get_status(actual, promised, carrier):
    diff = actual - promised
    if carrier == 'USPS' and np.random.rand() < 0.03:
        return 'Lost'
    if np.random.rand() < 0.012:
        return 'Damaged'
    if diff <= 0:
        return 'Delivered On-Time'
    return 'Delivered Late'

statuses = np.array([
    get_status(a, p, c)
    for a, p, c in zip(actual_days_arr, promised_days, carriers)
])

# ── ORDER VALUE ────────────────────────────────────────────────────────────────
category_value = {
    'Electronics': (150, 80), 'Apparel': (55, 30), 'Grocery': (35, 15),
    'Home & Garden': (80, 40), 'Books': (20, 10), 'Toys': (45, 25), 'Sports': (70, 35)
}
order_values = np.array([
    max(5, np.random.normal(category_value[c][0], category_value[c][1]))
    for c in categories
])

# ── SHIPPING COST ──────────────────────────────────────────────────────────────
ship_cost_map = {'Standard': 5.99, 'Express': 12.99, 'Same-Day': 24.99, 'Overnight': 19.99}
ship_costs = np.array([
    ship_cost_map[s] * np.random.uniform(0.9, 1.1) for s in ship_types
])

# ── CUSTOMER SATISFACTION (1-5) ───────────────────────────────────────────────
def satisfaction(status, actual, promised):
    base = {'Delivered On-Time': 4.5, 'Delivered Late': 2.8,
            'Damaged': 1.5, 'Lost': 1.2}[status]
    delay_penalty = max(0, (actual - promised) * 0.2)
    score = base - delay_penalty + np.random.normal(0, 0.3)
    return round(min(5.0, max(1.0, score)), 1)

satisfaction_scores = np.array([
    satisfaction(s, a, p)
    for s, a, p in zip(statuses, actual_days_arr, promised_days)
])

# ── RETURN FLAG ───────────────────────────────────────────────────────────────
return_prob = {
    'Delivered On-Time': 0.05, 'Delivered Late': 0.15,
    'Damaged': 0.70, 'Lost': 0.90
}
returns = np.array([
    1 if np.random.rand() < return_prob[s] else 0
    for s in statuses
])

# ── ORDER IDs ─────────────────────────────────────────────────────────────────
order_ids = [f"ORD-{str(i+10000)}" for i in range(N)]

# ── PROMISED / ACTUAL DELIVERY DATES ─────────────────────────────────────────
promised_delivery = [d + timedelta(days=int(p)) for d, p in zip(order_dates, promised_days)]
actual_delivery   = [d + timedelta(days=int(a)) for d, a in zip(order_dates, actual_days_arr)]
delay_days        = actual_days_arr - promised_days

# ── ASSEMBLE DATAFRAME ────────────────────────────────────────────────────────
df = pd.DataFrame({
    'order_id':               order_ids,
    'order_date':             order_dates,
    'promised_delivery_date': promised_delivery,
    'actual_delivery_date':   actual_delivery,
    'carrier':                carriers,
    'region':                 regions,
    'product_category':       categories,
    'shipping_type':          ship_types,
    'promised_days':          promised_days,
    'actual_days':            actual_days_arr,
    'delay_days':             delay_days,
    'delivery_status':        statuses,
    'order_value_usd':        order_values.round(2),
    'shipping_cost_usd':      ship_costs.round(2),
    'customer_satisfaction':  satisfaction_scores,
    'return_flag':            returns,
    'year':                   [d.year for d in order_dates],
    'month':                  [d.month for d in order_dates],
    'quarter':                [f"Q{(d.month-1)//3+1}" for d in order_dates],
    'month_name':             [d.strftime('%b') for d in order_dates],
    'day_of_week':            [d.strftime('%A') for d in order_dates],
    'is_holiday_season':      [1 if d.month in [11,12] else 0 for d in order_dates],
})

# Save dataset
df.to_csv('/home/claude/delivery_operations_dataset.csv', index=False)
print(f"Dataset saved: {len(df)} rows, {len(df.columns)} columns")
print(f"On-time rate: {(df['delivery_status']=='Delivered On-Time').mean():.1%}")
print(f"Date range: {df['order_date'].min().date()} to {df['order_date'].max().date()}")
print(df['delivery_status'].value_counts())
