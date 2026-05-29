import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# ── LOAD ──────────────────────────────────────────────────────────────────────
df = pd.read_csv('/home/claude/delivery_operations_dataset.csv', parse_dates=[
    'order_date','promised_delivery_date','actual_delivery_date'])

# ── STYLE ─────────────────────────────────────────────────────────────────────
NAVY    = '#0F2A4A'
ORANGE  = '#E47911'
GREEN   = '#2E7D32'
RED     = '#C62828'
BLUE    = '#1565C0'
LGRAY   = '#F5F7FA'
MGRAY   = '#E0E0E0'
DGRAY   = '#333333'
WHITE   = '#FFFFFF'

CARRIER_COLORS = {
    'FedEx': '#4D148C', 'UPS': '#FFB500', 'USPS': '#004B87',
    'OnTrac': '#E8452C', 'Amazon Logistics': '#FF9900'
}
STATUS_COLORS = {
    'Delivered On-Time': GREEN, 'Delivered Late': ORANGE,
    'Damaged': RED, 'Lost': '#6A1B9A'
}

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.facecolor': WHITE,
    'figure.facecolor': WHITE,
    'axes.grid': True,
    'grid.alpha': 0.25,
    'grid.color': MGRAY,
})

# ── COMPUTED METRICS ──────────────────────────────────────────────────────────
total_orders     = len(df)
on_time_rate     = (df['delivery_status'] == 'Delivered On-Time').mean()
late_rate        = (df['delivery_status'] == 'Delivered Late').mean()
damaged_rate     = (df['delivery_status'] == 'Damaged').mean()
avg_delay        = df[df['delay_days'] > 0]['delay_days'].mean()
avg_satisfaction = df['customer_satisfaction'].mean()
return_rate      = df['return_flag'].mean()
total_revenue    = df['order_value_usd'].sum()

monthly = df.groupby(['year','month','month_name']).agg(
    orders=('order_id','count'),
    on_time=('delivery_status', lambda x: (x=='Delivered On-Time').mean()),
    avg_delay=('delay_days','mean'),
    avg_sat=('customer_satisfaction','mean'),
    revenue=('order_value_usd','sum')
).reset_index().sort_values(['year','month'])

carrier_perf = df.groupby('carrier').agg(
    orders=('order_id','count'),
    on_time_rate=('delivery_status', lambda x: (x=='Delivered On-Time').mean()),
    avg_delay=('delay_days','mean'),
    avg_sat=('customer_satisfaction','mean'),
    return_rate=('return_flag','mean')
).reset_index().sort_values('on_time_rate', ascending=False)

region_perf = df.groupby('region').agg(
    orders=('order_id','count'),
    on_time_rate=('delivery_status', lambda x: (x=='Delivered On-Time').mean()),
    avg_delay=('delay_days','mean'),
    avg_sat=('customer_satisfaction','mean')
).reset_index().sort_values('on_time_rate', ascending=False)

category_perf = df.groupby('product_category').agg(
    orders=('order_id','count'),
    on_time_rate=('delivery_status', lambda x: (x=='Delivered On-Time').mean()),
    revenue=('order_value_usd','sum'),
    return_rate=('return_flag','mean')
).reset_index().sort_values('revenue', ascending=False)

# Holiday vs non-holiday
holiday     = df[df['is_holiday_season']==1]
non_holiday = df[df['is_holiday_season']==0]

# ── DASHBOARD 1: EXECUTIVE OVERVIEW ──────────────────────────────────────────
fig = plt.figure(figsize=(22, 26), facecolor=LGRAY)
fig.suptitle('Customer Delivery Excellence — Operations Dashboard',
             fontsize=22, fontweight='bold', color=NAVY, y=0.98)
fig.text(0.5, 0.965, 'Amazon Global Transportation Services  |  Jan 2023 – Dec 2024  |  8,000 Orders Analyzed',
         ha='center', fontsize=12, color=DGRAY)

