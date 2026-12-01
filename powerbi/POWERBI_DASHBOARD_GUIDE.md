# Power BI Dashboard — Blinkit (Easy 2-Page Guide)

Build a simple 2-page dashboard:
- **Page 1 — Sales Overview:** revenue, orders, categories, hourly trend
- **Page 2 — Delivery & Marketing:** on-time %, delay reasons, ROAS

No prior Power BI knowledge needed. Just follow the steps in order.

---

## STEP 1 — Load the data (5 minutes)

1. Open **Power BI Desktop**
2. Click **Home → Get Data → Text/CSV**
3. Pick the file `data/blinkit_orders.csv` → click **Load**
4. Repeat for all 7 files (Get Data → Text/CSV each time):

| # | File (from data folder) | Table name in Power BI |
|---|---|---|
| 1 | blinkit_orders.csv | Orders |
| 2 | blinkit_customers.csv | Customers |
| 3 | blinkit_order_items.csv | OrderItems |
| 4 | blinkit_products.csv | Products |
| 5 | blinkit_delivery_performance.csv | DeliveryPerformance |
| 6 | blinkit_marketing_performance.csv | MarketingPerformance |
| 7 | blinkit_customer_feedback.csv | CustomerFeedback |

---

## STEP 2 — Connect the tables (2 minutes)

1. Click the **Model view** icon (left sidebar, looks like tables)
2. Drag from one table to another to connect them:

```
Orders[customer_id]      →  Customers[customer_id]
Orders[order_id]         →  DeliveryPerformance[order_id]
Orders[order_id]         →  CustomerFeedback[order_id]
OrderItems[order_id]     →  Orders[order_id]
OrderItems[product_id]  →  Products[product_id]
```

That's it. Power BI sets each link to **Many-to-One** automatically — leave it as is.

---

## STEP 3 — Create the measures (5 minutes)

1. Click **Home → New measure** for each one below
2. Paste the formula, press Enter

```dax
Total Revenue = SUM(Orders[order_total])

Total Orders = COUNTROWS(Orders)

Avg Order Value = AVERAGE(Orders[order_total])

On-Time % =
DIVIDE(
    CALCULATE(COUNTROWS(DeliveryPerformance),
        DeliveryPerformance[delivery_status] = "On Time"),
    COUNTROWS(DeliveryPerformance), 0) * 100

Total Ad Spend = SUM(MarketingPerformance[spend])

Marketing Revenue = SUM(MarketingPerformance[revenue_generated])

ROAS = DIVIDE([Marketing Revenue], [Total Ad Spend], 0)

Category Revenue = SUMX(OrderItems, OrderItems[quantity] * OrderItems[unit_price])

Units Sold = SUM(OrderItems[quantity])
```

---

## STEP 4 — Build Page 1: Sales Overview (10 minutes)

1. Click the **+** at the bottom to create a new page
2. Double-click the page name, rename it to **Sales Overview**

**A. Five KPI cards across the top**

For each: click **Visualizations → Card** (the icon that looks like a number), then drag the field/measure into the **Field** box:

| Card | Field |
|---|---|
| 1 | Total Revenue |
| 2 | Total Orders |
| 3 | Avg Order Value |
| 4 | Total Customers (drag Customers[customer_id], it counts) |
| 5 | Avg Rating (drag CustomerFeedback[rating], set to Average in the dropdown on the field) |

**B. Monthly revenue line chart**

1. Visualizations → **Line chart**
2. X-axis: **Orders[order_date]** (Power BI auto-groups by month)
3. Y-axis: **Total Revenue** measure
4. Title it "Monthly Revenue"

**C. Revenue by category bar chart**

1. Visualizations → **Clustered bar chart**
2. Y-axis: **Products[category]**
3. X-axis: **Category Revenue**
4. Turn on **Data labels** (Format pane → Data labels → On)
5. Click the chart's **… menu → Sort axis → Category Revenue** (descending)

**D. Orders by hour column chart**

1. Visualizations → **Clustered column chart**
2. X-axis: **Orders[order_date]** → click the dropdown on the field → choose **Hour** (or drag Orders[order_date] and change Date/Time hierarchy to hour)
3. Y-axis: **Total Orders**

**E. Payment method donut**

1. Visualizations → **Donut chart**
2. Legend: **Orders[payment_method]**
3. Values: **Total Orders**

---

## STEP 5 — Build Page 2: Delivery & Marketing (10 minutes)

Click **+** again, rename the page **Delivery & Marketing**.

**A. Three KPI cards across the top**

| Card | Field |
|---|---|
| 1 | On-Time % |
| 2 | Marketing Revenue |
| 3 | ROAS |

**B. Delivery status donut**

1. Visualizations → **Donut chart**
2. Legend: **DeliveryPerformance[delivery_status]**
3. Values: count of **DeliveryPerformance[order_id]**

**C. Delay reasons bar chart**

1. Visualizations → **Clustered bar chart**
2. Y-axis: **DeliveryPerformance[reasons_if_delayed]**
3. X-axis: count of **DeliveryPerformance[order_id]**
4. Add a **Visual filter**: drag **DeliveryPerformance[delivery_status]** to the Filters pane, keep only **Delayed / Slightly Delayed / Significantly Delayed** (exclude blanks)

**D. ROAS by campaign bar chart**

1. Visualizations → **Clustered bar chart**
2. Y-axis: **MarketingPerformance[campaign_name]**
3. X-axis: **ROAS**
4. Sort by ROAS descending
5. Format the visual: X-axis → set **Min = 0** so the scale is honest

**E. Spend vs revenue scatter chart**

1. Visualizations → **Scatter chart**
2. X-axis: **Total Ad Spend**
3. Y-axis: **Marketing Revenue**
4. Legend: **MarketingPerformance[channel]**
5. Size: sum of **MarketingPerformance[conversions]**

**F. Slicers (so the pages are interactive)**

Add on both pages: click **Visualizations → Slicer**
- **Orders[order_date]** (between/dropdown style)
- **Customers[customer_segment]**
- **Orders[payment_method]**

Now clicking a slicer filters every chart on the page.

---

## STEP 6 — Make it look good (3 minutes)

1. Select all cards → Format → set **Background** to light grey, add a subtle border
2. Click a blank area → **Format page → Background → #F5F5F5**
3. Insert → Text box → type a page title at the top, font size 24, bold
4. View → **Page size → 1280 x 720** (fits most screens)
5. Use green (#4CAF50) for positive numbers, red (#F44336) for negative ones

---

## STEP 7 — Save and share (1 minute)

1. **File → Save As** → `Blinkit_Dashboard.pbix`
2. To publish online: **Home → Publish** → choose your workspace
3. In Power BI Service, click **Share** to send the link

---

## Numbers to expect (sanity check)

| Metric | Value |
|---|---|
| Total Revenue | ~₹1.1 Crore |
| Total Orders | 5,000 |
| On-Time % | 69.4% |
| ROAS | 1.97x |
| Top delay reason | Traffic |
| Top category | Dairy & Breakfast |

If your cards show these numbers, everything loaded correctly.
