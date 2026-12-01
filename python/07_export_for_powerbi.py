"""
Blinkit Data Analysis - 07: Export Clean Tables for Power BI
=============================================================
Power BI works best when the data is already clean and has
calculated columns added. This script creates ready-to-import
CSVs in the outputs/powerbi/ folder.

Tables exported:
  - fact_orders.csv          : Orders with date parts pre-split
  - fact_order_items.csv     : Line items with revenue column
  - fact_delivery.csv        : Delivery with delay flag & buckets
  - fact_marketing.csv       : Marketing with CTR, ROAS, CPA added
  - fact_feedback.csv        : Feedback with numeric sentiment
  - dim_customers.csv        : Customers with LTV column
  - dim_products.csv         : Products with discount % column
  - dim_date.csv             : Full date dimension table
"""

import os
import pandas as pd

# Output folder
PBI_DIR = "outputs/powerbi"
os.makedirs(PBI_DIR, exist_ok=True)

print("=" * 55)
print("  BLINKIT — EXPORT DATA FOR POWER BI")
print("=" * 55)

# ------------------------------------------------------------------
# Load raw CSVs
# ------------------------------------------------------------------
customers   = pd.read_csv("data/blinkit_customers.csv",         parse_dates=["registration_date"])
orders      = pd.read_csv("data/blinkit_orders.csv",            parse_dates=["order_date"])
order_items = pd.read_csv("data/blinkit_order_items.csv")
products    = pd.read_csv("data/blinkit_products.csv")
delivery    = pd.read_csv("data/blinkit_delivery_performance.csv", parse_dates=["promised_time","actual_time"])
marketing   = pd.read_csv("data/blinkit_marketing_performance.csv", parse_dates=["date"])
feedback    = pd.read_csv("data/blinkit_customer_feedback.csv", parse_dates=["feedback_date"])

# ------------------------------------------------------------------
# 1. Fact: Orders
#    Add date parts so Power BI visuals can slice by year/month/day
# ------------------------------------------------------------------
fact_orders = orders.copy()
fact_orders["year"]        = fact_orders["order_date"].dt.year
fact_orders["month_num"]   = fact_orders["order_date"].dt.month
fact_orders["month_name"]  = fact_orders["order_date"].dt.strftime("%B")    # e.g. January
fact_orders["month_year"]  = fact_orders["order_date"].dt.strftime("%Y-%m") # e.g. 2024-01
fact_orders["day_of_week"] = fact_orders["order_date"].dt.strftime("%A")    # e.g. Monday
fact_orders["hour"]        = fact_orders["order_date"].dt.hour
fact_orders["date_only"]   = fact_orders["order_date"].dt.date

fact_orders.to_csv(f"{PBI_DIR}/fact_orders.csv", index=False)
print("\n✅ fact_orders.csv")
print(f"   Rows: {len(fact_orders):,}  |  Columns: {fact_orders.shape[1]}")

# ------------------------------------------------------------------
# 2. Fact: Order Items
#    Add line_total so Power BI can sum revenue without a measure
# ------------------------------------------------------------------
fact_order_items = order_items.copy()
fact_order_items["line_total"] = fact_order_items["quantity"] * fact_order_items["unit_price"]

fact_order_items.to_csv(f"{PBI_DIR}/fact_order_items.csv", index=False)
print("\n✅ fact_order_items.csv")
print(f"   Rows: {len(fact_order_items):,}  |  Columns: {fact_order_items.shape[1]}")

# ------------------------------------------------------------------
# 3. Fact: Delivery
#    Add a is_on_time flag (1/0) and distance bucket column
# ------------------------------------------------------------------
fact_delivery = delivery.copy()

# 1 = on time, 0 = delayed — useful for CALCULATE() in DAX
fact_delivery["is_on_time"] = (fact_delivery["delivery_status"] == "On Time").astype(int)

# Group distances into buckets for bar charts
def distance_bucket(km):
    if km < 1:   return "< 1 km"
    if km < 2:   return "1–2 km"
    if km < 3:   return "2–3 km"
    if km < 5:   return "3–5 km"
    return "5+ km"

fact_delivery["distance_bucket"] = fact_delivery["distance_km"].apply(distance_bucket)

# Replace empty delay reason with a label so it shows in charts
fact_delivery["reasons_if_delayed"] = (
    fact_delivery["reasons_if_delayed"]
    .fillna("None / On Time")
    .replace("", "None / On Time")
)

fact_delivery.to_csv(f"{PBI_DIR}/fact_delivery.csv", index=False)
print("\n✅ fact_delivery.csv")
print(f"   Rows: {len(fact_delivery):,}  |  Columns: {fact_delivery.shape[1]}")

# ------------------------------------------------------------------
# 4. Fact: Marketing
#    Pre-calculate CTR, Conversion Rate, ROAS, CPA, and Profit
# ------------------------------------------------------------------
fact_marketing = marketing.copy()

fact_marketing["ctr_pct"]          = round(fact_marketing["clicks"] / fact_marketing["impressions"] * 100, 2)
fact_marketing["conversion_rate"]  = round(fact_marketing["conversions"] / fact_marketing["clicks"] * 100, 2)
fact_marketing["roas"]             = round(fact_marketing["revenue_generated"] / fact_marketing["spend"], 2)
fact_marketing["cpa"]              = round(fact_marketing["spend"] / fact_marketing["conversions"], 2)
fact_marketing["profit"]           = round(fact_marketing["revenue_generated"] - fact_marketing["spend"], 2)

