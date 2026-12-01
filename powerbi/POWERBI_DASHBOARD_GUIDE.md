# Power BI Dashboard — Blinkit Data Analysis

## What you will build

Five interactive report pages connected by slicers and drill-through:

| Page | What it shows |
|---|---|
| 1. Executive Overview | Top-level KPIs at a glance |
| 2. Sales & Revenue | Revenue trends, categories, payment methods |
| 3. Customer Insights | Segments, RFM, growth, feedback |
| 4. Delivery Performance | On-time %, delays, partner performance |
| 5. Marketing ROI | ROAS, CTR, channel and campaign breakdown |

---

## Step 1 — Load the data

1. Open Power BI Desktop → **Home → Get Data → Text/CSV**
2. Load all 7 files one by one:

| File | Rename to |
|---|---|
| blinkit_customers.csv | Customers |
| blinkit_orders.csv | Orders |
| blinkit_order_items.csv | OrderItems |
| blinkit_products.csv | Products |
| blinkit_delivery_performance.csv | DeliveryPerformance |
| blinkit_marketing_performance.csv | MarketingPerformance |
| blinkit_customer_feedback.csv | CustomerFeedback |

---

## Step 2 — Transform data (Power Query)

Open **Transform Data** for each table:

**Orders table**
- Change `order_date` → Date/Time type
- Add column: `Order Month` = `Date.ToText([order_date], "yyyy-MM")`
- Add column: `Hour of Day` = `Time.Hour(DateTime.Time([order_date]))`
- Add column: `Day of Week` = `Date.DayOfWeekName([order_date])`

**MarketingPerformance table**
- Add column: `CTR %` = `[clicks] / [impressions] * 100`
- Add column: `Conversion Rate %` = `[conversions] / [clicks] * 100`
- Add column: `CPA` = `[spend] / [conversions]`

**OrderItems table**
- Add column: `Line Total` = `[quantity] * [unit_price]`

Click **Close & Apply** when done.

---

## Step 3 — Build the data model (Star Schema)

Go to **Model view** and create these relationships:

```
Orders ──────────────── Customers       (Orders[customer_id] → Customers[customer_id])
Orders ──────────────── DeliveryPerf    (Orders[order_id]    → DeliveryPerf[order_id])
Orders ──────────────── CustomerFeedback(Orders[order_id]    → CustomerFeedback[order_id])
OrderItems ─────────── Orders           (OrderItems[order_id] → Orders[order_id])
OrderItems ─────────── Products         (OrderItems[product_id] → Products[product_id])
```

All relationships are **Many-to-One**, **Single** direction cross-filter.

---

## Step 4 — Create DAX Measures

Create a blank table called `_Measures` to keep them organised.

```dax
-- ── Core Revenue ────────────────────────────────────────
Total Revenue =
    SUM(Orders[order_total])

Total Orders =
    COUNTROWS(Orders)

Avg Order Value =
    AVERAGE(Orders[order_total])

Total Customers =
    COUNTROWS(Customers)

-- ── Delivery ────────────────────────────────────────────
On-Time Deliveries =
    CALCULATE(
        COUNTROWS(DeliveryPerformance),
        DeliveryPerformance[delivery_status] = "On Time"
    )

On-Time % =
    DIVIDE(
        [On-Time Deliveries],
        COUNTROWS(DeliveryPerformance),
        0
    ) * 100

Avg Delay Minutes =
    AVERAGE(DeliveryPerformance[delivery_time_minutes])

-- ── Marketing ───────────────────────────────────────────
Total Ad Spend =
    SUM(MarketingPerformance[spend])

Marketing Revenue =
    SUM(MarketingPerformance[revenue_generated])

Overall ROAS =
    DIVIDE([Marketing Revenue], [Total Ad Spend], 0)

Total Conversions =
    SUM(MarketingPerformance[conversions])

Overall CTR % =
    DIVIDE(
        SUM(MarketingPerformance[clicks]),
        SUM(MarketingPerformance[impressions]),
        0
    ) * 100

-- ── Customer ─────────────────────────────────────────────
Avg Rating =
    AVERAGE(CustomerFeedback[rating])

Positive Feedback % =
    DIVIDE(
        CALCULATE(COUNTROWS(CustomerFeedback), CustomerFeedback[sentiment] = "Positive"),
        COUNTROWS(CustomerFeedback),
        0
    ) * 100

-- ── Category Revenue ─────────────────────────────────────
Category Revenue =
    SUMX(
        OrderItems,
        OrderItems[quantity] * OrderItems[unit_price]
    )

-- ── MoM Revenue Growth ───────────────────────────────────
MoM Revenue Growth % =
    VAR current_month = [Total Revenue]
    VAR prev_month =
        CALCULATE(
            [Total Revenue],
            DATEADD(Orders[order_date], -1, MONTH)
        )
    RETURN
        DIVIDE(current_month - prev_month, prev_month, BLANK()) * 100
```

---

## Step 5 — Build the report pages

---

### Page 1 — Executive Overview

**Background colour:** #F5F5F5