gs = gridspec.GridSpec(5, 4, figure=fig, hspace=0.45, wspace=0.35,
                       top=0.95, bottom=0.03, left=0.04, right=0.97)

# ── ROW 0: KPI CARDS ─────────────────────────────────────────────────────────
kpis = [
    (f"{total_orders:,}", "Total Orders", NAVY),
    (f"{on_time_rate:.1%}", "On-Time Rate", GREEN if on_time_rate > 0.8 else ORANGE),
    (f"{avg_satisfaction:.2f}/5.0", "Avg CSAT Score", GREEN if avg_satisfaction > 4.0 else ORANGE),
    (f"{return_rate:.1%}", "Return Rate", RED if return_rate > 0.1 else GREEN),
    (f"{avg_delay:.1f} days", "Avg Delay (Late)", ORANGE),
    (f"${total_revenue/1e6:.2f}M", "Total Revenue", NAVY),
    (f"{late_rate:.1%}", "Late Delivery Rate", RED if late_rate > 0.3 else ORANGE),
    (f"{damaged_rate:.1%}", "Damage/Loss Rate", RED if damaged_rate > 0.02 else GREEN),
]

for i, (val, label, color) in enumerate(kpis):
    row = i // 4
    col = i % 4
    if row > 1: break
    ax = fig.add_subplot(gs[0, col] if i < 4 else gs[1, col-4])
    ax.set_facecolor(WHITE)
    ax.set_xlim(0,1); ax.set_ylim(0,1)
    ax.axis('off')
    ax.add_patch(plt.Rectangle((0,0),1,1, facecolor=WHITE,
                                edgecolor=color, linewidth=2.5, transform=ax.transAxes))
    ax.text(0.5, 0.62, val, ha='center', va='center',
            fontsize=20, fontweight='bold', color=color, transform=ax.transAxes)
    ax.text(0.5, 0.22, label, ha='center', va='center',
            fontsize=10, color=DGRAY, transform=ax.transAxes)

# Fix: place KPI row 2 properly
for i, (val, label, color) in enumerate(kpis[4:]):
    ax = fig.add_subplot(gs[1, i])
    ax.set_facecolor(WHITE); ax.axis('off')
    ax.add_patch(plt.Rectangle((0,0),1,1, facecolor=WHITE,
                                edgecolor=color, linewidth=2.5, transform=ax.transAxes))
    ax.text(0.5, 0.62, val, ha='center', va='center',
            fontsize=20, fontweight='bold', color=color, transform=ax.transAxes)
    ax.text(0.5, 0.22, label, ha='center', va='center',
            fontsize=10, color=DGRAY, transform=ax.transAxes)

# ── ROW 2: Monthly On-Time Rate + Monthly Volume ──────────────────────────────
ax2 = fig.add_subplot(gs[2, :2])
months_label = [f"{row['month_name']}\n{row['year']}" for _, row in monthly.iterrows()]
colors_bar = [GREEN if r > 0.5 else ORANGE if r > 0.35 else RED
              for r in monthly['on_time']]
bars = ax2.bar(range(len(monthly)), monthly['on_time']*100,
               color=colors_bar, alpha=0.85, width=0.7, edgecolor=WHITE, linewidth=0.5)
ax2.axhline(y=80, color=RED, linestyle='--', linewidth=1.5, alpha=0.7, label='Target: 80%')
ax2.axhline(y=monthly['on_time'].mean()*100, color=NAVY, linestyle=':',
            linewidth=1.5, alpha=0.7, label=f"Avg: {monthly['on_time'].mean():.1%}")
ax2.set_xticks(range(len(monthly)))
ax2.set_xticklabels(months_label, fontsize=7, rotation=45, ha='right')
ax2.set_ylabel('On-Time Rate (%)', fontsize=10, color=DGRAY)
ax2.set_title('Monthly On-Time Delivery Rate', fontsize=12, fontweight='bold', color=NAVY, pad=8)
ax2.set_ylim(0, 100)
ax2.legend(fontsize=8)

