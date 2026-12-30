# Creates made-up monthly sales (Jan to Nov 2025), current stock and open orders
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(31)
here = Path(__file__).parent
products = ["Rolled Oats", "Fruit Muesli", "Peanut Butter", "Green Tea", "Filter Coffee", "Herbal Tea", "Trail Mix",
            "Protein Bar", "Sesame Oil", "Tomato Paste", "Pasta", "Red Lentils", "Rock Salt", "Corn Flakes", "Rice Crackers"]
channels = {"Marketplace A": 1.0, "Marketplace B": 0.6, "Quick Commerce A": 0.7, "Quick Commerce B": 0.4}
months = pd.date_range("2025-01-01", "2025-11-01", freq="MS")
sales, stock = [], []
for product in products:
    base, growth = rng.uniform(300, 1800), rng.uniform(-0.02, 0.05)
    for channel, share in channels.items():
        for i, month in enumerate(months):
            demand = base * share * (1 + growth) ** i * rng.normal(1, 0.08)
            oos = int(rng.integers(6, 19)) if rng.random() < 0.12 else 0
            sales.append((month.date(), product, channel, int(demand * (1 - oos / month.days_in_month)), oos))
        stock.append((product, channel, int(demand * rng.uniform(0.1, 1.3)), int(demand * rng.uniform(0, 0.6)) // 10 * 10))
pd.DataFrame(sales, columns=["month", "product", "channel", "units_sold", "out_of_stock_days"]).to_csv(here / "monthly_sales.csv", index=False)
pd.DataFrame(stock, columns=["product", "channel", "stock_in_hand", "open_orders"]).to_csv(here / "stock.csv", index=False)
