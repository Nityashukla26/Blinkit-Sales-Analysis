"""
Blinkit Data Analysis - 05: Marketing Campaign Analysis
========================================================
Skills demonstrated: ROAS, CTR, conversion rate, campaign benchmarking,
                     seaborn heatmaps, grouped bar charts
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
marketing = pd.read_csv("data/blinkit_marketing_performance.csv", parse_dates=["date"])

print("=" * 60)
print("  BLINKIT — MARKETING CAMPAIGN ANALYSIS")
print("=" * 60)

# ── Derived Metrics ───────────────────────────────────────────────────────────
marketing["ctr"]             = marketing["clicks"] / marketing["impressions"] * 100
marketing["conversion_rate"] = marketing["conversions"] / marketing["clicks"] * 100
marketing["cpa"]             = marketing["spend"] / marketing["conversions"]  # Cost per acquisition
marketing["profit"]          = marketing["revenue_generated"] - marketing["spend"]
marketing["roas"]            = marketing["revenue_generated"] / marketing["spend"]

# ── 1. ROAS by Campaign ───────────────────────────────────────────────────────
camp_perf = (
    marketing.groupby("campaign_name")
    .agg(
        total_spend=("spend", "sum"),
        total_revenue=("revenue_generated", "sum"),
        total_conversions=("conversions", "sum"),
        avg_roas=("roas", "mean"),
    )
    .reset_index()
    .sort_values("avg_roas", ascending=True)
)

fig, ax = plt.subplots(figsize=(11, 6))
colors = ["#4CAF50" if r >= 3 else "#FF9800" if r >= 2 else "#F44336"
          for r in camp_perf["avg_roas"]]
bars = ax.barh(camp_perf["campaign_name"], camp_perf["avg_roas"], color=colors)
ax.bar_label(bars, fmt="%.2fx", padding=4)
ax.axvline(1, color="red", linestyle="--", linewidth=1, alpha=0.7, label="Break-even (1x)")
ax.axvline(3, color="green", linestyle="--", linewidth=1, alpha=0.7, label="Good ROAS (3x)")
ax.set_title("ROAS by Campaign", fontsize=14, fontweight="bold")
ax.set_xlabel("Return on Ad Spend (ROAS)")
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/05_roas_by_campaign.png")
plt.close()
print("\n✅ Chart saved: 05_roas_by_campaign.png")

# ── 2. Channel Performance ───────────────────────────────────────────────────
channel_perf = (
    marketing.groupby("channel")
    .agg(
        total_impressions=("impressions", "sum"),
        total_clicks=("clicks", "sum"),
        total_conversions=("conversions", "sum"),
        total_spend=("spend", "sum"),
        total_revenue=("revenue_generated", "sum"),
    )
    .reset_index()
)
channel_perf["ctr"]             = channel_perf["total_clicks"] / channel_perf["total_impressions"] * 100
channel_perf["conversion_rate"] = channel_perf["total_conversions"] / channel_perf["total_clicks"] * 100
channel_perf["roas"]            = channel_perf["total_revenue"] / channel_perf["total_spend"]

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

axes[0].bar(channel_perf["channel"], channel_perf["ctr"],
            color=sns.color_palette("Set2", len(channel_perf)))
for bar, val in zip(axes[0].patches, channel_perf["ctr"]):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height()+0.1, f"{val:.2f}%",
                 ha="center", fontsize=9)
axes[0].set_title("Click-Through Rate by Channel", fontweight="bold")
axes[0].set_ylabel("CTR (%)")

axes[1].bar(channel_perf["channel"], channel_perf["conversion_rate"],
            color=sns.color_palette("Set3", len(channel_perf)))
for bar, val in zip(axes[1].patches, channel_perf["conversion_rate"]):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height()+0.1, f"{val:.2f}%",
                 ha="center", fontsize=9)
axes[1].set_title("Conversion Rate by Channel", fontweight="bold")
axes[1].set_ylabel("Conversion Rate (%)")

axes[2].bar(channel_perf["channel"], channel_perf["roas"],
            color=sns.color_palette("Paired", len(channel_perf)))
axes[2].axhline(1, color="red", linestyle="--", alpha=0.5)
for bar, val in zip(axes[2].patches, channel_perf["roas"]):
    axes[2].text(bar.get_x() + bar.get_width()/2, bar.get_height()+0.02, f"{val:.2f}x",
                 ha="center", fontsize=9)
axes[2].set_title("ROAS by Channel", fontweight="bold")
axes[2].set_ylabel("ROAS")

plt.suptitle("Marketing Channel Performance", fontsize=14, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/05_channel_performance.png", bbox_inches="tight")
plt.close()
print("✅ Chart saved: 05_channel_performance.png")

# ── 3. Spend vs Revenue Bubble Chart ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 6))
colors_map = {"App": "#4CAF50", "Email": "#2196F3", "SMS": "#FF9800", "Social Media": "#9C27B0"}
for _, row in channel_perf.iterrows():
    ax.scatter(row["total_spend"], row["total_revenue"],
               s=row["total_conversions"] * 3,
               color=colors_map.get(row["channel"], "#999"),
               alpha=0.8, edgecolors="white", linewidth=1.5,
               label=row["channel"])
    ax.annotate(row["channel"],
                (row["total_spend"], row["total_revenue"]),
                textcoords="offset points", xytext=(8, 5), fontsize=9)

# Break-even line
max_val = max(channel_perf["total_spend"].max(), channel_perf["total_revenue"].max())
import numpy as np
x_line = np.linspace(0, max_val, 100)
ax.plot(x_line, x_line, "r--", alpha=0.4, label="Break-even")

ax.set_title("Spend vs Revenue by Channel\n(Bubble size = Conversions)",
             fontsize=13, fontweight="bold")
ax.set_xlabel("Total Spend (₹)")
ax.set_ylabel("Total Revenue (₹)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e6:.1f}M"))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"₹{y/1e6:.1f}M"))
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/05_spend_vs_revenue.png")
plt.close()
print("✅ Chart saved: 05_spend_vs_revenue.png")

# ── 4. Target Audience Effectiveness ─────────────────────────────────────────
audience_perf = (
    marketing.groupby("target_audience")
    .agg(
        avg_roas=("roas", "mean"),
        avg_ctr=("ctr", "mean"),
        avg_conversion=("conversion_rate", "mean"),
        total_revenue=("revenue_generated", "sum"),
        total_spend=("spend", "sum"),
    )
    .reset_index()
)

fig, ax = plt.subplots(figsize=(9, 5))
x = range(len(audience_perf))
width = 0.35
bars1 = ax.bar([i - width/2 for i in x], audience_perf["avg_ctr"],
               width, label="Avg CTR (%)", color="#2196F3")
bars2 = ax.bar([i + width/2 for i in x], audience_perf["avg_conversion"],
               width, label="Avg Conv Rate (%)", color="#FF9800")
ax.set_xticks(list(x))
ax.set_xticklabels(audience_perf["target_audience"])
ax.set_title("CTR & Conversion Rate by Target Audience", fontsize=13, fontweight="bold")
ax.set_ylabel("Percentage (%)")
ax.legend()
ax.bar_label(bars1, fmt="%.1f%%", padding=3, fontsize=8)
ax.bar_label(bars2, fmt="%.1f%%", padding=3, fontsize=8)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/05_audience_effectiveness.png")
plt.close()
print("✅ Chart saved: 05_audience_effectiveness.png")

# ── 5. Heatmap: ROAS by Channel × Target Audience ────────────────────────────
heatmap_data = (
    marketing.groupby(["target_audience", "channel"])["roas"]
    .mean()
    .unstack(fill_value=0)
)

fig, ax = plt.subplots(figsize=(10, 5))
sns.heatmap(heatmap_data, annot=True, fmt=".2f", cmap="RdYlGn",
            linewidths=0.5, ax=ax, cbar_kws={"label": "ROAS"})
ax.set_title("ROAS Heatmap: Target Audience × Channel", fontsize=13, fontweight="bold")
ax.set_xlabel("Channel")
ax.set_ylabel("Target Audience")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/05_roas_heatmap.png")
plt.close()
print("✅ Chart saved: 05_roas_heatmap.png")

# ── Summary ───────────────────────────────────────────────────────────────────
best_channel = channel_perf.loc[channel_perf["roas"].idxmax(), "channel"]
best_campaign = camp_perf.loc[camp_perf["avg_roas"].idxmax(), "campaign_name"]

print("\n📊 MARKETING SUMMARY")
print("-" * 50)
print(f"  Total Campaigns       : {marketing['campaign_name'].nunique()}")
print(f"  Total Spend           : ₹{marketing['spend'].sum():,.2f}")
print(f"  Total Revenue         : ₹{marketing['revenue_generated'].sum():,.2f}")
print(f"  Total Profit          : ₹{marketing['profit'].sum():,.2f}")
print(f"  Overall ROAS          : {marketing['revenue_generated'].sum()/marketing['spend'].sum():.2f}x")
print(f"  Avg CTR               : {marketing['ctr'].mean():.2f}%")
print(f"  Avg Conversion Rate   : {marketing['conversion_rate'].mean():.2f}%")
print(f"  Best Channel (ROAS)   : {best_channel}")
print(f"  Best Campaign (ROAS)  : {best_campaign}")
print("\n✅ Marketing analysis complete.")
