"""
Script to print detailed analysis output from all datasets.
Run this to see a full console summary of every analysis.
"""

import pandas as pd
import warnings
warnings.filterwarnings("ignore")

SEP  = "=" * 65
SEP2 = "-" * 65

# ── Load ──────────────────────────────────────────────────────────
customers   = pd.read_csv("data/blinkit_customers.csv",          parse_dates=["registration_date"])
orders      = pd.read_csv("data/blinkit_orders.csv",             parse_dates=["order_date"])
order_items = pd.read_csv("data/blinkit_order_items.csv")
products    = pd.read_csv("data/blinkit_products.csv")
delivery    = pd.read_csv("data/blinkit_delivery_performance.csv")
marketing   = pd.read_csv("data/blinkit_marketing_performance.csv", parse_dates=["date"])
feedback    = pd.read_csv("data/blinkit_customer_feedback.csv")

# ─────────────────────────────────────────────────────────────────
print(SEP)
print("  📋  SECTION 1 — DATASET OVERVIEW")
print(SEP)
datasets = {
    "customers": customers, "orders": orders, "order_items": order_items,
    "products": products,   "delivery": delivery, "marketing": marketing,
    "feedback": feedback,
}
for name, df in datasets.items():
    print(f"  {name:<15}  rows={df.shape[0]:>6,}  cols={df.shape[1]:>2}  "
          f"nulls={df.isnull().sum().sum():>5}  dtypes: {', '.join(df.dtypes.astype(str).unique())}")

# ─────────────────────────────────────────────────────────────────
print(f"\n{SEP}")
print("  📊  SECTION 2 — TOP-LEVEL KPIs")
print(SEP)
on_time_pct  = (delivery["delivery_status"] == "On Time").mean() * 100
overall_roas = marketing["revenue_generated"].sum() / marketing["spend"].sum()
print(f"  Total Customers         : {len(customers):,}")
print(f"  Total Orders            : {len(orders):,}")
print(f"  Total Products          : {len(products):,}")
print(f"  Total Revenue           : ₹{orders['order_total'].sum():>14,.2f}")
print(f"  Avg Order Value         : ₹{orders['order_total'].mean():>14,.2f}")
print(f"  Min Order Value         : ₹{orders['order_total'].min():>14,.2f}")
print(f"  Max Order Value         : ₹{orders['order_total'].max():>14,.2f}")
print(f"  On-Time Delivery %      :  {on_time_pct:.1f}%")
print(f"  Avg Delivery Delay      :  {delivery['delivery_time_minutes'].mean():.2f} min")
print(f"  Avg Customer Rating     :  {feedback['rating'].mean():.2f} / 5")
print(f"  Total Marketing Spend   : ₹{marketing['spend'].sum():>14,.2f}")
print(f"  Total Marketing Revenue : ₹{marketing['revenue_generated'].sum():>14,.2f}")
print(f"  Overall ROAS            :  {overall_roas:.2f}x")

# ─────────────────────────────────────────────────────────────────
print(f"\n{SEP}")
print("  💰  SECTION 3 — SALES ANALYSIS")
print(SEP)

# Monthly revenue
orders["month"] = orders["order_date"].dt.to_period("M").astype(str)
monthly = (
    orders.groupby("month")
    .agg(orders_count=("order_id","count"), revenue=("order_total","sum"))
    .reset_index()
)
print("\n  Monthly Revenue & Orders:")
print(f"  {'Month':<10} {'Orders':>8} {'Revenue (₹)':>16}")
print(f"  {SEP2}")
for _, r in monthly.iterrows():
    print(f"  {r['month']:<10} {int(r['orders_count']):>8,} {r['revenue']:>16,.2f}")

# Revenue by category
items = order_items.merge(products[["product_id","category","margin_percentage"]], on="product_id", how="left")
items["line_total"] = items["quantity"] * items["unit_price"]
cat = (items.groupby("category")
       .agg(revenue=("line_total","sum"), units=("quantity","sum"), orders=("order_id","nunique"))
       .sort_values("revenue", ascending=False).reset_index())
print(f"\n  Revenue by Product Category:")
print(f"  {'Category':<30} {'Revenue (₹)':>14} {'Units':>8} {'Orders':>8}")
print(f"  {SEP2}")
for _, r in cat.iterrows():
    print(f"  {r['category']:<30} {r['revenue']:>14,.2f} {int(r['units']):>8,} {int(r['orders']):>8,}")

