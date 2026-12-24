import duckdb
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Delivery", layout="wide")


@st.cache_data
def load():
    df = duckdb.sql("SELECT * FROM 'app_data/orders.parquet'").df()
    df["hour"] = df.time_ist.dt.hour
    df["week"] = df.time_ist.dt.to_period("W-SUN").dt.start_time.dt.date   # Monday of the week
    df["band"] = pd.cut(df.hour, [-1, 3, 5, 21, 23],
                        labels=["Night 00-04", "Early 04-06", "Day 06-22", "Late 22-24"]).astype(str)
    return df


def kpis(d):
    """All dashboard metrics for any slice of orders."""
    per_customer = d.customer_id.value_counts()
    return {
        "Orders": len(d),
        "GMV (Rs)": d.gmv.sum(),
        "AOV (Rs)": d.gmv.mean(),
        "Margin / order (Rs)": d.margin.mean(),
        "Repeat rate %": 100 * (per_customer >= 2).mean(),
        "On-time %": 100 * d.on_time.mean(),
    }


def table(d, by):
    return pd.DataFrame([{by: k, **kpis(g)} for k, g in d.groupby(by)]).round(2)


df = load()

# ---------- filters (empty = all) ----------
st.sidebar.header("Filters")
view = df
for column, label in [("city", "City"), ("band", "Hour band"), ("week", "Week starting"), ("grp", "Experiment group")]:
    chosen = st.sidebar.multiselect(label, sorted(df[column].unique()))
    if chosen:
        view = view[view[column].isin(chosen)]

st.title("Zippto: is night delivery worth it?")
st.caption("Cleaned, delivered orders, 3 Aug to 22 Nov 2026 (IST). Margin includes night store cost; refunds are not deducted. "
           "Repeat rate = customers with 2+ orders within the selection.")
if view.empty:
    st.warning("No orders for these filters.")
    st.stop()

# ---------- headline numbers ----------
for col, (name, value) in zip(st.columns(6), kpis(view).items()):
    col.metric(name, f"{value:,.0f}" if name in ("Orders", "GMV (Rs)") else f"{value:,.2f}")

# ---------- charts ----------
left, right = st.columns(2)
left.subheader("Orders by week")
left.line_chart(view.groupby("week").size())
right.subheader("Margin per order by hour")
right.bar_chart(view.groupby("hour").margin.mean())

# ---------- drill-down: city -> store -> orders ----------
st.subheader("Drill-down")
st.dataframe(table(view, "city"), hide_index=True, width="stretch")
city = st.selectbox("Pick a city to see its stores", sorted(view.city.unique()))
in_city = view[view.city == city]
st.dataframe(table(in_city, "store_id"), hide_index=True, width="stretch")
store = st.selectbox("Pick a store to see its latest orders", sorted(in_city.store_id.unique()))
latest = in_city[in_city.store_id == store].nlargest(200, "time_ist")
st.dataframe(latest[["order_id", "time_ist", "gmv", "margin", "on_time", "grp"]], hide_index=True, width="stretch")