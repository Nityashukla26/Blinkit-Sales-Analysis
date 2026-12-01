"""
Blinkit Data Analysis - 01: Exploratory Data Analysis (EDA)
============================================================
Skills demonstrated: pandas, matplotlib, seaborn, data profiling
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os

# ── Setup ──────────────────────────────────────────────────────────────────────
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", palette="Set2")
plt.rcParams.update({"figure.dpi": 130, "figure.figsize": (10, 5)})

# ── Load all datasets ──────────────────────────────────────────────────────────
print("=" * 60)
print("  BLINKIT DATA ANALYSIS — EDA")
print("=" * 60)

customers  = pd.read_csv("data/blinkit_customers.csv")
orders     = pd.read_csv("data/blinkit_orders.csv", parse_dates=["order_date"])
order_items= pd.read_csv("data/blinkit_order_items.csv")
products   = pd.read_csv("data/blinkit_products.csv")
delivery   = pd.read_csv("data/blinkit_delivery_performance.csv")
inventory  = pd.read_csv("data/blinkit_inventory.csv")
marketing  = pd.read_csv("data/blinkit_marketing_performance.csv", parse_dates=["date"])
feedback   = pd.read_csv("data/blinkit_customer_feedback.csv", parse_dates=["feedback_date"])

datasets = {
    "Customers":         customers,
    "Orders":            orders,
    "Order Items":       order_items,
    "Products":          products,
    "Delivery":          delivery,
    "Inventory":         inventory,
    "Marketing":         marketing,
    "Customer Feedback": feedback,
}

# ── 1. Dataset Overview ────────────────────────────────────────────────────────
print("\n📋 DATASET OVERVIEW")
print("-" * 60)
summary_rows = []
for name, df in datasets.items():
    nulls = df.isnull().sum().sum()
    dups  = df.duplicated().sum()
    summary_rows.append({
        "Dataset":    name,
        "Rows":       df.shape[0],
        "Columns":    df.shape[1],
        "Null Values":nulls,
        "Duplicates": dups,
    })
    print(f"  {name:<25} | {df.shape[0]:>6} rows | {df.shape[1]:>2} cols | "
          f"Nulls: {nulls:>4} | Dups: {dups}")

summary_df = pd.DataFrame(summary_rows)

# ── 2. Orders: monthly trend ──────────────────────────────────────────────────
orders["year_month"] = orders["order_date"].dt.to_period("M")
monthly = orders.groupby("year_month").agg(
    order_count=("order_id", "count"),
    total_revenue=("order_total", "sum"),
).reset_index()
monthly["year_month"] = monthly["year_month"].astype(str)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].bar(monthly["year_month"], monthly["order_count"], color="#4CAF50")
axes[0].set_title("Monthly Order Volume", fontsize=13, fontweight="bold")
axes[0].set_xlabel("Month")
axes[0].set_ylabel("Orders")
axes[0].tick_params(axis="x", rotation=45)

axes[1].plot(monthly["year_month"], monthly["total_revenue"], marker="o", color="#FF9800", linewidth=2)
axes[1].set_title("Monthly Revenue Trend", fontsize=13, fontweight="bold")
axes[1].set_xlabel("Month")
axes[1].set_ylabel("Revenue (₹)")
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e6:.1f}M"))
axes[1].tick_params(axis="x", rotation=45)

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_monthly_orders_revenue.png")
plt.close()
print("\n✅ Chart saved: 01_monthly_orders_revenue.png")

# ── 3. Customer Segment Distribution ─────────────────────────────────────────
seg_counts = customers["customer_segment"].value_counts()

fig, ax = plt.subplots(figsize=(7, 5))
colors = ["#4CAF50", "#2196F3", "#FF9800", "#F44336"]
wedges, texts, autotexts = ax.pie(
    seg_counts, labels=seg_counts.index, autopct="%1.1f%%",
    colors=colors, startangle=140, pctdistance=0.8
)
for at in autotexts:
    at.set_fontsize(10)
ax.set_title("Customer Segment Distribution", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_customer_segments.png")
plt.close()
print("✅ Chart saved: 01_customer_segments.png")

# ── 4. Order Value Distribution ──────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(orders["order_total"], bins=50, color="#5C6BC0", edgecolor="white")
ax.axvline(orders["order_total"].mean(), color="red", linestyle="--",
           label=f"Mean: ₹{orders['order_total'].mean():.0f}")
ax.axvline(orders["order_total"].median(), color="orange", linestyle="--",
           label=f"Median: ₹{orders['order_total'].median():.0f}")
ax.set_title("Order Value Distribution", fontsize=13, fontweight="bold")
ax.set_xlabel("Order Total (₹)")
ax.set_ylabel("Frequency")
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_order_value_distribution.png")
plt.close()
print("✅ Chart saved: 01_order_value_distribution.png")

# ── 5. Payment Method Breakdown ───────────────────────────────────────────────
pay_counts = orders["payment_method"].value_counts()

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.barh(pay_counts.index, pay_counts.values,
               color=["#4CAF50", "#2196F3", "#FF9800"])
ax.bar_label(bars, fmt="%d", padding=4)
ax.set_title("Orders by Payment Method", fontsize=13, fontweight="bold")
ax.set_xlabel("Number of Orders")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_payment_methods.png")
plt.close()
print("✅ Chart saved: 01_payment_methods.png")

# ── 6. Delivery Status Breakdown ─────────────────────────────────────────────
del_counts = orders["delivery_status"].value_counts()

fig, ax = plt.subplots(figsize=(7, 4))
colors_d = ["#4CAF50" if s == "On Time" else "#F44336" for s in del_counts.index]
bars = ax.bar(del_counts.index, del_counts.values, color=colors_d, edgecolor="white")
ax.bar_label(bars, fmt="%d", padding=3)
ax.set_title("Order Delivery Status", fontsize=13, fontweight="bold")
ax.set_ylabel("Count")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_delivery_status.png")
plt.close()
print("✅ Chart saved: 01_delivery_status.png")

# ── 7. Feedback Sentiment ────────────────────────────────────────────────────
sent_counts = feedback["sentiment"].value_counts()

fig, ax = plt.subplots(figsize=(7, 4))
sent_colors = {"Positive": "#4CAF50", "Neutral": "#FFC107", "Negative": "#F44336"}
colors_s = [sent_colors.get(s, "#999") for s in sent_counts.index]
bars = ax.bar(sent_counts.index, sent_counts.values, color=colors_s, edgecolor="white")
ax.bar_label(bars, fmt="%d", padding=3)
ax.set_title("Customer Feedback Sentiment", fontsize=13, fontweight="bold")
ax.set_ylabel("Count")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_feedback_sentiment.png")
plt.close()
print("✅ Chart saved: 01_feedback_sentiment.png")

# ── 8. Print Key Stats ────────────────────────────────────────────────────────
print("\n📊 KEY SUMMARY STATISTICS")
print("-" * 60)
print(f"  Total Customers      : {len(customers):,}")
print(f"  Total Orders         : {len(orders):,}")
print(f"  Total Revenue        : ₹{orders['order_total'].sum():,.2f}")
print(f"  Avg Order Value      : ₹{orders['order_total'].mean():,.2f}")
print(f"  Total Products       : {len(products):,}")
print(f"  On-Time Delivery %   : {(orders['delivery_status']=='On Time').mean()*100:.1f}%")
print(f"  Avg Customer Rating  : {feedback['rating'].mean():.2f} / 5")
print(f"  Total Marketing Spend: ₹{marketing['spend'].sum():,.2f}")
print(f"  Total Revenue (Mktg) : ₹{marketing['revenue_generated'].sum():,.2f}")
print(f"  Overall ROAS         : {marketing['revenue_generated'].sum()/marketing['spend'].sum():.2f}x")
print("\n✅ EDA complete. All charts saved to /outputs/")