# Top 10 products
top_prod = (items.groupby("product_id")
            .agg(revenue=("line_total","sum"), units=("quantity","sum"))
            .reset_index()
            .merge(products[["product_id","product_name","category"]], on="product_id")
            .sort_values("revenue", ascending=False).head(10))
print(f"\n  Top 10 Products by Revenue:")
print(f"  {'Product':<25} {'Category':<25} {'Revenue (₹)':>14} {'Units':>6}")
print(f"  {SEP2}")
for _, r in top_prod.iterrows():
    print(f"  {r['product_name']:<25} {r['category']:<25} {r['revenue']:>14,.2f} {int(r['units']):>6,}")

# Payment method breakdown
pay = (orders.groupby("payment_method")
       .agg(count=("order_id","count"), revenue=("order_total","sum"), avg=("order_total","mean"))
       .sort_values("revenue", ascending=False).reset_index())
print(f"\n  Payment Method Analysis:")
print(f"  {'Method':<12} {'Orders':>8} {'Revenue (₹)':>16} {'Avg Order':>12}")
print(f"  {SEP2}")
for _, r in pay.iterrows():
    print(f"  {r['payment_method']:<12} {int(r['count']):>8,} {r['revenue']:>16,.2f} {r['avg']:>12,.2f}")

# Peak hours
orders["hour"] = orders["order_date"].dt.hour
hourly = orders.groupby("hour").agg(count=("order_id","count"), revenue=("order_total","sum")).reset_index()
peak   = hourly.loc[hourly["count"].idxmax()]
print(f"\n  Peak Trading Hour        : {int(peak['hour']):02d}:00 — {int(peak['count']):,} orders  ₹{peak['revenue']:,.0f}")

# Day of week
dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
orders["dow"] = orders["order_date"].dt.day_name()
dow = (orders.groupby("dow")["order_total"].agg(["count","sum"])
       .reindex(dow_order).reset_index()
       .rename(columns={"dow":"day","count":"orders","sum":"revenue"}))
print(f"\n  Revenue by Day of Week:")
print(f"  {'Day':<12} {'Orders':>8} {'Revenue (₹)':>16}")
print(f"  {SEP2}")
for _, r in dow.iterrows():
    print(f"  {r['day']:<12} {int(r['orders']):>8,} {r['revenue']:>16,.2f}")

# ─────────────────────────────────────────────────────────────────
print(f"\n{SEP}")
print("  👥  SECTION 4 — CUSTOMER ANALYSIS")
print(SEP)

seg = (customers.groupby("customer_segment")
       .agg(count=("customer_id","count"),
            avg_orders=("total_orders","mean"),
            avg_value=("avg_order_value","mean"))
       .assign(avg_ltv=lambda d: d["avg_orders"] * d["avg_value"])
       .sort_values("count", ascending=False).reset_index())
print(f"\n  Customer Segment Breakdown:")
print(f"  {'Segment':<12} {'Customers':>10} {'Avg Orders':>12} {'Avg Value':>12} {'Avg LTV':>14}")
print(f"  {SEP2}")
for _, r in seg.iterrows():
    print(f"  {r['customer_segment']:<12} {int(r['count']):>10,} {r['avg_orders']:>12.1f} ₹{r['avg_value']:>10,.2f} ₹{r['avg_ltv']:>12,.2f}")

# Top 10 customers by LTV
customers["ltv"] = customers["total_orders"] * customers["avg_order_value"]
top_cust = customers.nlargest(10, "ltv")[["customer_id","customer_name","customer_segment","total_orders","avg_order_value","ltv"]]
print(f"\n  Top 10 Customers by Lifetime Value:")
print(f"  {'Name':<22} {'Segment':<12} {'Orders':>7} {'Avg Order':>12} {'LTV':>14}")
print(f"  {SEP2}")
for _, r in top_cust.iterrows():
    print(f"  {r['customer_name']:<22} {r['customer_segment']:<12} {int(r['total_orders']):>7} ₹{r['avg_order_value']:>10,.2f} ₹{r['ltv']:>12,.2f}")