ax3 = fig.add_subplot(gs[2, 2:])
ax3.fill_between(range(len(monthly)), monthly['orders'], alpha=0.3, color=NAVY)
ax3.plot(range(len(monthly)), monthly['orders'], color=NAVY, linewidth=2, marker='o', markersize=3)
ax3.set_xticks(range(len(monthly)))
ax3.set_xticklabels(months_label, fontsize=7, rotation=45, ha='right')
ax3.set_ylabel('Order Volume', fontsize=10, color=DGRAY)
ax3.set_title('Monthly Order Volume (Holiday Surge Visible)', fontsize=12, fontweight='bold', color=NAVY, pad=8)

# ── ROW 3: Carrier Performance + Regional Heatmap ────────────────────────────
ax4 = fig.add_subplot(gs[3, :2])
carrier_colors = [CARRIER_COLORS[c] for c in carrier_perf['carrier']]
bars4 = ax4.barh(carrier_perf['carrier'], carrier_perf['on_time_rate']*100,
                 color=carrier_colors, alpha=0.85, edgecolor=WHITE, linewidth=0.5)
ax4.axvline(x=80, color=RED, linestyle='--', linewidth=1.5, alpha=0.7)
for bar, val in zip(bars4, carrier_perf['on_time_rate']):
    ax4.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
             f'{val:.1%}', va='center', fontsize=9, fontweight='bold', color=DGRAY)
ax4.set_xlabel('On-Time Rate (%)', fontsize=10)
ax4.set_title('Carrier Performance — On-Time Rate', fontsize=12, fontweight='bold', color=NAVY, pad=8)
ax4.set_xlim(0, 105)

ax5 = fig.add_subplot(gs[3, 2:])
pivot = df.groupby(['region','carrier'])['delivery_status'].apply(
    lambda x: (x=='Delivered On-Time').mean()).unstack().fillna(0) * 100
sns.heatmap(pivot, ax=ax5, cmap='RdYlGn', annot=True, fmt='.0f',
            linewidths=0.5, linecolor=LGRAY,
            cbar_kws={'label': 'On-Time %', 'shrink': 0.8},
            annot_kws={'size': 8})
ax5.set_title('On-Time Rate: Region × Carrier (%)', fontsize=12, fontweight='bold', color=NAVY, pad=8)
ax5.set_xlabel('Carrier', fontsize=9)
ax5.set_ylabel('Region', fontsize=9)
ax5.tick_params(axis='x', rotation=30, labelsize=8)
ax5.tick_params(axis='y', rotation=0, labelsize=8)

# ── ROW 4: Status Distribution + CSAT by Category ────────────────────────────
ax6 = fig.add_subplot(gs[4, :2])
status_counts = df['delivery_status'].value_counts()
status_cols = [STATUS_COLORS[s] for s in status_counts.index]
wedges, texts, autotexts = ax6.pie(
    status_counts.values, labels=None, colors=status_cols,
    autopct='%1.1f%%', startangle=90, pctdistance=0.75,
    wedgeprops={'edgecolor': WHITE, 'linewidth': 2})
for at in autotexts:
    at.set_fontsize(9); at.set_fontweight('bold'); at.set_color(WHITE)
patches = [mpatches.Patch(color=STATUS_COLORS[s], label=f"{s} ({status_counts[s]:,})")
           for s in status_counts.index]
ax6.legend(handles=patches, loc='lower center', fontsize=8,
           bbox_to_anchor=(0.5, -0.15), ncol=2)
ax6.set_title('Delivery Status Distribution', fontsize=12, fontweight='bold', color=NAVY, pad=8)

ax7 = fig.add_subplot(gs[4, 2:])
cat_sorted = category_perf.sort_values('on_time_rate', ascending=True)
colors7 = [GREEN if r > 0.5 else ORANGE if r > 0.35 else RED
           for r in cat_sorted['on_time_rate']]
