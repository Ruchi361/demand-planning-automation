"""Make next month's demand plan from past sales, stock and open orders.

python plan_demand.py               plan for the month after the last sales month
python plan_demand.py --backtest    check the method on past months first
"""
import argparse

import pandas as pd

WEIGHTS = [0.5, 0.3, 0.2]       # last month, month before, two months before
SAFETY_DAYS = {"Marketplace A": 15, "Marketplace B": 15, "Quick Commerce A": 7, "Quick Commerce B": 7}
MAX_CHANGE = 0.40               # do not move more than 40% from the 3-month average
KEYS = ["product", "channel"]


def load():
    sales = pd.read_csv("data/monthly_sales.csv", parse_dates=["month"])
    stock = pd.read_csv("data/stock.csv")
    days = sales.month.dt.days_in_month
    in_stock_days = days - sales.out_of_stock_days
    # a month with stock-outs shows low sales, so use the daily rate of in-stock days
    sales["daily_rate"] = sales.units_sold / in_stock_days
    return sales, stock


def forecast(sales, target):
    """Weighted daily rate of the three months before the target month."""
    last_3 = [target - pd.DateOffset(months=i) for i in (1, 2, 3)]
    wide = sales[sales.month.isin(last_3)].pivot_table(index=KEYS, columns="month", values="daily_rate")[last_3]
    rate = (wide * WEIGHTS).sum(axis=1)
    average = wide.mean(axis=1)
    rate = rate.clip(average * (1 - MAX_CHANGE), average * (1 + MAX_CHANGE))
    return rate.rename("daily_rate")


def make_plan(sales, stock, target):
    plan = forecast(sales, target).reset_index().merge(stock, on=KEYS)
    plan["forecast"] = (plan.daily_rate * target.days_in_month).round()
    plan["safety_stock"] = (plan.daily_rate * plan.channel.map(SAFETY_DAYS)).round()
    need = plan.forecast + plan.safety_stock - plan.stock_in_hand - plan.open_orders
    plan["order_qty"] = (need.clip(lower=0) / 10).round() * 10
    plan["days_of_stock"] = (plan.stock_in_hand / plan.daily_rate).round(1)
    plan["note"] = ""
    plan.loc[plan.days_of_stock < 10, "note"] = "Urgent, under 10 days of stock"
    plan.loc[plan.order_qty == 0, "note"] = "Enough stock"
    return plan.sort_values(["channel", "days_of_stock"])


def backtest(sales):
    """Error on months without stock-outs, so the real demand is known."""
    rows = []
    for target in sorted(sales.month.unique())[3:]:
        target = pd.Timestamp(target)
        actual = sales[(sales.month == target) & (sales.out_of_stock_days == 0)].set_index(KEYS).units_sold
        last = sales[sales.month == target - pd.DateOffset(months=1)].set_index(KEYS).units_sold
        ours = forecast(sales, target) * target.days_in_month
        rows.append({
            "month": target.strftime("%b %Y"),
            "sold": actual.sum(),
            "this_method": (ours.reindex(actual.index) - actual).abs().sum(),
            "copy_last_month": (last.reindex(actual.index) - actual).abs().sum(),
        })
    table = pd.DataFrame(rows)
    for col in ("this_method", "copy_last_month"):
        print(f"{col}: {100 * table[col].sum() / table.sold.sum():.1f}% error")
        table[col] = (100 * table[col] / table.sold).round(1)
    return table


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--backtest", action="store_true")
    args = parser.parse_args()
    sales, stock = load()
    if args.backtest:
        result = backtest(sales)
        result.to_csv("output/backtest.csv", index=False)
        print(result.to_string(index=False))
    else:
        target = sales.month.max() + pd.DateOffset(months=1)
        plan = make_plan(sales, stock, target)
        cols = [*KEYS, "forecast", "safety_stock", "stock_in_hand", "open_orders", "order_qty", "days_of_stock", "note"]
        plan[cols].to_csv("output/demand_plan.csv", index=False)
        print(f"Plan for {target:%B %Y}: {plan.order_qty.sum():,.0f} units to order, "
              f"{(plan.note.str.startswith('Urgent')).sum()} urgent lines")
