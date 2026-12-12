from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"

st.set_page_config(page_title="Olist E-commerce Analytics", layout="wide")


@st.cache_data
def load(name, **kwargs):
    return pd.read_csv(DATA / f"{name}.csv", **kwargs)


monthly = load("monthly")
daily = load("daily_nov2017")
buckets = load("delivery_buckets")
states = load("state_late")
cats = load("categories")
repeat = load("repeat", dtype={"orders_per_person": str})
sellers = load("seller_concentration")

# overall average review score, weighted by the number of orders in each bucket
overall_score = (buckets["orders"] * buckets["avg_score"]).sum() / buckets["orders"].sum()

st.title("Olist E-commerce Analytics")
st.write(
    "Seven business questions answered with SQL (DuckDB) on the Olist Brazilian e-commerce dataset. "
    "Revenue means item price only (freight excluded), delivered orders only, in Brazilian reais (BRL). "
    "Trend analysis covers January 2017 to August 2018."
)

with st.expander("Limitations (read first)"):
    st.markdown(
        """
- The data is a sample released by Olist. It is one marketplace over about 20 months. Do not read it as "all e-commerce".
- Sep-Oct 2018 and 2016 are excluded from trends because they have only a handful of orders (an incomplete tail, not a business collapse).
- Everything about late delivery and review scores is an **association**, not proof of cause.
- The repeat-customer rate is understated for recent customers, who had little time to come back.
- Revenue excludes freight and counts only delivered orders.
"""
    )

c1, c2, c3 = st.columns(3)
c1.metric("Delivered item revenue (Jan 2017 - Aug 2018)", f"{monthly['revenue'].sum():,.0f} BRL")
c2.metric("Delivered orders", f"{monthly['orders'].sum():,}")
c3.metric("Average review score (delivered, reviewed orders)", f"{overall_score:.2f}")

# ---------------------------------------------------------------- 1
st.header("1. Revenue grew because of order volume, not bigger baskets")
left, right = st.columns(2)
with left:
    st.subheader("Orders per month")
    st.line_chart(monthly, x="month", y="orders")
with right:
    st.subheader("Average order value")
    st.line_chart(monthly, x="month", y="avg_order_value")
st.caption(
    "Orders rose from 750 to about 6,500 a month, while the average order value stayed between about 124 and 149 "
    "with no trend. Shows: growth came from more orders. Does not show: why orders grew (marketing, new sellers, etc.)."
)

# ---------------------------------------------------------------- 2
st.header("2. November 2017: one day stands out")
st.bar_chart(daily, x="day", y="orders")
top = daily.loc[daily["orders"].idxmax()]
st.caption(
    f"The busiest day was {top['day']} with {int(top['orders']):,} delivered orders, about 2.3x the next best day. "
    "Consistent with Black Friday. The dataset has no promotion column, so the cause cannot be proven."
)

# ---------------------------------------------------------------- 3
st.header("3. Late delivery and review scores")
st.subheader("Average review score by delivery timing")
st.bar_chart(buckets, x="bucket", y="avg_score")
st.dataframe(
    buckets.rename(
        columns={
            "bucket": "Delivery vs estimated date",
            "orders": "Orders",
            "avg_score": "Avg score",
            "pct_1_or_2_stars": "% giving 1-2 stars",
        }
    ),
    hide_index=True,
)
st.caption(
    "Orders delivered 8+ days late averaged 1.70 stars, against 4.31 for orders delivered 7+ days early. "
    "Being very early versus on time makes little difference; the drop starts once the estimate is missed. "
    "Shows: a strong association. Does not show that lateness is the only cause."
)

# ---------------------------------------------------------------- 4
st.header("4. Does the gap survive inside each state?")
left, right = st.columns(2)
with left:
    st.subheader("Share of orders delivered late, by state")
    st.bar_chart(states, x="customer_state", y="pct_late")
with right:
    st.subheader("Average score: late vs not late")
    st.bar_chart(states, x="customer_state", y=["avg_score_late", "avg_score_not_late"])
st.caption(
    "In all 12 large states, late orders score far lower than on-time ones (1.9-2.7 vs 4.1-4.3), so the gap is not just "
    "a remote-state effect. Late rates differ a lot: CE 13.7%, RJ 11.9%, BA 11.9% against SP 4.4%. "
    "Does not rule out other confounders such as seller, category or damaged goods."
)

# ---------------------------------------------------------------- 5
st.header("5. Categories: most orders is not the same as most revenue")
st.bar_chart(cats, x="category", y="revenue", sort="-revenue")
st.dataframe(cats, hide_index=True)
st.caption(
    "The top 5 categories make up 39.8% of revenue. watches_gifts ranks 2nd by revenue with about 41% fewer orders than "
    "bed_bath_table, because its average item price is 198.7 against 93.5. An order with items from two categories is "
    "counted in both, so category order counts do not add up to total orders."
)

# ---------------------------------------------------------------- 6
st.header("6. Almost nobody comes back")
st.bar_chart(repeat, x="orders_per_person", y="pct_of_people")
repeat_pct = repeat.loc[repeat["orders_per_person"] != "1", "pct_of_people"].sum()
st.caption(
    f"{repeat_pct:.1f}% of customers ordered more than once (counted by customer_unique_id, because customer_id changes with "
    "every order). In the SQL analysis they generated 5.5% of revenue. The window is short, so this understates the "
    "long-run repeat rate."
)

# ---------------------------------------------------------------- 7
st.header("7. Seller revenue is concentrated, but not in one seller")
s = sellers.iloc[0]
a, b, c, d = st.columns(4)
a.metric("Active sellers", f"{int(s['sellers']):,}")
b.metric("Top 10 sellers' share", f"{s['pct_top_10_sellers']}%")
c.metric("Top 10% of sellers' share", f"{s['pct_top_10pct']}%")
d.metric("Bottom half's share", f"{s['pct_bottom_half']}%")
st.caption(
    "The top 10% of sellers earn about two-thirds of revenue and the bottom half earn 3.3%, but the biggest single seller "
    f"has only 1.7%. Two of the ten largest sellers average 3.50 and 3.85 stars, against about {overall_score:.2f} overall "
    "(overall score is for all delivered, reviewed orders, so this is a rough comparison)."
)

st.divider()
st.caption(
    "Data: Olist Brazilian E-Commerce Public Dataset (Kaggle), licensed CC BY-NC-SA 4.0. "
    "This dashboard shows small summary tables derived from it, shared under the same license."
)