bars7 = ax7.barh(cat_sorted['product_category'], cat_sorted['on_time_rate']*100,
                 color=colors7, alpha=0.85, edgecolor=WHITE, linewidth=0.5)
for bar, val in zip(bars7, cat_sorted['on_time_rate']):
    ax7.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
             f'{val:.1%}', va='center', fontsize=9, fontweight='bold', color=DGRAY)
ax7.axvline(x=80, color=RED, linestyle='--', linewidth=1.5, alpha=0.7, label='Target 80%')
ax7.set_xlabel('On-Time Rate (%)', fontsize=10)
ax7.set_title('On-Time Rate by Product Category', fontsize=12, fontweight='bold', color=NAVY, pad=8)
ax7.set_xlim(0, 105)
ax7.legend(fontsize=8)

plt.savefig('/home/claude/dashboard_executive_overview.png', dpi=160,
            bbox_inches='tight', facecolor=LGRAY)
plt.close()
print("Dashboard 1 saved.")

# ── DASHBOARD 2: DEEP DIVE ────────────────────────────────────────────────────
fig2 = plt.figure(figsize=(22, 20), facecolor=LGRAY)
fig2.suptitle('Customer Delivery Excellence — Deep Dive Analysis',
              fontsize=22, fontweight='bold', color=NAVY, y=0.98)
fig2.text(0.5, 0.965, 'Delay Root Cause Analysis  |  Shipping Type Performance  |  Holiday Impact  |  Revenue & CSAT',
          ha='center', fontsize=12, color=DGRAY)

gs2 = gridspec.GridSpec(4, 3, figure=fig2, hspace=0.45, wspace=0.35,
                        top=0.94, bottom=0.04, left=0.05, right=0.97)

# Delay distribution
ax8 = fig2.add_subplot(gs2[0, :2])
late_df = df[df['delivery_status'] == 'Delivered Late']
ax8.hist(late_df['delay_days'], bins=20, color=ORANGE, alpha=0.8, edgecolor=WHITE, linewidth=0.5)
ax8.axvline(late_df['delay_days'].mean(), color=RED, linestyle='--', linewidth=2,
            label=f"Mean Delay: {late_df['delay_days'].mean():.1f} days")
ax8.axvline(late_df['delay_days'].median(), color=NAVY, linestyle='--', linewidth=2,
            label=f"Median Delay: {late_df['delay_days'].median():.1f} days")
ax8.set_xlabel('Delay (Days)', fontsize=10)
ax8.set_ylabel('Number of Orders', fontsize=10)
ax8.set_title('Distribution of Late Delivery Delays', fontsize=12, fontweight='bold', color=NAVY, pad=8)
ax8.legend(fontsize=9)

# Shipping type on-time rates
ax9 = fig2.add_subplot(gs2[0, 2])
ship_perf = df.groupby('shipping_type')['delivery_status'].apply(
    lambda x: (x=='Delivered On-Time').mean()).reset_index()
ship_perf.columns = ['shipping_type','on_time_rate']
ship_order = ['Same-Day','Overnight','Express','Standard']
ship_perf = ship_perf.set_index('shipping_type').reindex(ship_order).reset_index()
colors9 = [GREEN if r > 0.6 else ORANGE if r > 0.4 else RED for r in ship_perf['on_time_rate']]
ax9.bar(ship_perf['shipping_type'], ship_perf['on_time_rate']*100,
        color=colors9, alpha=0.85, edgecolor=WHITE, linewidth=0.5)
ax9.axhline(y=80, color=RED, linestyle='--', linewidth=1.5, alpha=0.7)
for i, (_, row) in enumerate(ship_perf.iterrows()):
    ax9.text(i, row['on_time_rate']*100 + 1, f"{row['on_time_rate']:.1%}",
             ha='center', fontsize=9, fontweight='bold', color=DGRAY)
