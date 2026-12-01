"""
Blinkit Data Analysis - 02: Sales & Revenue Analysis
=====================================================
Skills demonstrated: pandas merging, groupby, time-series, matplotlib
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)
sns.set_theme(style="whitegrid", palette="Set2")

# ── Load Data ─────────────────────────────────────────────────────────────────
orders      = pd.read_csv("data/blinkit_orders.csv", parse_dates=["order_date"])
order_items = pd.read_csv("data/blinkit_order_items.csv")
products    = pd.read_csv("data/blinkit_products.csv")

print("=" * 60)
print("  BLINKIT — SALES & REVENUE ANALYSIS")
print("=" * 60)

# ── 1. Revenue by Product Category ───────────────────────────────────────────
items_with_products = order_items.merge(products[["product_id", "category", "margin_percentage"]],
                                        on="product_id", how="left")
items_with_products["line_total"] = items_with_products["quantity"] * items_with_products["unit_price"]
items_with_products["estimated_margin"] = (
    items_with_products["line_total"] * items_with_products["margin_percentage"] / 100
)

cat_revenue = (
    items_with_products.groupby("category")
    .agg(total_revenue=("line_total", "sum"),
         total_margin=("estimated_margin", "sum"),
         total_orders=("order_id", "nunique"))
    .sort_values("total_revenue", ascending=False)
    .reset_index()
)

fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.barh(cat_revenue["category"], cat_revenue["total_revenue"],
               color=sns.color_palette("Set2", len(cat_revenue)))
ax.bar_label(bars, fmt="₹%.0f", padding=4, fontsize=8)
ax.set_title("Revenue by Product Category", fontsize=14, fontweight="bold")
ax.set_xlabel("Total Revenue (₹)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e6:.1f}M"))
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_revenue_by_category.png")
plt.close()
print("\n✅ Chart saved: 02_revenue_by_category.png")

# ── 2. Top 10 Best-Selling Products ──────────────────────────────────────────
product_sales = (
    items_with_products.groupby("product_id")
    .agg(total_qty=("quantity", "sum"),
         total_revenue=("line_total", "sum"))
    .reset_index()
    .merge(products[["product_id", "product_name", "category"]], on="product_id", how="left")
    .sort_values("total_revenue", ascending=False)
    .head(10)
)

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(
    product_sales["product_name"] + " (" + product_sales["category"] + ")",
    product_sales["total_revenue"],
    color="#5C6BC0"
)
ax.bar_label(bars, fmt="₹%.0f", padding=4, fontsize=8)
ax.set_title("Top 10 Best-Selling Products by Revenue", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Revenue (₹)")
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_top10_products.png")
plt.close()
print("✅ Chart saved: 02_top10_products.png")

# ── 3. Revenue by Hour of Day ─────────────────────────────────────────────────
orders["hour"] = orders["order_date"].dt.hour
hourly = orders.groupby("hour").agg(
    order_count=("order_id", "count"),
    avg_order_value=("order_total", "mean")
).reset_index()

fig, ax1 = plt.subplots(figsize=(12, 5))
color1 = "#FF9800"
ax1.bar(hourly["hour"], hourly["order_count"], color=color1, alpha=0.7, label="Order Count")
ax1.set_xlabel("Hour of Day (24h)")
ax1.set_ylabel("Order Count", color=color1)
ax1.tick_params(axis="y", labelcolor=color1)

ax2 = ax1.twinx()
ax2.plot(hourly["hour"], hourly["avg_order_value"], color="#5C6BC0",
         marker="o", linewidth=2, label="Avg Order Value")
ax2.set_ylabel("Avg Order Value (₹)", color="#5C6BC0")
ax2.tick_params(axis="y", labelcolor="#5C6BC0")

ax1.set_title("Orders and Avg Order Value by Hour of Day", fontsize=13, fontweight="bold")
ax1.set_xticks(range(0, 24))
fig.legend(loc="upper left", bbox_to_anchor=(0.1, 0.95))
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_hourly_orders.png")
plt.close()
print("✅ Chart saved: 02_hourly_orders.png")

# ── 4. Revenue by Day of Week ─────────────────────────────────────────────────
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
orders["day_of_week"] = orders["order_date"].dt.day_name()
dow_revenue = (
    orders.groupby("day_of_week")["order_total"]
    .agg(["sum", "count", "mean"])
    .reindex(day_order)
    .reset_index()
    .rename(columns={"sum": "total_revenue", "count": "order_count", "mean": "avg_order"})
)

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(dow_revenue["day_of_week"], dow_revenue["total_revenue"],
              color=sns.color_palette("coolwarm", 7))
ax.bar_label(bars, fmt="₹%.0f", padding=3, fontsize=8)
ax.set_title("Revenue by Day of Week", fontsize=13, fontweight="bold")
ax.set_ylabel("Total Revenue (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e6:.1f}M"))
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_revenue_by_dow.png")
plt.close()
print("✅ Chart saved: 02_revenue_by_dow.png")

# ── 5. Payment Method vs Avg Order Value ─────────────────────────────────────
pay_stats = (
    orders.groupby("payment_method")["order_total"]
    .agg(["mean", "count", "sum"])
    .reset_index()
    .rename(columns={"mean": "avg_order", "count": "total_orders", "sum": "total_revenue"})
    .sort_values("avg_order", ascending=False)
)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].bar(pay_stats["payment_method"], pay_stats["avg_order"],
            color=["#4CAF50", "#2196F3", "#FF9800"])
axes[0].set_title("Avg Order Value by Payment Method", fontsize=12, fontweight="bold")
axes[0].set_ylabel("Avg Order Value (₹)")
for bar, val in zip(axes[0].patches, pay_stats["avg_order"]):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                 f"₹{val:.0f}", ha="center", fontsize=9)

axes[1].bar(pay_stats["payment_method"], pay_stats["total_revenue"],
            color=["#4CAF50", "#2196F3", "#FF9800"])
axes[1].set_title("Total Revenue by Payment Method", fontsize=12, fontweight="bold")
axes[1].set_ylabel("Total Revenue (₹)")
axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e6:.1f}M"))

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_payment_analysis.png")
plt.close()
print("✅ Chart saved: 02_payment_analysis.png")

# ── 6. Print Summary ──────────────────────────────────────────────────────────
print("\n📊 SALES SUMMARY")
print("-" * 50)
print(f"  Total Revenue          : ₹{orders['order_total'].sum():,.2f}")
print(f"  Total Orders           : {len(orders):,}")
print(f"  Avg Order Value        : ₹{orders['order_total'].mean():,.2f}")
print(f"  Peak Hour              : {hourly.loc[hourly['order_count'].idxmax(), 'hour']}:00")
print(f"  Best Day               : {dow_revenue.loc[dow_revenue['total_revenue'].idxmax(), 'day_of_week']}")
print(f"\n  Top Category           : {cat_revenue.iloc[0]['category']}")
print(f"  Top Category Revenue   : ₹{cat_revenue.iloc[0]['total_revenue']:,.2f}")
print(f"\n  Top Product            : {product_sales.iloc[0]['product_name']}")
print(f"  Top Product Revenue    : ₹{product_sales.iloc[0]['total_revenue']:,.2f}")
print("\n✅ Sales analysis complete.")
