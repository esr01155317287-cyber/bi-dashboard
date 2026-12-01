from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Executive BI Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"  # relative path, no local hardcoding


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Order Date"])
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    return df


df = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.header("🎛️ Filters")
min_d, max_d = df["Order Date"].min().date(), df["Order Date"].max().date()
default_start = max(min_d, (pd.Timestamp(max_d) - pd.DateOffset(years=1) + pd.Timedelta(days=1)).date())
date_range = st.sidebar.date_input("Date range", (default_start, max_d), min_value=min_d, max_value=max_d)
regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
segments = st.sidebar.multiselect("Segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Please select both a start and an end date.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

base = df[df["Region"].isin(regions) & df["Category"].isin(categories) & df["Segment"].isin(segments)]
cur = base[(base["Order Date"] >= start) & (base["Order Date"] <= end)]

# Empty-state handling
if cur.empty:
    st.title("📊 Executive BI Dashboard")
    st.warning("No data matches the selected filters. Try widening the date range or selecting more options.")
    st.stop()

# Previous period of equal length (for deltas)
span = end - start + pd.Timedelta(days=1)
prev = base[(base["Order Date"] >= start - span) & (base["Order Date"] < start)]


def kpis(d: pd.DataFrame) -> dict:
    s, p = d["Sales"].sum(), d["Profit"].sum()
    return {"sales": s, "profit": p, "margin": p / s * 100 if s else 0,
            "orders": d["Order ID"].nunique(), "aov": s / d["Order ID"].nunique() if len(d) else 0}


def delta(c, p):
    return f"{(c - p) / abs(p) * 100:+.1f}% vs prev. period" if p else None


k, kp = kpis(cur), kpis(prev)
TARGET_MARGIN = 12.0

st.title("📊 Executive BI Dashboard")
st.caption(f"{start:%d %b %Y} → {end:%d %b %Y}  |  {cur['Order ID'].nunique():,} orders · {len(cur):,} line items")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"${k['sales']:,.0f}", delta(k["sales"], kp["sales"]))
c2.metric("Total Profit", f"${k['profit']:,.0f}", delta(k["profit"], kp["profit"]))
c3.metric("Profit Margin", f"{k['margin']:.1f}%", f"{k['margin'] - TARGET_MARGIN:+.1f} pts vs {TARGET_MARGIN:.0f}% target")
c4.metric("Orders", f"{k['orders']:,}", delta(k["orders"], kp["orders"]))
c5.metric("Avg Order Value", f"${k['aov']:,.0f}", delta(k["aov"], kp["aov"]))

st.divider()

# ---------------- Visuals ----------------
left, right = st.columns(2)

with left:  # 1. Trend
    monthly = cur.groupby("Month", as_index=False)[["Sales", "Profit"]].sum()
    fig = px.line(monthly, x="Month", y=["Sales", "Profit"], markers=True, title="📈 Monthly Sales & Profit Trend")
    fig.update_layout(legend_title_text="", yaxis_title=None, xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

with right:  # 2. Comparison
    comp = cur.groupby(["Region", "Category"], as_index=False)["Profit"].sum()
    fig = px.bar(comp, x="Region", y="Profit", color="Category", barmode="group", title="🆚 Profit by Region & Category")
    fig.update_layout(xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)

with left:  # 3. Relationship
    sub = cur.groupby(["Category", "Sub-Category"], as_index=False).agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum"), Discount=("Discount", "mean"))
    sub["Discount %"] = sub["Discount"] * 100
    fig = px.scatter(sub, x="Discount %", y="Profit", size="Sales", color="Category", hover_name="Sub-Category",
                     title="🔗 Discount vs Profit (bubble = Sales)")
    fig.add_hline(y=0, line_dash="dash", line_color="grey")
    st.plotly_chart(fig, use_container_width=True)

with right:  # 3b. Drilldown
    cat = st.selectbox("Drill down into category", sorted(cur["Category"].unique()))
    dd = cur[cur["Category"] == cat].groupby("Sub-Category", as_index=False)[["Sales", "Profit"]].sum().sort_values("Sales")
    fig = px.bar(dd, x="Sales", y="Sub-Category", orientation="h", color="Profit",
                 color_continuous_scale="RdYlGn", title=f"🔍 {cat}: Sub-Category Drilldown")
    fig.update_layout(yaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

# ---------------- Automated insight ----------------
best_region = cur.groupby("Region")["Profit"].sum().idxmax()
worst_sub = cur.groupby("Sub-Category")["Profit"].sum().idxmin()
worst_val = cur.groupby("Sub-Category")["Profit"].sum().min()
high_disc = cur[cur["Discount"] >= 0.3]["Profit"].sum()
st.subheader("💡 Automated Insight")
msg = (f"**{best_region}** is the most profitable region. Overall margin is **{k['margin']:.1f}%** "
       f"({'above' if k['margin'] >= TARGET_MARGIN else 'below'} the {TARGET_MARGIN:.0f}% target). "
       f"The weakest sub-category is **{worst_sub}** (${worst_val:,.0f} profit). "
       f"Orders with discounts ≥30% generated **${high_disc:,.0f}** profit.")
(st.success if k["margin"] >= TARGET_MARGIN else st.warning)(msg)

# ---------------- Download ----------------
st.download_button("⬇️ Download filtered data (CSV)", cur.drop(columns=["Month"]).to_csv(index=False).encode("utf-8"),
                   file_name="filtered_sales.csv", mime="text/csv")
