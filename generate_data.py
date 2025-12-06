# generate_data.py
import pandas as pd
import random
from datetime import datetime, timedelta

items = [
    "Idli","Dosa","Samosa","Vada","Pasta",
    "PaneerRoll","Sandwich","Maggie","Paratha","Juice"
]

# base daily demand per item (approx)
base_map = {"Idli":120,"Dosa":100,"Samosa":140,"Vada":70,"Pasta":60,
            "PaneerRoll":50,"Sandwich":80,"Maggie":65,"Paratha":90,"Juice":55}

# assign prices between 70 and 150 rupees
price_map = {item: random.randint(70,150) for item in items}

start = datetime.strptime("2025-11-01", "%Y-%m-%d")
rows = []

for i in range(30):  # 30 days
    day_dt = start + timedelta(days=i)
    day_name = day_dt.strftime("%A")  # Monday, Tuesday...
    weekday = day_dt.weekday()  # 0=Mon ... 6=Sun

    # day multipliers: Wed(2)=1.20, Sat(5)=1.35, Sun(6)=1.60 (Sunday strongest)
    day_multiplier = 1.0
    if day_name == "Wednesday":
        day_multiplier = 1.20
    elif day_name == "Saturday":
        day_multiplier = 1.35
    elif day_name == "Sunday":
        day_multiplier = 1.60

    # random occasional spikes: a small chance to amplify a day further
    if random.random() < 0.05:
        extra = random.uniform(1.1, 1.4)
    else:
        extra = 1.0

    for item in items:
        base = base_map[item]
        mean_qty = base * day_multiplier * extra
        qty = max(0, int(random.gauss(mean_qty, base * 0.12)))
        rows.append({
            "date": day_dt.date().isoformat(),
            "day": day_name,
            "item": item,
            "quantity": qty,
            "price": price_map[item]
        })

df = pd.DataFrame(rows)
df.to_csv("orders.csv", index=False)
print("Generated orders.csv with", len(df), "rows")
print("Prices:", price_map)

