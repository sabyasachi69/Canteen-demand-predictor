
import streamlit as st
import pandas as pd
from etl import run_etl
import os
import matplotlib.pyplot as plt

st.set_page_config(page_title="Canteen Demand Predictor", layout="wide")

data = run_etl()
meta = data["meta"]
totals = pd.DataFrame(data["totals"])
last7 = pd.DataFrame(data["last7"])
hero = data["hero"]
low = data["low"]

# HEADER / KPIs 
st.title("🍽️ Canteen Demand Predictor")
st.markdown("CSV → ETL → Predictions · Spike-day forecasting · Visual insights")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total sale in 30 days (items)", meta.get("total_sale_30days", 0))
k2.metric("Avg customer footfall (daily)", meta.get("avg_customer_footfall", 0))
k3.metric("Avg daily revenue (₹)", meta.get("avg_daily_revenue", 0))
k4.metric("Total revenue (₹)", meta.get("total_revenue_month", 0))

st.markdown(f"**Next day for prediction:** {meta.get('next_day')} ({meta.get('next_day_name')})")
st.write("---")

# Predicted Tomorrow Table 
st.subheader("🔮 Predicted sales for tomorrow")
if not totals.empty:
    preds = totals[["item","predicted_tomorrow","predicted_revenue_tomorrow","price","total_quantity","pct_of_total"]].copy()
    preds = preds.reset_index(drop=True)
    preds.index = preds.index + 1   # serial numbers start from 1
    preds = preds.rename_axis("S.No").reset_index()
    st.dataframe(preds, use_container_width=True)
else:
    st.write("No data")

st.write("---")

#  Last 7 days line chart + PIE CHART (side-by-side)
st.subheader("📈 Last 7 days (spikes highlighted) and Product Distribution")

if not last7.empty:
    last7["date_dt"] = pd.to_datetime(last7["date"])
    mean7 = last7["total_quantity"].mean()
    std7 = last7["total_quantity"].std(ddof=0)
    last7["is_spike"] = last7["total_quantity"] > (mean7 + 0.9*std7)
    spikes = last7[last7["is_spike"]]

    col_left, col_right = st.columns([3,2])

    # LEFT: line chart
    with col_left:
        fig, ax = plt.subplots(figsize=(8,3))
        ax.plot(last7["date_dt"], last7["total_quantity"], marker="o", linewidth=2, color="#1976d2")
        # highlight spikes
        ax.scatter(spikes["date_dt"], spikes["total_quantity"], color="red", s=80, zorder=5)
        ax.set_xticks(last7["date_dt"])
        ax.set_xticklabels([d.strftime("%d-%b") for d in last7["date_dt"]], rotation=30)
        ax.set_ylabel("Items sold")
        ax.set_title("Last 7 days sales")
        plt.tight_layout()
        st.pyplot(fig)

    # RIGHT: PIE chart for product distribution
    with col_right:
        st.markdown("### 🥧 Product Sales Distribution")
        if not totals.empty:
            # keep labels short and percentages displayed inside slices
            labels = totals["item"].tolist()
            sizes = totals["total_quantity"].tolist()
            # create a smaller pie chart that fits
            fig2, ax2 = plt.subplots(figsize=(4,4))
            wedges, texts, autotexts = ax2.pie(
                sizes,
                labels=labels,
                autopct="%1.1f%%",
                startangle=140,
                pctdistance=0.75,
                textprops={'fontsize': 9}
            )
            # draw a circle for donut look (optional)
            centre_circle = plt.Circle((0,0),0.45,fc='white')
            fig2.gca().add_artist(centre_circle)
            ax2.axis('equal')
            ax2.set_title("Share by item", fontsize=10)
            plt.tight_layout()
            st.pyplot(fig2)
        else:
            st.write("No totals available")
else:
    st.write("No daily data")

st.write("---")

#  Hero and Low product 
st.subheader("🏆 Hero Product  &  📉 Product in less demand")
left, right = st.columns(2)
IMG_DIR = os.path.join("static","images")

def show_product_card(col, product, title):
    col.markdown(f"### {title}")
    item = product.get("item")
    qty = int(product.get("total_quantity",0))
    pct = product.get("pct_of_total",0)
    price = product.get("price",0)
    # image path
    img_name = item.lower().replace(" ","") + ".jpg"
    img_path = os.path.join(IMG_DIR, img_name)
    if os.path.exists(img_path):
        col.image(img_path, width=180)
    else:
        placeholder = os.path.join(IMG_DIR,"placeholder.jpg")
        if os.path.exists(placeholder):
            col.image(placeholder, width=160)
    col.markdown(f"**{item}**")
    col.markdown(f"- Total sold (30d): **{qty}**")
    col.markdown(f"- % of sales: **{pct}%**")
    col.markdown(f"- Price: **₹{price}**")
    col.markdown("---")

show_product_card(left, hero, "Your Hero product")
show_product_card(right, low, "Product in less demand")

st.caption("Made with ❤️ ")
