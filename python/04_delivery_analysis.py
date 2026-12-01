"""
Blinkit Data Analysis - 04: Delivery Performance Analysis
==========================================================
Skills demonstrated: datetime analysis, binning, scatter plots,
                     correlation, operational KPIs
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
delivery = pd.read_csv("data/blinkit_delivery_performance.csv",
                       parse_dates=["promised_time", "actual_time"])
orders   = pd.read_csv("data/blinkit_orders.csv", parse_dates=["order_date"])

print("=" * 60)
print("  BLINKIT — DELIVERY PERFORMANCE ANALYSIS")
print("=" * 60)

# ── 1. On-Time vs Delayed ─────────────────────────────────────────────────────
status_counts = delivery["delivery_status"].value_counts()
on_time_pct   = (delivery["delivery_status"] == "On Time").mean() * 100

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

colors_d = ["#4CAF50" if s == "On Time" else "#F44336" for s in status_counts.index]
axes[0].pie(status_counts, labels=status_counts.index, autopct="%1.1f%%",
            colors=colors_d, startangle=90)
axes[0].set_title("Delivery Status Distribution", fontweight="bold")

# Delay minutes distribution (filter out early deliveries)
delayed = delivery[delivery["delivery_time_minutes"] > 0]
axes[1].hist(delayed["delivery_time_minutes"], bins=40, color="#EF5350", edgecolor="white")
axes[1].axvline(delayed["delivery_time_minutes"].mean(), color="navy", linestyle="--",
                label=f"Mean Delay: {delayed['delivery_time_minutes'].mean():.1f} min")
axes[1].set_title("Distribution of Delivery Delay (minutes)", fontweight="bold")
axes[1].set_xlabel("Delay (minutes)")
axes[1].set_ylabel("Frequency")
axes[1].legend()

plt.suptitle("Delivery Performance Overview", fontsize=14, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_delivery_overview.png", bbox_inches="tight")
plt.close()
print(f"\n✅ Chart saved: 04_delivery_overview.png  (On-Time: {on_time_pct:.1f}%)")

# ── 2. Distance vs Delivery Time ──────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5))
# Map status to colour; fill unknown values with grey
color_map    = {"On Time": "#4CAF50", "Delayed": "#F44336"}
point_colors = delivery["delivery_status"].map(color_map).fillna("#9E9E9E").tolist()
ax.scatter(delivery["distance_km"], delivery["delivery_time_minutes"],
           c=point_colors, alpha=0.4, s=15, edgecolors="none")

# Add trend line for delayed
from numpy.polynomial.polynomial import polyfit
import numpy as np
mask = ~delivery["delivery_time_minutes"].isna()
x_vals = delivery.loc[mask, "distance_km"]
y_vals = delivery.loc[mask, "delivery_time_minutes"]
try:
    b, m = polyfit(x_vals, y_vals, 1)
    x_line = np.linspace(x_vals.min(), x_vals.max(), 200)
    ax.plot(x_line, b + m * x_line, color="navy", linewidth=1.5, linestyle="--", label="Trend")
except Exception:
    pass

from matplotlib.patches import Patch
legend_elements = [Patch(facecolor="#4CAF50", label="On Time"),
                   Patch(facecolor="#F44336", label="Delayed")]
ax.legend(handles=legend_elements)
ax.set_title("Distance vs Delivery Delay Time", fontsize=13, fontweight="bold")
ax.set_xlabel("Distance (km)")
ax.set_ylabel("Delay (minutes)")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_distance_vs_delay.png")
plt.close()
print("✅ Chart saved: 04_distance_vs_delay.png")

# ── 3. Delay Reason Analysis ──────────────────────────────────────────────────
reasons = delivery[delivery["reasons_if_delayed"].notna() &
                   (delivery["reasons_if_delayed"] != "")]
reason_counts = reasons["reasons_if_delayed"].value_counts().head(10)

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(reason_counts.index, reason_counts.values, color="#FF7043")
ax.bar_label(bars, fmt="%d", padding=4)
ax.set_title("Top Reasons for Delivery Delays", fontsize=13, fontweight="bold")
ax.set_xlabel("Frequency")
ax.invert_yaxis()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_delay_reasons.png")
plt.close()
print("✅ Chart saved: 04_delay_reasons.png")

# ── 4. Hourly Delivery Performance ───────────────────────────────────────────
# Rename delivery columns before merge to avoid collision with orders columns
delivery_slim = delivery[["order_id", "delivery_time_minutes", "delivery_status"]].copy()
delivery_slim = delivery_slim.rename(columns={
    "delivery_time_minutes": "del_delay_min",
    "delivery_status": "del_status"
})
orders_with_del = orders.merge(delivery_slim, on="order_id", how="left")
orders_with_del["hour"] = orders_with_del["order_date"].dt.hour
hourly_del = (
    orders_with_del.groupby("hour")
    .agg(
        on_time_pct=("del_status", lambda x: (x == "On Time").mean() * 100),
        avg_delay=("del_delay_min", "mean"),
        order_count=("order_id", "count")
    )
    .reset_index()
)

fig, ax1 = plt.subplots(figsize=(12, 5))
ax1.bar(hourly_del["hour"], hourly_del["order_count"], color="#B0BEC5", alpha=0.6, label="Orders")
ax1.set_ylabel("Order Count", color="#607D8B")
ax1.set_xlabel("Hour of Day")

ax2 = ax1.twinx()
ax2.plot(hourly_del["hour"], hourly_del["on_time_pct"], color="#4CAF50",
         marker="o", linewidth=2, label="On-Time %")
ax2.set_ylabel("On-Time %", color="#4CAF50")
ax2.set_ylim(0, 110)

ax1.set_title("Hourly Order Volume & On-Time Delivery %", fontsize=13, fontweight="bold")
ax1.set_xticks(range(0, 24))
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="lower left")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_hourly_delivery_performance.png")
plt.close()
print("✅ Chart saved: 04_hourly_delivery_performance.png")

# ── 5. Partner Performance (top 20 busiest partners) ─────────────────────────
partner_perf = (
    delivery.groupby("delivery_partner_id")
    .agg(
        total_deliveries=("order_id", "count"),
        on_time_pct=("delivery_status", lambda x: (x == "On Time").mean() * 100),
        avg_delay=("delivery_time_minutes", "mean"),
        avg_distance=("distance_km", "mean"),
    )
    .reset_index()
    .sort_values("total_deliveries", ascending=False)
    .head(20)
)

fig, ax = plt.subplots(figsize=(10, 5))
scatter = ax.scatter(
    partner_perf["total_deliveries"],
    partner_perf["on_time_pct"],
    s=partner_perf["avg_distance"] * 20,
    c=partner_perf["avg_delay"],
    cmap="RdYlGn_r",
    alpha=0.8,
    edgecolors="gray"
)
cb = plt.colorbar(scatter, ax=ax)
cb.set_label("Avg Delay (min)")
ax.axhline(90, color="green", linestyle="--", alpha=0.5, label="90% target")
ax.set_title("Delivery Partner Performance (Top 20 by Volume)\nBubble size = Avg Distance",
             fontsize=12, fontweight="bold")
ax.set_xlabel("Total Deliveries")
ax.set_ylabel("On-Time %")
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_partner_performance.png")
plt.close()
print("✅ Chart saved: 04_partner_performance.png")

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n📊 DELIVERY SUMMARY")
print("-" * 50)
print(f"  Total Deliveries      : {len(delivery):,}")
print(f"  On-Time Delivery %    : {on_time_pct:.1f}%")
print(f"  Avg Delay (all)       : {delivery['delivery_time_minutes'].mean():.1f} min")
print(f"  Avg Distance          : {delivery['distance_km'].mean():.2f} km")
top_reason = reason_counts.index[0] if len(reason_counts) > 0 else "N/A"
print(f"  Top Delay Reason      : {top_reason}")
corr = delivery[["distance_km", "delivery_time_minutes"]].corr().iloc[0, 1]
print(f"  Distance-Delay Corr.  : {corr:.3f}")
print("\n✅ Delivery analysis complete.")