ax9.set_ylabel('On-Time Rate (%)', fontsize=10)
ax9.set_title('On-Time Rate\nby Shipping Type', fontsize=12, fontweight='bold', color=NAVY, pad=8)
ax9.set_ylim(0, 105)
ax9.tick_params(axis='x', rotation=20)

# Holiday vs Non-Holiday comparison
ax10 = fig2.add_subplot(gs2[1, :2])
holiday_monthly = df.groupby(['year', 'month', 'month_name', 'is_holiday_season']).agg(
    on_time=('delivery_status', lambda x: (x=='Delivered On-Time').mean())
).reset_index().sort_values(['year','month'])
nh = holiday_monthly[holiday_monthly['is_holiday_season']==0]
h  = holiday_monthly[holiday_monthly['is_holiday_season']==1]
ax10.plot(range(len(nh)), nh['on_time']*100, color=BLUE, linewidth=2.5,
          marker='o', markersize=5, label='Regular Season')
ax10.fill_between(range(len(nh)), nh['on_time']*100, alpha=0.15, color=BLUE)
ax10.axhline(holiday['delivery_status'].apply(lambda x: x=='Delivered On-Time').mean()*100,
             color=RED, linestyle='--', linewidth=2,
             label=f"Holiday Avg: {holiday['delivery_status'].apply(lambda x: x=='Delivered On-Time').mean():.1%}")
ax10.axhline(non_holiday['delivery_status'].apply(lambda x: x=='Delivered On-Time').mean()*100,
             color=BLUE, linestyle='--', linewidth=2,
             label=f"Regular Avg: {non_holiday['delivery_status'].apply(lambda x: x=='Delivered On-Time').mean():.1%}")
ax10.set_ylabel('On-Time Rate (%)', fontsize=10)
ax10.set_title('On-Time Rate — Regular Season vs Holiday Season Impact', fontsize=12, fontweight='bold', color=NAVY, pad=8)
ax10.legend(fontsize=9)
ax10.set_ylim(0,100)

# CSAT vs Delay scatter
ax11 = fig2.add_subplot(gs2[1, 2])
sample = df.sample(500, random_state=42)
scatter_colors = [STATUS_COLORS[s] for s in sample['delivery_status']]
ax11.scatter(sample['delay_days'], sample['customer_satisfaction'],
             c=scatter_colors, alpha=0.5, s=20)
ax11.set_xlabel('Delay Days', fontsize=9)
ax11.set_ylabel('CSAT Score', fontsize=9)
ax11.set_title('CSAT vs Delay\n(Sample 500)', fontsize=11, fontweight='bold', color=NAVY, pad=8)
patches11 = [mpatches.Patch(color=STATUS_COLORS[s], label=s) for s in STATUS_COLORS]
ax11.legend(handles=patches11, fontsize=7, loc='upper right')

# Revenue by category
ax12 = fig2.add_subplot(gs2[2, :2])
cat_rev = category_perf.sort_values('revenue', ascending=True)
bars12 = ax12.barh(cat_rev['product_category'], cat_rev['revenue']/1000,
                   color=NAVY, alpha=0.8, edgecolor=WHITE, linewidth=0.5)
for bar, val in zip(bars12, cat_rev['revenue']):
    ax12.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
              f'${val/1000:.0f}K', va='center', fontsize=9, color=DGRAY)
ax12.set_xlabel('Revenue (USD Thousands)', fontsize=10)
ax12.set_title('Total Revenue by Product Category', fontsize=12, fontweight='bold', color=NAVY, pad=8)

# Return rate by carrier
ax13 = fig2.add_subplot(gs2[2, 2])
ret_carrier = df.groupby('carrier')['return_flag'].mean().reset_index()
ret_carrier = ret_carrier.sort_values('return_flag', ascending=False)
ret_colors = [CARRIER_COLORS[c] for c in ret_carrier['carrier']]
ax13.bar(ret_carrier['carrier'], ret_carrier['return_flag']*100,
         color=ret_colors, alpha=0.85, edgecolor=WHITE, linewidth=0.5)
