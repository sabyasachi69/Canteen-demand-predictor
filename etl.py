# etl.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

CSV_PATH = "orders.csv"

# day multipliers used for prediction (match generation spikes)
PRED_MULT = {
    "Monday": 1.0,
    "Tuesday": 1.0,
    "Wednesday": 1.20,
    "Thursday": 1.0,
    "Friday": 1.0,
    "Saturday": 1.35,
    "Sunday": 1.60
}

def run_etl():
    df = pd.read_csv(CSV_PATH)
    if df.empty:
        return {"daily":[], "totals":[], "averages":[], "meta":{}, "last7":[]}

    # clean
    df = df.dropna(subset=["date","item","quantity","price"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0).astype(int)
    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0).astype(int)

    # revenue per row
    df["revenue"] = df["quantity"] * df["price"]

    # daily totals (quantity + revenue)
    daily = df.groupby(df["date"].dt.date).agg(total_quantity=("quantity","sum"),
                                                total_revenue=("revenue","sum")).reset_index()
    daily = daily.sort_values("date")
    daily["date"] = daily["date"].astype(str)

    # totals per item
    totals = df.groupby("item").agg(total_quantity=("quantity","sum"),
                                    avg_daily=("quantity","mean"),
                                    price=("price","first")).reset_index()
    totals["pct_of_total"] = (totals["total_quantity"] / totals["total_quantity"].sum() * 100).round(2)

    # predicted tomorrow: find last date and compute weekday
    last_date = pd.to_datetime(df["date"].max()).date()
    next_date = last_date + timedelta(days=1)
    next_dayname = next_date.strftime("%A")
    # multiplier for next day (use PRED_MULT mapping)
    multiplier = PRED_MULT.get(next_dayname, 1.0)

    totals["predicted_tomorrow"] = (totals["avg_daily"] * multiplier).round().astype(int)
    totals["predicted_revenue_tomorrow"] = (totals["predicted_tomorrow"] * totals["price"]).astype(int)

    # last 7 days for line graph
    daily_dt = pd.DataFrame(daily)
    daily_dt["date_dt"] = pd.to_datetime(daily_dt["date"])
    last7 = daily_dt.sort_values("date_dt").tail(7)[["date","total_quantity","total_revenue"]].to_dict(orient="records")

    # hero and low product
    hero = totals.sort_values("total_quantity", ascending=False).iloc[0].to_dict()
    low = totals.sort_values("total_quantity", ascending=True).iloc[0].to_dict()

    meta = {
        "total_sale_30days": int(totals["total_quantity"].sum()),
        "avg_customer_footfall": round(daily["total_quantity"].mean(),1),
        "avg_daily_revenue": round(daily["total_revenue"].mean(),2),
        "total_revenue_month": int(daily["total_revenue"].sum()),
        "next_day": next_date.isoformat(),
        "next_day_name": next_dayname
    }

    # format outputs
    return {
        "daily": daily.to_dict(orient="records"),
        "totals": totals.sort_values("total_quantity", ascending=False).to_dict(orient="records"),
        "averages": totals.to_dict(orient="records"),
        "meta": meta,
        "last7": last7,
        "hero": hero,
        "low": low
    }

if __name__ == "__main__":
    import json
    out = run_etl()
    print(json.dumps(out["meta"], indent=2))
    print("Hero:", out["hero"]["item"], out["hero"]["total_quantity"])

