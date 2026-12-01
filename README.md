# 🛒 Blinkit Data Analysis Project

End-to-end data analysis project built on Blinkit (quick-commerce) data.
Demonstrates skills across **Python (Jupyter Notebook)**, **SQL**, and **Power BI**.

---

## 📁 Project Structure

```
├── data/                              Raw CSV datasets (7 files)
│
├── Blinkit_Analysis.ipynb             All-in-one Jupyter notebook:
│                                      data loading, key numbers, charts,
│                                      and Power BI export
│
├── sql/
│   ├── schema.sql                     Full DB schema with indexes
│   ├── 01_sales_queries.sql           10 sales & revenue queries
│   ├── 02_customer_queries.sql        8 customer behaviour queries
│   ├── 03_delivery_queries.sql        7 delivery KPI queries
│   └── 04_marketing_queries.sql       7 marketing performance queries
│
├── powerbi/
│   ├── POWERBI_DASHBOARD_GUIDE.md     5-page dashboard build guide + DAX
│   └── *.csv                          8 clean tables exported by the notebook
│
└── README.md
```

---

## 📊 Datasets

| File | Rows | Description |
|---|---|---|
| blinkit_customers.csv | 2,500 | Customer profiles, segments, order history |
| blinkit_orders.csv | 5,000 | Orders with delivery status & payment method |
| blinkit_order_items.csv | 5,000 | Product line items per order |
| blinkit_products.csv | 268 | Product catalog — price, margin, shelf life |
| blinkit_delivery_performance.csv | 5,000 | Delivery partner times, distances, reasons |
| blinkit_marketing_performance.csv | 5,400 | Campaign impressions, clicks, spend, revenue |
| blinkit_customer_feedback.csv | 5,000 | Ratings, sentiment, feedback categories |

---

## 📈 Key Findings

| Metric | Value |
|---|---|
| Total Revenue | ₹1.1 Crore |
| Avg Order Value | ₹2,202 |
| On-Time Delivery | 69.4% (target: 90%) |
| #1 Delay Reason | Traffic |
| Avg Customer Rating | 3.34 / 5 |
| Overall Marketing ROAS | 1.97x |
| Best Marketing Channel | Email |
| Top Revenue Category | Dairy & Breakfast |
| RFM Champions | 423 customers |

---

## 🚀 How to Run

### Jupyter Notebook

```bash
pip install pandas matplotlib notebook
jupyter notebook Blinkit_Analysis.ipynb
```

Run the cells top to bottom. The notebook:
1. Loads all 7 CSVs
2. Prints the key numbers (revenue, on-time %, ROAS, rating)
3. Shows charts inline (sales, customers, RFM, delivery, marketing)
4. Exports 8 clean CSV tables to `powerbi/` for Power BI

### SQL
1. Create a database in PostgreSQL / MySQL / SQLite
2. Run `sql/schema.sql` to create all tables
3. Import the CSV files into each table
4. Run query files 01–04

### Power BI
1. Open Power BI Desktop
2. Get Data → CSV → load all 8 files from `powerbi/`
3. Follow `powerbi/POWERBI_DASHBOARD_GUIDE.md` step-by-step
4. Create relationships, add DAX measures, build the 5 report pages