# Label ROAS performance for easy colour coding in Power BI
def roas_label(r):
    if r >= 3:   return "Good (≥3x)"
    if r >= 1:   return "Moderate (1–3x)"
    return "Poor (<1x)"

fact_marketing["roas_label"] = fact_marketing["roas"].apply(roas_label)

fact_marketing.to_csv(f"{PBI_DIR}/fact_marketing.csv", index=False)
print("\n✅ fact_marketing.csv")
print(f"   Rows: {len(fact_marketing):,}  |  Columns: {fact_marketing.shape[1]}")

# ------------------------------------------------------------------
# 5. Fact: Customer Feedback
#    Add numeric rating tier and sentiment score for averaging
# ------------------------------------------------------------------
fact_feedback = feedback.copy()

# Numeric score: Positive=1, Neutral=0, Negative=-1
# Useful for a single "Net Sentiment Score" DAX measure
sentiment_score = {"Positive": 1, "Neutral": 0, "Negative": -1}
fact_feedback["sentiment_score"] = fact_feedback["sentiment"].map(sentiment_score)

# Star rating tier label
def rating_tier(r):
    if r >= 4:   return "High (4–5)"
    if r >= 3:   return "Medium (3)"
    return "Low (1–2)"

fact_feedback["rating_tier"] = fact_feedback["rating"].apply(rating_tier)

fact_feedback.to_csv(f"{PBI_DIR}/fact_feedback.csv", index=False)
print("\n✅ fact_feedback.csv")
print(f"   Rows: {len(fact_feedback):,}  |  Columns: {fact_feedback.shape[1]}")

# ------------------------------------------------------------------
# 6. Dimension: Customers
#    Add estimated lifetime value and registration year/month
# ------------------------------------------------------------------
dim_customers = customers.copy()

dim_customers["lifetime_value"]  = round(dim_customers["total_orders"] * dim_customers["avg_order_value"], 2)
dim_customers["reg_year"]        = dim_customers["registration_date"].dt.year
dim_customers["reg_month"]       = dim_customers["registration_date"].dt.strftime("%Y-%m")

# Order frequency bucket — useful for segment analysis in Power BI
def order_bucket(n):
    if n == 1:          return "1 order"
    if n <= 5:          return "2–5 orders"
    if n <= 10:         return "6–10 orders"
    return "11+ orders"

dim_customers["order_frequency_bucket"] = dim_customers["total_orders"].apply(order_bucket)

dim_customers.to_csv(f"{PBI_DIR}/dim_customers.csv", index=False)
print("\n✅ dim_customers.csv")
print(f"   Rows: {len(dim_customers):,}  |  Columns: {dim_customers.shape[1]}")

# ------------------------------------------------------------------
# 7. Dimension: Products
#    Add discount percentage column
# ------------------------------------------------------------------
dim_products = products.copy()

dim_products["discount_pct"] = round(
    (dim_products["mrp"] - dim_products["price"]) / dim_products["mrp"] * 100, 2
)

dim_products.to_csv(f"{PBI_DIR}/dim_products.csv", index=False)
print("\n✅ dim_products.csv")
print(f"   Rows: {len(dim_products):,}  |  Columns: {dim_products.shape[1]}")

# ------------------------------------------------------------------
# 8. Dimension: Date Table
#    A continuous date table is essential for DAX time intelligence.
#    Power BI needs every date from min to max to be present.
# ------------------------------------------------------------------
min_date = orders["order_date"].min().normalize()   # start of day
max_date = orders["order_date"].max().normalize()

all_dates = pd.date_range(start=min_date, end=max_date, freq="D")

dim_date = pd.DataFrame({"date": all_dates})
dim_date["year"]            = dim_date["date"].dt.year
dim_date["quarter"]         = dim_date["date"].dt.quarter
dim_date["quarter_label"]   = "Q" + dim_date["quarter"].astype(str)
dim_date["month_num"]       = dim_date["date"].dt.month
dim_date["month_name"]      = dim_date["date"].dt.strftime("%B")       # January
dim_date["month_short"]     = dim_date["date"].dt.strftime("%b")       # Jan
dim_date["month_year"]      = dim_date["date"].dt.strftime("%Y-%m")    # 2024-01
dim_date["week_num"]        = dim_date["date"].dt.isocalendar().week.astype(int)
dim_date["day_of_week_num"] = dim_date["date"].dt.dayofweek + 1        # 1=Mon, 7=Sun
dim_date["day_name"]        = dim_date["date"].dt.strftime("%A")       # Monday
dim_date["is_weekend"]      = dim_date["day_of_week_num"].isin([6, 7]).astype(int)
dim_date["date"]            = dim_date["date"].dt.date   # store as plain date

dim_date.to_csv(f"{PBI_DIR}/dim_date.csv", index=False)
print("\n✅ dim_date.csv")
print(f"   Rows: {len(dim_date):,}  |  Date range: {min_date.date()} → {max_date.date()}")

# ------------------------------------------------------------------
# Summary
# ------------------------------------------------------------------
print("\n" + "=" * 55)
print("  All files saved to: outputs/powerbi/")
print("=" * 55)
print("\nNext step:")
print("  1. Open Power BI Desktop")
print("  2. Get Data → Folder → select outputs/powerbi/")
print("  3. Load all 8 CSV files")
print("  4. Follow POWERBI_DASHBOARD_GUIDE.md to build the model")
print("     and create the 5 report pages.")
