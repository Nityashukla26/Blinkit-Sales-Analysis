"""
Blinkit Data Analysis - 09: Interactive HTML Dashboard
=======================================================
Generates a single self-contained HTML file using Plotly.
Open outputs/Blinkit_Dashboard.html in any browser — no server needed.

Pages / sections:
  1. Executive KPIs
  2. Sales & Revenue
  3. Customer Insights
  4. Delivery Performance
  5. Marketing ROI
  6. Inventory Health
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json, os

OUTPUT_PATH = "outputs/Blinkit_Dashboard.html"
os.makedirs("outputs", exist_ok=True)

print("=" * 55)
print("  BLINKIT — BUILDING HTML DASHBOARD")
print("=" * 55)

# ──────────────────────────────────────────────────────────────────
# 1. Load data
# ──────────────────────────────────────────────────────────────────
customers   = pd.read_csv("data/blinkit_customers.csv",          parse_dates=["registration_date"])
orders      = pd.read_csv("data/blinkit_orders.csv",             parse_dates=["order_date"])
order_items = pd.read_csv("data/blinkit_order_items.csv")
products    = pd.read_csv("data/blinkit_products.csv")
delivery    = pd.read_csv("data/blinkit_delivery_performance.csv")
marketing   = pd.read_csv("data/blinkit_marketing_performance.csv", parse_dates=["date"])
feedback    = pd.read_csv("data/blinkit_customer_feedback.csv",  parse_dates=["feedback_date"])
inventory   = pd.read_csv("data/blinkit_inventory.csv")

print("  Data loaded.")

# ──────────────────────────────────────────────────────────────────
# 2. Pre-compute all aggregations
# ──────────────────────────────────────────────────────────────────

# --- KPIs ---
total_revenue   = orders["order_total"].sum()
total_orders    = len(orders)
avg_order_val   = orders["order_total"].mean()
on_time_pct     = (delivery["delivery_status"] == "On Time").mean() * 100
avg_rating      = feedback["rating"].mean()
overall_roas    = marketing["revenue_generated"].sum() / marketing["spend"].sum()
total_customers = len(customers)
total_products  = len(products)

# --- Monthly ---
orders["month_year"] = orders["order_date"].dt.to_period("M").astype(str)
monthly = (orders.groupby("month_year")
           .agg(order_count=("order_id","count"), revenue=("order_total","sum"))
           .reset_index())

# --- Category revenue ---
items = order_items.merge(products[["product_id","category","margin_percentage"]], on="product_id", how="left")
items["line_total"] = items["quantity"] * items["unit_price"]
cat_rev = (items.groupby("category")["line_total"].sum()
           .sort_values(ascending=True).reset_index()
           .rename(columns={"line_total":"revenue"}))

# --- Top 10 products ---
top_prod = (items.groupby("product_id")
            .agg(revenue=("line_total","sum"), units=("quantity","sum"))
            .reset_index()
            .merge(products[["product_id","product_name","category"]], on="product_id")
            .sort_values("revenue", ascending=False).head(10))

# --- Payment method ---
pay = (orders.groupby("payment_method")
       .agg(count=("order_id","count"), revenue=("order_total","sum"))
       .reset_index())

# --- Hourly orders ---
orders["hour"] = orders["order_date"].dt.hour
hourly = orders.groupby("hour").agg(count=("order_id","count"), avg_val=("order_total","mean")).reset_index()

# --- Day of week ---
day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
orders["dow"] = orders["order_date"].dt.day_name()
dow = (orders.groupby("dow")["order_total"]
       .agg(["count","sum"]).reindex(day_order).reset_index()
       .rename(columns={"dow":"day","count":"orders","sum":"revenue"}))

# --- Customer segments ---
seg = (customers.groupby("customer_segment")
       .agg(count=("customer_id","count"), avg_orders=("total_orders","mean"),
            avg_val=("avg_order_value","mean")).reset_index()
       .sort_values("count", ascending=False))

# --- Customer growth ---
customers["reg_month"] = customers["registration_date"].dt.to_period("M").astype(str)
cust_growth = customers.groupby("reg_month").size().reset_index(name="new_customers")
cust_growth["cumulative"] = cust_growth["new_customers"].cumsum()

# --- Feedback sentiment ---
sent = feedback.groupby("sentiment").agg(count=("rating","count"), avg=("rating","mean")).reset_index()
sent_cat = (feedback.groupby(["feedback_category","sentiment"]).size()
            .unstack(fill_value=0).reset_index())

# --- RFM ---
snapshot = orders["order_date"].max()
rfm_raw = orders.groupby("customer_id").agg(
    last_order=("order_date","max"), frequency=("order_id","count"), monetary=("order_total","sum")
).reset_index()
rfm_raw["recency"] = (snapshot - rfm_raw["last_order"]).dt.days
rfm_raw["R"] = pd.qcut(rfm_raw["recency"], q=5, labels=[5,4,3,2,1], duplicates="drop").astype(int)
rfm_raw["F"] = pd.qcut(rfm_raw["frequency"].rank(method="first"), q=5, labels=[1,2,3,4,5]).astype(int)
rfm_raw["M"] = pd.qcut(rfm_raw["monetary"].rank(method="first"),  q=5, labels=[1,2,3,4,5]).astype(int)
rfm_raw["score"] = rfm_raw["R"] + rfm_raw["F"] + rfm_raw["M"]
def rfm_seg(s):
    if s >= 13: return "Champions"
    if s >= 10: return "Loyal"
    if s >= 7:  return "Potential"
    if s >= 5:  return "At Risk"
    return "Lost"
rfm_raw["segment"] = rfm_raw["score"].apply(rfm_seg)
rfm_dist = rfm_raw["segment"].value_counts().reset_index()
rfm_dist.columns = ["segment","count"]

# --- Delivery ---
del_status = delivery["delivery_status"].value_counts().reset_index()
del_status.columns = ["status","count"]
delivery["dist_bucket"] = pd.cut(delivery["distance_km"],
    bins=[0,1,2,3,5,100], labels=["<1 km","1-2 km","2-3 km","3-5 km","5+ km"])
del_dist = (delivery.groupby("dist_bucket", observed=True)
            .agg(deliveries=("order_id","count"),
                 on_time_pct=("delivery_status", lambda x: (x=="On Time").mean()*100),
                 avg_delay=("delivery_time_minutes","mean"))
            .reset_index())
reasons = (delivery[delivery["reasons_if_delayed"].notna() & (delivery["reasons_if_delayed"]!="")]
           ["reasons_if_delayed"].value_counts().head(8).reset_index())
reasons.columns = ["reason","count"]

orders["month_year2"] = orders["order_date"].dt.to_period("M").astype(str)
del_monthly = (delivery.merge(
    orders[["order_id","month_year2"]], on="order_id", how="left")
    .groupby("month_year2")
    .agg(on_time_pct=("delivery_status", lambda x: (x=="On Time").mean()*100))
    .reset_index())

# --- Marketing ---
marketing["roas"]      = marketing["revenue_generated"] / marketing["spend"]
marketing["ctr"]       = marketing["clicks"] / marketing["impressions"] * 100
marketing["conv_rate"] = marketing["conversions"] / marketing["clicks"] * 100
marketing["profit"]    = marketing["revenue_generated"] - marketing["spend"]
camp = (marketing.groupby("campaign_name")
        .agg(spend=("spend","sum"), revenue=("revenue_generated","sum"),
             roas=("roas","mean"), ctr=("ctr","mean"), conversions=("conversions","sum"))
        .round(2).sort_values("roas").reset_index())
channel = (marketing.groupby("channel")
           .agg(spend=("spend","sum"), revenue=("revenue_generated","sum"),
                ctr=("ctr","mean"), conv=("conv_rate","mean"), conversions=("conversions","sum"))
           .assign(roas=lambda d: d["revenue"]/d["spend"]).round(2).reset_index())
roas_heat = (marketing.groupby(["target_audience","channel"])["roas"]
             .mean().unstack(fill_value=0).round(2))
aud = (marketing.groupby("target_audience")
       .agg(spend=("spend","sum"), revenue=("revenue_generated","sum"),
            roas=("roas","mean"), ctr=("ctr","mean")).round(2).reset_index()
       .sort_values("roas", ascending=False))

# --- Inventory ---
total_received = inventory["stock_received"].sum()
total_damaged  = inventory["damaged_stock"].sum()
inv_prod = (inventory.groupby("product_id")
            .agg(received=("stock_received","sum"), damaged=("damaged_stock","sum"))
            .assign(rate=lambda d: d["damaged"]/d["received"].replace(0,1)*100)
            .reset_index()
            .merge(products[["product_id","product_name","category"]], on="product_id", how="left")
            .sort_values("damaged", ascending=False).head(10))

print("  Aggregations done.")

# ──────────────────────────────────────────────────────────────────
# 3. Colour palette
# ──────────────────────────────────────────────────────────────────
C_GREEN   = "#4CAF50"
C_YELLOW  = "#FFC107"
C_BLUE    = "#2196F3"
C_RED     = "#F44336"
C_ORANGE  = "#FF9800"
C_PURPLE  = "#9C27B0"
C_TEAL    = "#009688"
C_DARK    = "#212121"
C_BG      = "#0F1117"       # dark page background
C_CARD    = "#1E2130"       # card background
C_TEXT    = "#E0E0E0"
C_SUBTEXT = "#9E9E9E"

CHART_LAYOUT = dict(
    paper_bgcolor=C_CARD, plot_bgcolor=C_CARD,
    font=dict(color=C_TEXT, family="Inter, Segoe UI, sans-serif"),
    margin=dict(l=40, r=20, t=45, b=40),
    xaxis=dict(gridcolor="#2A2D3E", zeroline=False),
    yaxis=dict(gridcolor="#2A2D3E", zeroline=False),
)

def apply_layout(fig, title="", h=380):
    fig.update_layout(**CHART_LAYOUT, title=dict(text=title, font=dict(size=14, color=C_TEXT)), height=h)
    return fig

def to_div(fig):
    return fig.to_html(full_html=False, include_plotlyjs=False, config={"displayModeBar": False})

# ──────────────────────────────────────────────────────────────────
# 4. Build every chart
# ──────────────────────────────────────────────────────────────────
print("  Building charts...")

# ── Monthly Revenue + Orders (dual axis) ──────────────────────────
fig_monthly = make_subplots(specs=[[{"secondary_y": True}]])
fig_monthly.add_trace(go.Bar(x=monthly["month_year"], y=monthly["revenue"],
    name="Revenue (₹)", marker_color=C_GREEN, opacity=0.85), secondary_y=False)
fig_monthly.add_trace(go.Scatter(x=monthly["month_year"], y=monthly["order_count"],
    name="Orders", mode="lines+markers", line=dict(color=C_YELLOW, width=2),
    marker=dict(size=5)), secondary_y=True)
fig_monthly.update_layout(**CHART_LAYOUT, title="Monthly Revenue & Order Volume", height=360)
fig_monthly.update_yaxes(title_text="Revenue (₹)", secondary_y=False, gridcolor="#2A2D3E")
fig_monthly.update_yaxes(title_text="Orders", secondary_y=True, gridcolor="#2A2D3E")
fig_monthly.update_xaxes(tickangle=45, gridcolor="#2A2D3E")
div_monthly = to_div(fig_monthly)

# ── Category Revenue ──────────────────────────────────────────────
fig_cat = go.Figure(go.Bar(
    x=cat_rev["revenue"], y=cat_rev["category"],
    orientation="h", marker=dict(color=cat_rev["revenue"],
    colorscale=[[0,"#1B5E20"],[0.5,C_GREEN],[1,"#A5D6A7"]]),
    text=[f"₹{v/1e5:.1f}L" for v in cat_rev["revenue"]], textposition="outside",
    hovertemplate="<b>%{y}</b><br>Revenue: ₹%{x:,.0f}<extra></extra>"))
apply_layout(fig_cat, "Revenue by Product Category")
div_cat = to_div(fig_cat)

# ── Top 10 Products ───────────────────────────────────────────────
fig_prod = go.Figure(go.Bar(
    x=top_prod["revenue"], y=top_prod["product_name"],
    orientation="h", marker_color=C_BLUE,
    text=[f"₹{v/1000:.1f}K" for v in top_prod["revenue"]], textposition="outside",
    hovertemplate="<b>%{y}</b><br>Revenue: ₹%{x:,.0f}<extra></extra>"))
apply_layout(fig_prod, "Top 10 Products by Revenue")
fig_prod.update_layout(yaxis=dict(autorange="reversed", gridcolor="#2A2D3E"))
div_prod = to_div(fig_prod)

# ── Payment Method Donut ──────────────────────────────────────────
fig_pay = go.Figure(go.Pie(
    labels=pay["payment_method"], values=pay["revenue"],
    hole=0.55, marker=dict(colors=[C_GREEN, C_BLUE, C_ORANGE, C_PURPLE]),
    textinfo="label+percent",
    hovertemplate="<b>%{label}</b><br>Revenue: ₹%{value:,.0f}<br>Share: %{percent}<extra></extra>"))
apply_layout(fig_pay, "Revenue by Payment Method", h=340)
fig_pay.update_layout(showlegend=False)
div_pay = to_div(fig_pay)

# ── Hourly Orders ─────────────────────────────────────────────────
fig_hourly = make_subplots(specs=[[{"secondary_y": True}]])
fig_hourly.add_trace(go.Bar(x=hourly["hour"], y=hourly["count"],
    name="Orders", marker_color=C_ORANGE, opacity=0.8), secondary_y=False)
fig_hourly.add_trace(go.Scatter(x=hourly["hour"], y=hourly["avg_val"],
    name="Avg Order Value", mode="lines+markers", line=dict(color=C_BLUE, width=2),
    marker=dict(size=5)), secondary_y=True)
fig_hourly.update_layout(**CHART_LAYOUT, title="Orders & Avg Value by Hour", height=340)
fig_hourly.update_xaxes(tickvals=list(range(0,24)), gridcolor="#2A2D3E")
fig_hourly.update_yaxes(title_text="Orders", secondary_y=False, gridcolor="#2A2D3E")
fig_hourly.update_yaxes(title_text="Avg Order (₹)", secondary_y=True, gridcolor="#2A2D3E")
div_hourly = to_div(fig_hourly)

# ── Day of Week ───────────────────────────────────────────────────
fig_dow = go.Figure(go.Bar(
    x=dow["day"], y=dow["revenue"],
    marker=dict(color=dow["revenue"], colorscale="Greens"),
    text=[f"₹{v/1e5:.1f}L" for v in dow["revenue"]], textposition="outside",
    hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:,.0f}<extra></extra>"))
apply_layout(fig_dow, "Revenue by Day of Week", h=340)
div_dow = to_div(fig_dow)

# ── Customer Segments Bar ─────────────────────────────────────────
seg_colors = {"Premium": C_GREEN, "Regular": C_BLUE, "New": C_ORANGE, "Inactive": C_RED}
fig_seg = go.Figure(go.Bar(
    x=seg["customer_segment"], y=seg["count"],
    marker_color=[seg_colors.get(s, C_TEAL) for s in seg["customer_segment"]],
    text=seg["count"], textposition="outside",
    hovertemplate="<b>%{x}</b><br>Customers: %{y:,}<extra></extra>"))
apply_layout(fig_seg, "Customers by Segment", h=320)
div_seg = to_div(fig_seg)

# ── Customer Growth ───────────────────────────────────────────────
fig_growth = make_subplots(specs=[[{"secondary_y": True}]])
fig_growth.add_trace(go.Bar(x=cust_growth["reg_month"], y=cust_growth["new_customers"],
    name="New Customers", marker_color=C_BLUE, opacity=0.7), secondary_y=False)
fig_growth.add_trace(go.Scatter(x=cust_growth["reg_month"], y=cust_growth["cumulative"],
    name="Cumulative", mode="lines+markers", line=dict(color=C_GREEN, width=2),
    marker=dict(size=4)), secondary_y=True)
fig_growth.update_layout(**CHART_LAYOUT, title="Customer Registration Growth", height=340)
fig_growth.update_xaxes(tickangle=45, gridcolor="#2A2D3E")
fig_growth.update_yaxes(title_text="New Customers", secondary_y=False, gridcolor="#2A2D3E")
fig_growth.update_yaxes(title_text="Total Customers", secondary_y=True, gridcolor="#2A2D3E")
div_growth = to_div(fig_growth)

# ── RFM Segments ─────────────────────────────────────────────────
rfm_colors = {"Champions":"#4CAF50","Loyal":"#8BC34A","Potential":"#FFC107","At Risk":"#FF5722","Lost":"#F44336"}
fig_rfm = go.Figure(go.Bar(
    x=rfm_dist["segment"], y=rfm_dist["count"],
    marker_color=[rfm_colors.get(s, C_BLUE) for s in rfm_dist["segment"]],
    text=rfm_dist["count"], textposition="outside",
    hovertemplate="<b>%{x}</b><br>Customers: %{y:,}<extra></extra>"))
apply_layout(fig_rfm, "RFM Customer Segmentation", h=320)
div_rfm = to_div(fig_rfm)

# ── Sentiment Donut ───────────────────────────────────────────────
fig_sent = go.Figure(go.Pie(
    labels=sent["sentiment"], values=sent["count"],
    hole=0.55,
    marker=dict(colors=[C_RED if s=="Negative" else C_YELLOW if s=="Neutral" else C_GREEN
                        for s in sent["sentiment"]]),
    textinfo="label+percent",
    hovertemplate="<b>%{label}</b><br>Count: %{value:,}<extra></extra>"))
apply_layout(fig_sent, "Feedback Sentiment Split", h=320)
fig_sent.update_layout(showlegend=False)
div_sent = to_div(fig_sent)

# ── Feedback by Category ─────────────────────────────────────────
cats_list = sent_cat["feedback_category"].tolist()
fig_fbcat = go.Figure()
for sentiment, color in [("Positive", C_GREEN), ("Neutral", C_YELLOW), ("Negative", C_RED)]:
    if sentiment in sent_cat.columns:
        fig_fbcat.add_trace(go.Bar(
            name=sentiment, x=sent_cat["feedback_category"], y=sent_cat[sentiment],
            marker_color=color,
            hovertemplate=f"<b>%{{x}}</b><br>{sentiment}: %{{y:,}}<extra></extra>"))
fig_fbcat.update_layout(**CHART_LAYOUT, barmode="group",
    title="Feedback by Category & Sentiment", height=320,
    legend=dict(orientation="h", y=1.1, bgcolor="rgba(0,0,0,0)"))
div_fbcat = to_div(fig_fbcat)

# ── Delivery Status Donut ─────────────────────────────────────────
fig_del = go.Figure(go.Pie(
    labels=del_status["status"], values=del_status["count"],
    hole=0.6,
    marker=dict(colors=[C_GREEN if s=="On Time" else C_RED for s in del_status["status"]]),
    textinfo="label+percent",
    hovertemplate="<b>%{label}</b><br>Count: %{value:,}<extra></extra>"))
apply_layout(fig_del, "Delivery Status", h=320)
fig_del.update_layout(showlegend=False)
fig_del.add_annotation(text=f"<b>{on_time_pct:.1f}%</b><br>On Time",
    x=0.5, y=0.5, showarrow=False, font=dict(size=16, color=C_GREEN), align="center")
div_del = to_div(fig_del)

# ── Monthly On-Time % ─────────────────────────────────────────────
fig_del_monthly = go.Figure()
fig_del_monthly.add_trace(go.Scatter(
    x=del_monthly["month_year2"], y=del_monthly["on_time_pct"],
    mode="lines+markers", fill="tozeroy",
    line=dict(color=C_GREEN, width=2), marker=dict(size=5, color=C_GREEN),
    fillcolor="rgba(76,175,80,0.15)",
    hovertemplate="<b>%{x}</b><br>On-Time: %{y:.1f}%<extra></extra>"))
fig_del_monthly.add_hline(y=90, line_dash="dash", line_color=C_RED,
    annotation_text="Target 90%", annotation_position="right")
apply_layout(fig_del_monthly, "Monthly On-Time Delivery %", h=320)
fig_del_monthly.update_xaxes(tickangle=45, gridcolor="#2A2D3E")
div_del_monthly = to_div(fig_del_monthly)

# ── Delivery by Distance ──────────────────────────────────────────
fig_dist = make_subplots(specs=[[{"secondary_y": True}]])
fig_dist.add_trace(go.Bar(x=del_dist["dist_bucket"].astype(str), y=del_dist["deliveries"],
    name="Deliveries", marker_color=C_BLUE, opacity=0.75), secondary_y=False)
fig_dist.add_trace(go.Scatter(x=del_dist["dist_bucket"].astype(str), y=del_dist["on_time_pct"],
    name="On-Time %", mode="lines+markers", line=dict(color=C_GREEN, width=2),
    marker=dict(size=7)), secondary_y=True)
fig_dist.update_layout(**CHART_LAYOUT, title="Deliveries & On-Time % by Distance", height=320)
fig_dist.update_yaxes(title_text="Deliveries", secondary_y=False, gridcolor="#2A2D3E")
fig_dist.update_yaxes(title_text="On-Time %", secondary_y=True, gridcolor="#2A2D3E")
div_dist = to_div(fig_dist)

# ── Delay Reasons ─────────────────────────────────────────────────
fig_reasons = go.Figure(go.Bar(
    x=reasons["count"], y=reasons["reason"], orientation="h",
    marker_color=C_ORANGE,
    text=reasons["count"], textposition="outside",
    hovertemplate="<b>%{y}</b><br>Count: %{x:,}<extra></extra>"))
apply_layout(fig_reasons, "Top Delay Reasons", h=300)
fig_reasons.update_layout(yaxis=dict(autorange="reversed", gridcolor="#2A2D3E"))
div_reasons = to_div(fig_reasons)

# ── ROAS by Campaign ──────────────────────────────────────────────
roas_colors = [C_GREEN if r >= 3 else C_YELLOW if r >= 1 else C_RED for r in camp["roas"]]
fig_roas = go.Figure(go.Bar(
    x=camp["roas"], y=camp["campaign_name"], orientation="h",
    marker_color=roas_colors,
    text=[f"{r:.2f}x" for r in camp["roas"]], textposition="outside",
    hovertemplate="<b>%{y}</b><br>ROAS: %{x:.2f}x<extra></extra>"))
apply_layout(fig_roas, "ROAS by Campaign", h=380)
fig_roas.add_vline(x=1, line_dash="dash", line_color=C_RED, annotation_text="Break-even")
fig_roas.add_vline(x=3, line_dash="dash", line_color=C_GREEN, annotation_text="Good ROAS")
div_roas = to_div(fig_roas)

# ── Channel Performance ───────────────────────────────────────────
fig_ch = make_subplots(rows=1, cols=3,
    subplot_titles=["ROAS by Channel","CTR % by Channel","Conversions by Channel"])
ch_colors = [C_GREEN, C_BLUE, C_ORANGE, C_PURPLE]
fig_ch.add_trace(go.Bar(x=channel["channel"], y=channel["roas"],
    marker_color=ch_colors, showlegend=False,
    text=[f"{r:.2f}x" for r in channel["roas"]], textposition="outside"), row=1, col=1)
fig_ch.add_trace(go.Bar(x=channel["channel"], y=channel["ctr"],
    marker_color=ch_colors, showlegend=False,
    text=[f"{r:.1f}%" for r in channel["ctr"]], textposition="outside"), row=1, col=2)
fig_ch.add_trace(go.Bar(x=channel["channel"], y=channel["conversions"],
    marker_color=ch_colors, showlegend=False,
    text=channel["conversions"].astype(int), textposition="outside"), row=1, col=3)
fig_ch.update_layout(**CHART_LAYOUT, title="Marketing Channel Performance", height=360,
    annotations=[dict(text=t, font=dict(color=C_SUBTEXT, size=12))
                 for t in ["ROAS by Channel","CTR % by Channel","Conversions by Channel"]])
div_ch = to_div(fig_ch)

# ── Spend vs Revenue Scatter ───────────────────────────────────────
fig_scatter = go.Figure()
ch_color_map = {"App": C_GREEN, "Email": C_BLUE, "SMS": C_ORANGE, "Social Media": C_PURPLE}
for _, row in channel.iterrows():
    fig_scatter.add_trace(go.Scatter(
        x=[row["spend"]], y=[row["revenue"]], mode="markers+text",
        name=row["channel"], text=[row["channel"]], textposition="top center",
        marker=dict(size=max(15, row["conversions"]//5000),
                    color=ch_color_map.get(row["channel"], C_TEAL), opacity=0.85,
                    line=dict(width=2, color="white")),
        hovertemplate=f"<b>{row['channel']}</b><br>Spend: ₹%{{x:,.0f}}<br>Revenue: ₹%{{y:,.0f}}<br>ROAS: {row['roas']:.2f}x<extra></extra>"))
max_val = max(channel["spend"].max(), channel["revenue"].max()) * 1.1
fig_scatter.add_trace(go.Scatter(x=[0, max_val], y=[0, max_val],
    mode="lines", name="Break-even", line=dict(dash="dash", color=C_RED, width=1.5)))
apply_layout(fig_scatter, "Ad Spend vs Revenue by Channel (bubble = conversions)", h=360)
fig_scatter.update_xaxes(title_text="Total Spend (₹)", gridcolor="#2A2D3E")
fig_scatter.update_yaxes(title_text="Total Revenue (₹)", gridcolor="#2A2D3E")
div_scatter = to_div(fig_scatter)

# ── ROAS Heatmap ──────────────────────────────────────────────────
fig_heat = go.Figure(go.Heatmap(
    z=roas_heat.values, x=roas_heat.columns.tolist(), y=roas_heat.index.tolist(),
    colorscale=[[0, C_RED],[0.5, C_YELLOW],[1, C_GREEN]],
    text=[[f"{v:.2f}x" for v in row] for row in roas_heat.values],
    texttemplate="%{text}", hovertemplate="Audience: %{y}<br>Channel: %{x}<br>ROAS: %{z:.2f}x<extra></extra>"))
apply_layout(fig_heat, "ROAS Heatmap: Audience × Channel", h=320)
div_heat = to_div(fig_heat)

# ── Audience Performance ──────────────────────────────────────────
fig_aud = go.Figure()
fig_aud.add_trace(go.Bar(name="ROAS", x=aud["target_audience"], y=aud["roas"],
    marker_color=C_GREEN, text=[f"{r:.2f}x" for r in aud["roas"]], textposition="outside"))
fig_aud.add_trace(go.Bar(name="CTR %", x=aud["target_audience"], y=aud["ctr"],
    marker_color=C_BLUE, text=[f"{r:.1f}%" for r in aud["ctr"]], textposition="outside"))
fig_aud.update_layout(**CHART_LAYOUT, barmode="group",
    title="ROAS & CTR % by Target Audience", height=320,
    legend=dict(orientation="h", y=1.1, bgcolor="rgba(0,0,0,0)"))
div_aud = to_div(fig_aud)

# ── Inventory Top Damaged ─────────────────────────────────────────
fig_inv = go.Figure(go.Bar(
    x=inv_prod["damaged"], y=inv_prod["product_name"], orientation="h",
    marker=dict(color=inv_prod["rate"], colorscale="Reds"),
    text=[f"{r:.0f}%" for r in inv_prod["rate"]], textposition="outside",
    hovertemplate="<b>%{y}</b><br>Damaged: %{x:,}<br>Damage Rate: %{text}<extra></extra>"))
apply_layout(fig_inv, "Top 10 Products by Damaged Stock (colour = damage rate %)", h=360)
fig_inv.update_layout(yaxis=dict(autorange="reversed", gridcolor="#2A2D3E"))
div_inv = to_div(fig_inv)

print("  Charts built.")

# ──────────────────────────────────────────────────────────────────
# 5. Helper: KPI card HTML
# ──────────────────────────────────────────────────────────────────
def kpi_card(title, value, subtitle="", color=C_GREEN, icon=""):
    return f"""
    <div class="kpi-card">
      <div class="kpi-icon">{icon}</div>
      <div class="kpi-value" style="color:{color}">{value}</div>
      <div class="kpi-title">{title}</div>
      {"<div class='kpi-sub'>"+subtitle+"</div>" if subtitle else ""}
    </div>"""

# ──────────────────────────────────────────────────────────────────
# 6. Assemble full HTML
# ──────────────────────────────────────────────────────────────────
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Blinkit Data Analysis Dashboard</title>
<script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    background: {C_BG};
    color: {C_TEXT};
    font-family: 'Inter', 'Segoe UI', sans-serif;
    font-size: 14px;
    line-height: 1.5;
  }}

  /* ── Top nav bar ── */
  .topbar {{
    background: linear-gradient(90deg, #0F9D58 0%, #137333 100%);
    padding: 0 32px;
    height: 58px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top: 0;
    z-index: 100;
    box-shadow: 0 2px 12px rgba(0,0,0,0.5);
  }}
  .topbar-title {{
    font-size: 20px;
    font-weight: 700;
    color: #fff;
    letter-spacing: 0.5px;
  }}
  .topbar-sub {{
    font-size: 12px;
    color: rgba(255,255,255,0.75);
    margin-top: 2px;
  }}
  .topbar-badge {{
    background: rgba(255,255,255,0.2);
    color: #fff;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
  }}

  /* ── Tab nav ── */
  .tabs {{
    background: {C_CARD};
    display: flex;
    gap: 4px;
    padding: 10px 24px 0;
    border-bottom: 2px solid #2A2D3E;
    position: sticky;
    top: 58px;
    z-index: 99;
  }}
  .tab-btn {{
    padding: 10px 20px;
    border: none;
    background: transparent;
    color: {C_SUBTEXT};
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    border-bottom: 3px solid transparent;
    transition: all 0.2s;
    border-radius: 4px 4px 0 0;
    font-family: inherit;
  }}
  .tab-btn:hover  {{ color: {C_TEXT}; background: rgba(255,255,255,0.05); }}
  .tab-btn.active {{ color: {C_GREEN}; border-bottom-color: {C_GREEN}; background: rgba(76,175,80,0.08); }}

  /* ── Page sections ── */
  .page {{ display: none; padding: 24px; }}
  .page.active {{ display: block; }}

  /* ── Section headings ── */
  .section-title {{
    font-size: 11px;
    font-weight: 600;
    color: {C_SUBTEXT};
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-bottom: 14px;
    margin-top: 28px;
    padding-left: 4px;
    border-left: 3px solid {C_GREEN};
    padding-left: 10px;
  }}
  .section-title:first-child {{ margin-top: 0; }}

  /* ── KPI cards ── */
  .kpi-row {{
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
    margin-bottom: 28px;
  }}
  .kpi-card {{
    background: {C_CARD};
    border: 1px solid #2A2D3E;
    border-radius: 12px;
    padding: 20px 22px;
    flex: 1;
    min-width: 150px;
    transition: transform 0.2s, box-shadow 0.2s;
  }}
  .kpi-card:hover {{
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(0,0,0,0.4);
    border-color: {C_GREEN};
  }}
  .kpi-icon  {{ font-size: 22px; margin-bottom: 8px; }}
  .kpi-value {{ font-size: 26px; font-weight: 700; margin-bottom: 4px; }}
  .kpi-title {{ font-size: 12px; color: {C_SUBTEXT}; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px; }}
  .kpi-sub   {{ font-size: 11px; color: {C_SUBTEXT}; margin-top: 4px; }}

  /* ── Chart cards ── */
  .chart-card {{
    background: {C_CARD};
    border: 1px solid #2A2D3E;
    border-radius: 12px;
    padding: 6px 8px 4px;
    transition: box-shadow 0.2s;
  }}
  .chart-card:hover {{ box-shadow: 0 4px 20px rgba(0,0,0,0.3); }}

  /* ── Grid layouts ── */
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }}
  .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; margin-bottom: 16px; }}
  .grid-1-2 {{ display: grid; grid-template-columns: 1fr 2fr; gap: 16px; margin-bottom: 16px; }}
  .grid-2-1 {{ display: grid; grid-template-columns: 2fr 1fr; gap: 16px; margin-bottom: 16px; }}
  .full {{ margin-bottom: 16px; }}

  /* ── Insight box ── */
  .insight-row {{ display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 16px; }}
  .insight {{
    background: linear-gradient(135deg, rgba(76,175,80,0.12), rgba(76,175,80,0.04));
    border: 1px solid rgba(76,175,80,0.25);
    border-radius: 10px;
    padding: 12px 16px;
    flex: 1;
    min-width: 180px;
  }}
  .insight b {{ color: {C_GREEN}; font-size: 15px; }}
  .insight span {{ font-size: 12px; color: {C_SUBTEXT}; display: block; margin-top: 2px; }}

  /* ── Footer ── */
  .footer {{
    text-align: center;
    padding: 20px;
    font-size: 12px;
    color: {C_SUBTEXT};
    border-top: 1px solid #2A2D3E;
    margin-top: 32px;
  }}

  @media (max-width: 900px) {{
    .grid-2, .grid-3, .grid-1-2, .grid-2-1 {{ grid-template-columns: 1fr; }}
    .kpi-card {{ min-width: 140px; }}
  }}
</style>
</head>
<body>

<!-- ── Top Bar ── -->
<div class="topbar">
  <div>
    <div class="topbar-title">🛒 Blinkit Data Analysis Dashboard</div>
    <div class="topbar-sub">Quick-Commerce Analytics · 2023–2024</div>
  </div>
  <div class="topbar-badge">5,000 Orders · 2,500 Customers · 268 Products</div>
</div>

<!-- ── Tab Navigation ── -->
<div class="tabs">
  <button class="tab-btn active" onclick="showTab('overview')">📊 Overview</button>
  <button class="tab-btn" onclick="showTab('sales')">💰 Sales</button>
  <button class="tab-btn" onclick="showTab('customers')">👥 Customers</button>
  <button class="tab-btn" onclick="showTab('delivery')">🚚 Delivery</button>
  <button class="tab-btn" onclick="showTab('marketing')">📣 Marketing</button>
  <button class="tab-btn" onclick="showTab('inventory')">📦 Inventory</button>
</div>

<!-- ══════════════════════════════════════════════════════
     PAGE 1 — EXECUTIVE OVERVIEW
════════════════════════════════════════════════════════ -->
<div id="page-overview" class="page active">

  <div class="section-title">Key Performance Indicators</div>
  <div class="kpi-row">
    {kpi_card("Total Revenue",   f"₹{total_revenue/1e7:.2f} Cr", f"₹{avg_order_val:,.0f} avg order", C_GREEN, "💰")}
    {kpi_card("Total Orders",    f"{total_orders:,}", "Across all stores", C_BLUE, "🧾")}
    {kpi_card("Total Customers", f"{total_customers:,}", f"{len(customers[customers['customer_segment']=='Premium'])} Premium", C_ORANGE, "👥")}
    {kpi_card("On-Time Delivery",f"{on_time_pct:.1f}%", "Target: 90%", C_RED if on_time_pct < 80 else C_GREEN, "🚚")}
    {kpi_card("Avg Rating",      f"{avg_rating:.2f}/5", f"{feedback['rating'].value_counts().idxmax()}⭐ most common", C_YELLOW, "⭐")}
    {kpi_card("Overall ROAS",    f"{overall_roas:.2f}x", "₹1 spent → ₹{:.2f} revenue".format(overall_roas), C_TEAL, "📣")}
    {kpi_card("Total Products",  f"{total_products:,}", f"{products['category'].nunique()} categories", C_PURPLE, "📦")}
  </div>

  <div class="insight-row">
    <div class="insight"><b>₹{total_revenue/1e7:.2f} Cr</b><span>Total revenue generated</span></div>
    <div class="insight"><b>8 AM</b><span>Peak ordering hour every day</span></div>
    <div class="insight"><b>Sunday</b><span>Highest revenue day of week</span></div>
    <div class="insight"><b>Traffic</b><span>#1 cause of delivery delays</span></div>
    <div class="insight"><b>Email</b><span>Best ROAS marketing channel</span></div>
    <div class="insight"><b>54.4%</b><span>Inventory damage rate — needs action</span></div>
  </div>

  <div class="section-title">Revenue & Order Trend</div>
  <div class="full"><div class="chart-card">{div_monthly}</div></div>

  <div class="grid-2">
    <div class="chart-card">{div_cat}</div>
    <div class="chart-card">{div_pay}</div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════
     PAGE 2 — SALES & REVENUE
════════════════════════════════════════════════════════ -->
<div id="page-sales" class="page">

  <div class="section-title">Sales KPIs</div>
  <div class="kpi-row">
    {kpi_card("Total Revenue",  f"₹{total_revenue:,.0f}", f"₹{avg_order_val:,.0f} avg", C_GREEN, "💰")}
    {kpi_card("Total Orders",   f"{total_orders:,}", "5,000 transactions", C_BLUE, "🧾")}
    {kpi_card("Min Order",      f"₹{orders['order_total'].min():,.0f}", "", C_SUBTEXT, "⬇️")}
    {kpi_card("Max Order",      f"₹{orders['order_total'].max():,.0f}", "", C_GREEN, "⬆️")}
    {kpi_card("Peak Hour",      "08:00 AM", "240 orders/hour", C_ORANGE, "⏰")}
    {kpi_card("Best Day",       "Sunday", f"₹{dow[dow['day']=='Sunday']['revenue'].iloc[0]:,.0f}", C_PURPLE, "📅")}
  </div>

  <div class="section-title">Revenue by Category & Top Products</div>
  <div class="grid-2">
    <div class="chart-card">{div_cat}</div>
    <div class="chart-card">{div_prod}</div>
  </div>

  <div class="section-title">Time Analysis</div>
  <div class="grid-2">
    <div class="chart-card">{div_hourly}</div>
    <div class="chart-card">{div_dow}</div>
  </div>

  <div class="section-title">Payment Methods</div>
  <div class="grid-1-2">
    <div class="chart-card">{div_pay}</div>
    <div class="chart-card">{div_monthly}</div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════
     PAGE 3 — CUSTOMER INSIGHTS
════════════════════════════════════════════════════════ -->
<div id="page-customers" class="page">

  <div class="section-title">Customer KPIs</div>
  <div class="kpi-row">
    {kpi_card("Total Customers", f"{total_customers:,}", "2,500 registered", C_BLUE, "👥")}
    {kpi_card("Avg Orders",      f"{customers['total_orders'].mean():.1f}", "per customer", C_GREEN, "🛒")}
    {kpi_card("Avg LTV",         f"₹{(customers['total_orders']*customers['avg_order_value']).mean():,.0f}", "lifetime value", C_ORANGE, "💎")}
    {kpi_card("Avg Rating",      f"{avg_rating:.2f}/5", "across all feedback", C_YELLOW, "⭐")}
    {kpi_card("Champions (RFM)", f"{(rfm_raw['segment']=='Champions').sum():,}", "top loyal customers", C_GREEN, "🏆")}
    {kpi_card("At Risk / Lost",  f"{rfm_raw['segment'].isin(['At Risk','Lost']).sum():,}", "need re-engagement", C_RED, "⚠️")}
  </div>

  <div class="section-title">Customer Segments & Growth</div>
  <div class="grid-2">
    <div class="chart-card">{div_seg}</div>
    <div class="chart-card">{div_growth}</div>
  </div>

  <div class="section-title">RFM Analysis & Feedback</div>
  <div class="grid-2">
    <div class="chart-card">{div_rfm}</div>
    <div class="chart-card">{div_sent}</div>
  </div>

  <div class="section-title">Feedback by Category</div>
  <div class="full"><div class="chart-card">{div_fbcat}</div></div>
</div>

<!-- ══════════════════════════════════════════════════════
     PAGE 4 — DELIVERY PERFORMANCE
════════════════════════════════════════════════════════ -->
<div id="page-delivery" class="page">

  <div class="section-title">Delivery KPIs</div>
  <div class="kpi-row">
    {kpi_card("Total Deliveries",  f"{len(delivery):,}", "", C_BLUE, "🚚")}
    {kpi_card("On-Time %",         f"{on_time_pct:.1f}%", "Target: 90%", C_RED, "✅")}
    {kpi_card("On-Time Count",     f"{(delivery['delivery_status']=='On Time').sum():,}", "out of 5,000", C_GREEN, "🟢")}
    {kpi_card("Avg Delay",         f"{delivery['delivery_time_minutes'].mean():.1f} min", "average delay time", C_ORANGE, "⏱️")}
    {kpi_card("Max Delay",         f"{delivery['delivery_time_minutes'].max():.0f} min", "worst case", C_RED, "🔴")}
    {kpi_card("Avg Distance",      f"{delivery['distance_km'].mean():.2f} km", "per delivery", C_TEAL, "📍")}
  </div>

  <div class="section-title">Status Overview & Monthly Trend</div>
  <div class="grid-2">
    <div class="chart-card">{div_del}</div>
    <div class="chart-card">{div_del_monthly}</div>
  </div>

  <div class="section-title">Distance Analysis & Delay Reasons</div>
  <div class="grid-2">
    <div class="chart-card">{div_dist}</div>
    <div class="chart-card">{div_reasons}</div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════
     PAGE 5 — MARKETING ROI
════════════════════════════════════════════════════════ -->
<div id="page-marketing" class="page">

  <div class="section-title">Marketing KPIs</div>
  <div class="kpi-row">
    {kpi_card("Total Ad Spend",    f"₹{marketing['spend'].sum()/1e7:.2f} Cr", "", C_ORANGE, "💸")}
    {kpi_card("Marketing Revenue", f"₹{marketing['revenue_generated'].sum()/1e7:.2f} Cr", "", C_GREEN, "📈")}
    {kpi_card("Overall ROAS",      f"{overall_roas:.2f}x", "return on ad spend", C_YELLOW, "📣")}
    {kpi_card("Total Conversions", f"{marketing['conversions'].sum():,}", "", C_BLUE, "🎯")}
    {kpi_card("Avg CTR",           f"{marketing['ctr'].mean():.1f}%", "click-through rate", C_TEAL, "👆")}
    {kpi_card("Avg Conv Rate",     f"{marketing['conv_rate'].mean():.1f}%", "clicks → purchases", C_PURPLE, "🔄")}
  </div>

  <div class="section-title">Campaign Performance</div>
  <div class="grid-2">
    <div class="chart-card">{div_roas}</div>
    <div class="chart-card">{div_scatter}</div>
  </div>

  <div class="section-title">Channel & Audience Analysis</div>
  <div class="full"><div class="chart-card">{div_ch}</div></div>

  <div class="grid-2">
    <div class="chart-card">{div_heat}</div>
    <div class="chart-card">{div_aud}</div>
  </div>
</div>

<!-- ══════════════════════════════════════════════════════
     PAGE 6 — INVENTORY
════════════════════════════════════════════════════════ -->
<div id="page-inventory" class="page">

  <div class="section-title">Inventory KPIs</div>
  <div class="kpi-row">
    {kpi_card("Total Stock Received", f"{inventory['stock_received'].sum():,}", "units", C_BLUE, "📦")}
    {kpi_card("Total Damaged",        f"{inventory['damaged_stock'].sum():,}", "units damaged", C_RED, "💔")}
    {kpi_card("Overall Damage Rate",  f"{inventory['damaged_stock'].sum()/inventory['stock_received'].sum()*100:.1f}%", "⚠️ critical level", C_RED, "📉")}
    {kpi_card("Products Tracked",     f"{inventory['product_id'].nunique():,}", "unique products", C_TEAL, "🔍")}
    {kpi_card("Days of Data",         f"{inventory['date'].nunique():,}", "inventory records", C_PURPLE, "📅")}
  </div>

  <div class="insight-row">
    <div class="insight" style="border-color:rgba(244,67,54,0.4); background:linear-gradient(135deg,rgba(244,67,54,0.12),rgba(244,67,54,0.04))">
      <b style="color:{C_RED}">⚠️ 54.4% Damage Rate</b>
      <span>Over half of received stock is getting damaged — needs urgent supply chain review</span>
    </div>
    <div class="insight">
      <b>Baby Wipes, Dog Food</b>
      <span>Top 2 most damaged product lines — check packaging and storage conditions</span>
    </div>
    <div class="insight">
      <b>Carrots (75.6%)</b>
      <span>Highest damage rate by % — cold chain issue likely</span>
    </div>
  </div>

  <div class="section-title">Top Products by Damaged Stock</div>
  <div class="full"><div class="chart-card">{div_inv}</div></div>
</div>

<!-- ── Footer ── -->
<div class="footer">
  Blinkit Data Analysis Dashboard · Built with Python & Plotly · Data: 2023–2024 ·
  <strong style="color:{C_GREEN}">2,500 customers · 5,000 orders · ₹1.1 Crore revenue</strong>
</div>

<script>
function showTab(name) {{
  // Hide all pages
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));

  // Show selected page
  document.getElementById('page-' + name).classList.add('active');
  event.target.classList.add('active');

  // Trigger Plotly resize so charts fill correctly
  setTimeout(() => {{
    document.querySelectorAll('.plotly-graph-div').forEach(d => {{
      if (d.offsetParent !== null) Plotly.Plots.resize(d);
    }});
  }}, 50);
}}
</script>
</body>
</html>"""

# ──────────────────────────────────────────────────────────────────
# 7. Write file
# ──────────────────────────────────────────────────────────────────
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    f.write(html)

size_kb = os.path.getsize(OUTPUT_PATH) / 1024
print(f"\n  ✅ Dashboard saved → {OUTPUT_PATH}  ({size_kb:.0f} KB)")
print("  Open this file in Chrome / Edge / Firefox to view it.")