**KPI Cards (top row)** — use the Card visual for each:
- Total Revenue (format: ₹ #,##0)
- Total Orders
- On-Time %
- Avg Rating
- Overall ROAS

**Line Chart — Monthly Revenue Trend**
- X-axis: Orders[Order Month]
- Y-axis: [Total Revenue]
- Title: "Revenue Over Time"

**Donut Chart — Customer Segments**
- Values: [Total Customers]
- Legend: Customers[customer_segment]
- Colours: Premium=Green, Regular=Blue, New=Orange, Inactive=Red

**Slicers (right panel)**
- Orders[Order Month] — dropdown
- Customers[customer_segment] — list
- Orders[payment_method] — list

---

### Page 2 — Sales & Revenue

**Clustered Bar Chart — Revenue by Category**
- Y-axis: Products[category]
- X-axis: [Category Revenue]
- Sort: descending by revenue
- Data labels: on

**Line & Clustered Column — Orders by Hour**
- X-axis: Orders[Hour of Day]
- Column: [Total Orders]
- Line: [Avg Order Value]

**Clustered Column — Revenue by Day of Week**
- X-axis: Orders[Day of Week]
- Y-axis: [Total Revenue]
- Sort: Mon → Sun

**Matrix — Top 10 Products**
- Rows: Products[product_name], Products[category]
- Values: [Category Revenue], Units Sold = SUM(OrderItems[quantity])
- Conditional formatting on revenue column (data bars)

**Slicers:** Date range, Category, Payment method

---

### Page 3 — Customer Insights

**KPI Cards**
- Total Customers
- Avg Order Value
- Avg Lifetime Value = AVERAGEX(Customers, Customers[total_orders] * Customers[avg_order_value])
- Avg Rating

**Stacked Bar — Feedback Sentiment by Category**
- Y-axis: CustomerFeedback[feedback_category]
- X-axis: count of feedback_id
- Legend: CustomerFeedback[sentiment]
- Colours: Positive=Green, Neutral=Yellow, Negative=Red

**Clustered Column — Customers by Segment**
- X-axis: customer_segment
- Y-axis: count of customer_id

**Area Chart — Customer Registration Growth**
- X-axis: Customers[registration_date] (month level)
- Y-axis: count of customer_id

**Table — Customer Segment Summary**
- Columns: Segment | Customer Count | Avg Orders | Avg Order Value | Avg Rating
- Conditional formatting on Avg Rating

---

### Page 4 — Delivery Performance

**Gauge — On-Time Delivery %**
- Value: [On-Time %]
- Min: 0, Max: 100
- Target: 90
- Colour zones: 0-70=Red, 70-85=Orange, 85-100=Green

**KPI Cards**
- On-Time %
- Avg Delay Minutes
- Total Deliveries

**Column Chart — On-Time % by Month**
- X-axis: DeliveryPerformance[promised_time] (month)
- Y-axis: [On-Time %]
- Reference line at 90%

**Bar Chart — Top Delay Reasons**
- Y-axis: DeliveryPerformance[reasons_if_delayed]
- X-axis: Count of order_id
- Filter: delivery_status = "Delayed"

**Scatter Chart — Distance vs Delay**
- X-axis: DeliveryPerformance[distance_km]
- Y-axis: DeliveryPerformance[delivery_time_minutes]
- Legend: DeliveryPerformance[delivery_status]
- Play axis: promised_time (month)

**Table — Partner Performance**
- Columns: Partner ID | Deliveries | On-Time % | Avg Delay | Avg Distance
- Conditional formatting: On-Time % data bars

---

### Page 5 — Marketing ROI

**KPI Cards (top row)**
- Total Ad Spend
- Marketing Revenue
- Overall ROAS
- Overall CTR %
- Total Conversions

**Horizontal Bar Chart — ROAS by Campaign**
- Y-axis: MarketingPerformance[campaign_name]
- X-axis: [Overall ROAS]
- Reference line at 1 (break-even) and 3 (good ROAS)
- Conditional colour: < 1 = Red, 1–3 = Orange, > 3 = Green

**Clustered Column — CTR & Conversion Rate by Channel**
- X-axis: MarketingPerformance[channel]
- Y-axis: [Overall CTR %] and [Conversion Rate %]

**Scatter Chart — Spend vs Revenue by Campaign**
- X-axis: [Total Ad Spend]
- Y-axis: [Marketing Revenue]
- Size: [Total Conversions]
- Legend: MarketingPerformance[channel]
- Reference line: Y = X (break-even)

**Matrix Heatmap — ROAS by Channel × Audience**
- Rows: MarketingPerformance[target_audience]
- Columns: MarketingPerformance[channel]
- Values: [Overall ROAS]
- Background colour: conditional formatting (low=red, high=green)

**Slicers:** Channel, Target Audience, Campaign Name

---

## Step 6 — Formatting tips

- Use **Blinkit brand colours**: #4CAF50 (green), #FFCC00 (yellow), #212121 (dark)
- Set canvas size: **1280 × 720** (16:9) in View → Page Size
- Add a **header bar** on each page: Rectangle shape, fill #212121, white text with page name
- Enable **drill-through** on the Customer Segments page: right-click a segment → drill through to a customer detail page
- Use **bookmarks** to toggle between chart views (e.g. revenue by category vs by brand)
- Add a **navigation bar** using Buttons → Page Navigator

---

## Step 7 — Publish

1. **File → Save As** → name it `Blinkit_Dashboard.pbix`
2. **Home → Publish** → select your workspace in Power BI Service
3. In Power BI Service: set a **scheduled refresh** if connecting to live data
4. Share the dashboard link or embed in a presentation

---

## Key Insights to Highlight on the Dashboard

- Revenue peak hour: **8 AM** — good for flash-sale push notifications
- Best performing day: **Sunday** — schedule weekend campaigns
- On-time delivery: **69.4%** — below the 90% industry target, Traffic is the #1 cause
- Top ROAS channel: **Email** — highest return per rupee spent
- RFM Champions: **~423 customers** — target for loyalty rewards
- Avg rating: **3.34/5** — Delivery and App Experience are the lowest-rated categories