# Feedback
print(f"\n  Feedback Sentiment Summary:")
sent = feedback.groupby("sentiment").agg(count=("rating","count"), avg=("rating","mean")).reset_index()
for _, r in sent.iterrows():
    bar = "█" * int(r["count"] // 50)
    print(f"  {r['sentiment']:<10} {int(r['count']):>5,} feedbacks  avg rating {r['avg']:.2f}  {bar}")

fb_cat = (feedback.groupby(["feedback_category","sentiment"]).size()
          .unstack(fill_value=0)
          .assign(Total=lambda d: d.sum(axis=1))
          .sort_values("Total", ascending=False).reset_index())
print(f"\n  Feedback by Category:")
print(f"  {'Category':<22} {'Positive':>9} {'Neutral':>9} {'Negative':>9} {'Total':>7}")
print(f"  {SEP2}")
for _, r in fb_cat.iterrows():
    p = r.get("Positive",0); n = r.get("Neutral",0); neg = r.get("Negative",0)
    print(f"  {r['feedback_category']:<22} {int(p):>9} {int(n):>9} {int(neg):>9} {int(r['Total']):>7}")

# ─────────────────────────────────────────────────────────────────
print(f"\n{SEP}")
print("  🚚  SECTION 5 — DELIVERY PERFORMANCE")
print(SEP)

total_del  = len(delivery)
on_time    = (delivery["delivery_status"] == "On Time").sum()
delayed    = (delivery["delivery_status"] == "Delayed").sum()
print(f"\n  Total Deliveries        : {total_del:,}")
print(f"  On Time                 : {on_time:,}  ({on_time/total_del*100:.1f}%)")
print(f"  Delayed                 : {delayed:,}  ({delayed/total_del*100:.1f}%)")
print(f"  Avg Delay               : {delivery['delivery_time_minutes'].mean():.2f} min")
print(f"  Max Delay               : {delivery['delivery_time_minutes'].max():.0f} min")
print(f"  Avg Distance            : {delivery['distance_km'].mean():.2f} km")

reasons = (delivery[delivery["reasons_if_delayed"].notna() & (delivery["reasons_if_delayed"] != "")]
           ["reasons_if_delayed"].value_counts().head(8))
print(f"\n  Top Delay Reasons:")
for reason, cnt in reasons.items():
    bar = "█" * int(cnt // 20)
    print(f"  {str(reason):<30} {cnt:>5,}  {bar}")

# distance buckets
def dbucket(km):
    if km < 1: return "< 1 km"
    if km < 2: return "1–2 km"
    if km < 3: return "2–3 km"
    if km < 5: return "3–5 km"
    return "5+ km"
delivery["dist_bucket"] = delivery["distance_km"].apply(dbucket)
dbuck = (delivery.groupby("dist_bucket")
         .agg(deliveries=("order_id","count"),
              on_time_pct=("delivery_status", lambda x: (x=="On Time").mean()*100),
              avg_delay=("delivery_time_minutes","mean"))
         .reset_index())
print(f"\n  Delivery Performance by Distance:")
print(f"  {'Bucket':<12} {'Deliveries':>12} {'On-Time %':>10} {'Avg Delay':>10}")
print(f"  {SEP2}")
for _, r in dbuck.iterrows():
    print(f"  {r['dist_bucket']:<12} {int(r['deliveries']):>12,} {r['on_time_pct']:>9.1f}% {r['avg_delay']:>9.2f}m")

# ─────────────────────────────────────────────────────────────────
print(f"\n{SEP}")
print("  📣  SECTION 6 — MARKETING PERFORMANCE")
print(SEP)

marketing["roas"]      = marketing["revenue_generated"] / marketing["spend"]
marketing["ctr"]       = marketing["clicks"] / marketing["impressions"] * 100
marketing["conv_rate"] = marketing["conversions"] / marketing["clicks"] * 100
marketing["cpa"]       = marketing["spend"] / marketing["conversions"]
marketing["profit"]    = marketing["revenue_generated"] - marketing["spend"]

# Campaign summary
camp = (marketing.groupby("campaign_name")
        .agg(spend=("spend","sum"), revenue=("revenue_generated","sum"),
             roas=("roas","mean"), ctr=("ctr","mean"),
             conv=("conv_rate","mean"), conversions=("conversions","sum"))
        .round(2).sort_values("roas", ascending=False).reset_index())
print(f"\n  Campaign Performance (sorted by ROAS):")
print(f"  {'Campaign':<28} {'Spend':>12} {'Revenue':>12} {'ROAS':>7} {'CTR%':>7} {'Conv%':>7}")
print(f"  {SEP2}")
for _, r in camp.iterrows():
    flag = "🟢" if r["roas"] >= 3 else "🟡" if r["roas"] >= 1 else "🔴"
    print(f"  {flag} {r['campaign_name']:<26} ₹{r['spend']:>10,.0f} ₹{r['revenue']:>10,.0f} {r['roas']:>6.2f}x {r['ctr']:>6.1f}% {r['conv']:>6.1f}%")

# Channel summary
channel = (marketing.groupby("channel")
           .agg(spend=("spend","sum"), revenue=("revenue_generated","sum"),
                clicks=("clicks","sum"), impressions=("impressions","sum"),
                conversions=("conversions","sum"))
           .assign(roas=lambda d: d["revenue"]/d["spend"],
                   ctr=lambda d: d["clicks"]/d["impressions"]*100)
           .round(2).sort_values("roas", ascending=False).reset_index())
print(f"\n  Channel Performance:")
print(f"  {'Channel':<16} {'Spend':>12} {'Revenue':>12} {'ROAS':>7} {'CTR%':>7} {'Conversions':>12}")
print(f"  {SEP2}")
for _, r in channel.iterrows():
    print(f"  {r['channel']:<16} ₹{r['spend']:>10,.0f} ₹{r['revenue']:>10,.0f} {r['roas']:>6.2f}x {r['ctr']:>6.1f}% {int(r['conversions']):>12,}")

# Audience summary
aud = (marketing.groupby("target_audience")
       .agg(spend=("spend","sum"), revenue=("revenue_generated","sum"),
            roas=("roas","mean"), ctr=("ctr","mean"))
       .round(2).sort_values("roas", ascending=False).reset_index())
print(f"\n  Performance by Target Audience:")
print(f"  {'Audience':<16} {'Spend':>12} {'Revenue':>12} {'ROAS':>7} {'CTR%':>7}")
print(f"  {SEP2}")
for _, r in aud.iterrows():
    print(f"  {r['target_audience']:<16} ₹{r['spend']:>10,.0f} ₹{r['revenue']:>10,.0f} {r['roas']:>6.2f}x {r['ctr']:>6.1f}%")

# ─────────────────────────────────────────────────────────────────
print(f"\n{SEP}")
print("  📦  SECTION 7 — INVENTORY SNAPSHOT")
print(SEP)

inventory = pd.read_csv("data/blinkit_inventory.csv")
total_received = inventory["stock_received"].sum()
total_damaged  = inventory["damaged_stock"].sum()
damage_rate    = total_damaged / total_received * 100
print(f"\n  Total Stock Received    : {total_received:,}")
print(f"  Total Damaged Stock     : {total_damaged:,}")
print(f"  Overall Damage Rate     : {damage_rate:.2f}%")

top_damaged = (inventory.groupby("product_id")
               .agg(received=("stock_received","sum"), damaged=("damaged_stock","sum"))
               .assign(damage_rate=lambda d: d["damaged"]/d["received"].replace(0,1)*100)
               .sort_values("damaged", ascending=False).head(10).reset_index()
               .merge(products[["product_id","product_name","category"]], on="product_id", how="left"))
print(f"\n  Top 10 Products by Damaged Stock:")
print(f"  {'Product':<25} {'Category':<25} {'Received':>10} {'Damaged':>10} {'Rate%':>7}")
print(f"  {SEP2}")
for _, r in top_damaged.iterrows():
    print(f"  {str(r['product_name']):<25} {str(r['category']):<25} {int(r['received']):>10,} {int(r['damaged']):>10,} {r['damage_rate']:>6.1f}%")

# ─────────────────────────────────────────────────────────────────
print(f"\n{SEP}")
print("  📁  SECTION 8 — OUTPUT FILES GENERATED")
print(SEP)
import os, glob
all_outputs = sorted(glob.glob("outputs/**/*", recursive=True))
for f in all_outputs:
    if os.path.isfile(f):
        size = os.path.getsize(f)
        label = f"{size/1024:.1f} KB" if size < 1_000_000 else f"{size/1_000_000:.2f} MB"
        print(f"  {f:<55} {label:>10}")

print(f"\n{SEP}")
print("  ✅  ALL SCRIPTS COMPLETED SUCCESSFULLY")
print(SEP)
