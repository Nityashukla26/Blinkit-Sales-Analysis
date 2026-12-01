"""
Blinkit Data Analysis - 03: Customer Analysis
==============================================
Skills demonstrated: customer segmentation, RFM analysis, cohort logic,
                     pandas, seaborn heatmaps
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
customers = pd.read_csv("data/blinkit_customers.csv",
                        parse_dates=["registration_date"])
orders    = pd.read_csv("data/blinkit_orders.csv", parse_dates=["order_date"])
feedback  = pd.read_csv("data/blinkit_customer_feedback.csv",
                        parse_dates=["feedback_date"])

print("=" * 60)
print("  BLINKIT — CUSTOMER ANALYSIS")
print("=" * 60)

# ── 1. Customer Segment: Orders & Spend ──────────────────────────────────────
seg_stats = (
    customers.groupby("customer_segment")
    .agg(
        customer_count=("customer_id", "count"),
        avg_orders=("total_orders", "mean"),
        avg_order_value=("avg_order_value", "mean"),
        total_ltv=("avg_order_value", lambda x: (x * customers.loc[x.index, "total_orders"]).sum()),
    )
    .reset_index()
    .sort_values("customer_count", ascending=False)
)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
palette = {"Premium": "#4CAF50", "Regular": "#2196F3", "New": "#FF9800", "Inactive": "#F44336"}
colors = [palette.get(s, "#999") for s in seg_stats["customer_segment"]]

axes[0].bar(seg_stats["customer_segment"], seg_stats["customer_count"], color=colors)
axes[0].set_title("Customers per Segment", fontweight="bold")
axes[0].set_ylabel("Count")
for bar, val in zip(axes[0].patches, seg_stats["customer_count"]):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height()+2, str(val), ha="center", fontsize=9)

axes[1].bar(seg_stats["customer_segment"], seg_stats["avg_orders"], color=colors)
axes[1].set_title("Avg Orders per Segment", fontweight="bold")
axes[1].set_ylabel("Avg Orders")

axes[2].bar(seg_stats["customer_segment"], seg_stats["avg_order_value"], color=colors)
axes[2].set_title("Avg Order Value per Segment", fontweight="bold")
axes[2].set_ylabel("Avg Order Value (₹)")

plt.suptitle("Customer Segment Analysis", fontsize=14, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_customer_segments.png", bbox_inches="tight")
plt.close()
print("\n✅ Chart saved: 03_customer_segments.png")

# ── 2. Customer Registration Growth ──────────────────────────────────────────
customers["reg_month"] = customers["registration_date"].dt.to_period("M")
reg_growth = customers.groupby("reg_month").size().reset_index(name="new_customers")
reg_growth["cumulative"] = reg_growth["new_customers"].cumsum()
reg_growth["reg_month"] = reg_growth["reg_month"].astype(str)

fig, ax1 = plt.subplots(figsize=(12, 5))
ax1.bar(reg_growth["reg_month"], reg_growth["new_customers"],
        color="#42A5F5", alpha=0.7, label="New Customers")
ax1.set_ylabel("New Customers", color="#42A5F5")
ax1.tick_params(axis="x", rotation=45)

ax2 = ax1.twinx()
ax2.plot(reg_growth["reg_month"], reg_growth["cumulative"],
         color="#EF5350", linewidth=2, marker="o", label="Cumulative")
ax2.set_ylabel("Total Customers", color="#EF5350")

ax1.set_title("Customer Registration Growth Over Time", fontsize=13, fontweight="bold")
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_customer_growth.png")
plt.close()
print("✅ Chart saved: 03_customer_growth.png")

# ── 3. RFM Analysis ───────────────────────────────────────────────────────────
# Recency, Frequency, Monetary — using customers table directly
snapshot_date = orders["order_date"].max()

order_cust = orders.groupby("customer_id").agg(
    last_order=("order_date", "max"),
    frequency=("order_id", "count"),
    monetary=("order_total", "sum"),
).reset_index()

order_cust["recency"] = (snapshot_date - order_cust["last_order"]).dt.days

# Score 1-5 (5 = best)
order_cust["R_score"] = pd.qcut(order_cust["recency"], q=5, labels=[5,4,3,2,1], duplicates="drop")
order_cust["F_score"] = pd.qcut(order_cust["frequency"].rank(method="first"), q=5, labels=[1,2,3,4,5])
order_cust["M_score"] = pd.qcut(order_cust["monetary"].rank(method="first"), q=5, labels=[1,2,3,4,5])
order_cust["RFM_score"] = (
    order_cust["R_score"].astype(int) +
    order_cust["F_score"].astype(int) +
    order_cust["M_score"].astype(int)
)

def rfm_segment(score):
    if score >= 13:  return "Champions"
    elif score >= 10: return "Loyal Customers"
    elif score >= 7:  return "Potential Loyalists"
    elif score >= 5:  return "At Risk"
    else:             return "Lost"

order_cust["rfm_segment"] = order_cust["RFM_score"].apply(rfm_segment)

rfm_dist = order_cust["rfm_segment"].value_counts()
seg_order = ["Champions", "Loyal Customers", "Potential Loyalists", "At Risk", "Lost"]
rfm_dist = rfm_dist.reindex([s for s in seg_order if s in rfm_dist.index])

fig, ax = plt.subplots(figsize=(9, 5))
rfm_colors = ["#4CAF50", "#8BC34A", "#FFC107", "#FF5722", "#F44336"]
bars = ax.bar(rfm_dist.index, rfm_dist.values, color=rfm_colors[:len(rfm_dist)])
ax.bar_label(bars, fmt="%d", padding=3)
ax.set_title("RFM Customer Segmentation", fontsize=13, fontweight="bold")
ax.set_ylabel("Number of Customers")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_rfm_segments.png")
plt.close()
print("✅ Chart saved: 03_rfm_segments.png")

# ── 4. Avg Rating by Customer Segment ─────────────────────────────────────────
feedback_cust = feedback.merge(customers[["customer_id", "customer_segment"]],
                               on="customer_id", how="left")
seg_rating = feedback_cust.groupby("customer_segment")["rating"].mean().sort_values()

fig, ax = plt.subplots(figsize=(8, 4))
colors_r = [palette.get(s, "#999") for s in seg_rating.index]
bars = ax.barh(seg_rating.index, seg_rating.values, color=colors_r)
ax.bar_label(bars, fmt="%.2f", padding=4)
ax.set_xlim(0, 5.5)
ax.axvline(3, color="gray", linestyle="--", alpha=0.5, label="Neutral (3.0)")
ax.set_title("Avg Rating by Customer Segment", fontsize=13, fontweight="bold")
ax.set_xlabel("Average Rating (out of 5)")
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_rating_by_segment.png")
plt.close()
print("✅ Chart saved: 03_rating_by_segment.png")

# ── 5. Feedback Category Breakdown ────────────────────────────────────────────
cat_sent = (
    feedback.groupby(["feedback_category", "sentiment"])
    .size()
    .unstack(fill_value=0)
    .reindex(columns=["Positive", "Neutral", "Negative"], fill_value=0)
)

fig, ax = plt.subplots(figsize=(10, 5))
cat_sent.plot(kind="bar", ax=ax,
              color={"Positive": "#4CAF50", "Neutral": "#FFC107", "Negative": "#F44336"},
              edgecolor="white")
ax.set_title("Feedback Category by Sentiment", fontsize=13, fontweight="bold")
ax.set_ylabel("Count")
ax.set_xlabel("")
plt.xticks(rotation=30, ha="right")
ax.legend(title="Sentiment")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_feedback_categories.png")
plt.close()
print("✅ Chart saved: 03_feedback_categories.png")

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n📊 CUSTOMER SUMMARY")
print("-" * 50)
print(f"  Total Customers         : {len(customers):,}")
print(f"  Most Common Segment     : {customers['customer_segment'].mode()[0]}")
print(f"  Avg Orders per Customer : {customers['total_orders'].mean():.1f}")
print(f"  Avg Lifetime Value      : ₹{(customers['avg_order_value'] * customers['total_orders']).mean():,.2f}")
print(f"  Champions (RFM)         : {(order_cust['rfm_segment']=='Champions').sum():,}")
print(f"  At Risk / Lost (RFM)    : {order_cust['rfm_segment'].isin(['At Risk','Lost']).sum():,}")
print(f"  Avg Feedback Rating     : {feedback['rating'].mean():.2f}/5")
print("\n✅ Customer analysis complete.")