for i, (_, row) in enumerate(ret_carrier.iterrows()):
    ax13.text(i, row['return_flag']*100 + 0.2, f"{row['return_flag']:.1%}",
              ha='center', fontsize=8, fontweight='bold', color=DGRAY)
ax13.set_ylabel('Return Rate (%)', fontsize=10)
ax13.set_title('Return Rate\nby Carrier', fontsize=11, fontweight='bold', color=NAVY, pad=8)
ax13.tick_params(axis='x', rotation=25, labelsize=8)

# Weekly pattern
ax14 = fig2.add_subplot(gs2[3, :])
day_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
day_perf = df.groupby('day_of_week').agg(
    orders=('order_id','count'),
    on_time=('delivery_status', lambda x: (x=='Delivered On-Time').mean())
).reindex(day_order).reset_index()
ax14_twin = ax14.twinx()
bars14 = ax14.bar(day_perf['day_of_week'], day_perf['orders'],
                  color=MGRAY, alpha=0.6, label='Order Volume')
line14 = ax14_twin.plot(day_perf['day_of_week'], day_perf['on_time']*100,
                        color=NAVY, linewidth=2.5, marker='D', markersize=7, label='On-Time Rate %')
ax14.set_ylabel('Order Volume', fontsize=10, color=DGRAY)
ax14_twin.set_ylabel('On-Time Rate (%)', fontsize=10, color=NAVY)
ax14.set_title('Order Volume & On-Time Rate by Day of Week', fontsize=12, fontweight='bold', color=NAVY, pad=8)
ax14_twin.set_ylim(0, 100)
lines = [mpatches.Patch(color=MGRAY, alpha=0.6, label='Order Volume'),
         mpatches.Patch(color=NAVY, label='On-Time Rate %')]
ax14.legend(handles=lines, fontsize=9, loc='upper right')

plt.savefig('/home/claude/dashboard_deep_dive.png', dpi=160,
            bbox_inches='tight', facecolor=LGRAY)
plt.close()
print("Dashboard 2 saved.")

# ── ANALYSIS SUMMARY ─────────────────────────────────────────────────────────
print("\n" + "="*60)
print("ANALYSIS SUMMARY — KEY FINDINGS")
print("="*60)
print(f"\nTotal Orders Analyzed:    {total_orders:,}")
print(f"Date Range:               Jan 2023 – Dec 2024")
print(f"Overall On-Time Rate:     {on_time_rate:.1%}  (Target: 80%)")
print(f"Average CSAT:             {avg_satisfaction:.2f}/5.0")
print(f"Return Rate:              {return_rate:.1%}")
print(f"\nTop Carrier (On-Time):    {carrier_perf.iloc[0]['carrier']} ({carrier_perf.iloc[0]['on_time_rate']:.1%})")
print(f"Worst Carrier (On-Time):  {carrier_perf.iloc[-1]['carrier']} ({carrier_perf.iloc[-1]['on_time_rate']:.1%})")
print(f"\nHoliday On-Time Rate:     {(holiday['delivery_status']=='Delivered On-Time').mean():.1%}")
print(f"Regular On-Time Rate:     {(non_holiday['delivery_status']=='Delivered On-Time').mean():.1%}")
print(f"Holiday Performance Gap:  {((non_holiday['delivery_status']=='Delivered On-Time').mean() - (holiday['delivery_status']=='Delivered On-Time').mean()):.1%}")
print(f"\nBest Region:              {region_perf.iloc[0]['region']} ({region_perf.iloc[0]['on_time_rate']:.1%})")
print(f"Worst Region:             {region_perf.iloc[-1]['region']} ({region_perf.iloc[-1]['on_time_rate']:.1%})")
