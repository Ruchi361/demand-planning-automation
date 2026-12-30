# Demand Planning Automation

Makes next month's demand plan for 15 products on 4 channels. It replaces doing the same steps by hand in a sheet every month.

```
pip install pandas
python plan_demand.py --backtest    # check the method on past months
python plan_demand.py               # make the plan
```

## Steps

1. **Daily sale.** Units sold ÷ days in stock. If a product was out of stock for 10 days, using all 30 days would make demand look too low.
2. **Forecast.** Last 3 months, with more weight on recent months (50%, 30%, 20%).
3. **Limit.** The forecast cannot move more than 40% from the 3-month average.
4. **Safety stock.** 15 days for marketplaces, 7 days for quick commerce.
5. **Order quantity.** Forecast + safety stock - stock in hand - open orders, rounded to 10.

## Is it better than copying last month?

I tested it on 8 past months, using only the products that were in stock all month.

| Method | Error |
|---|---|
| This method | 8.6% |
| Copy last month's sales | 12.8% |

Month by month results are in [`output/backtest.csv`](output/backtest.csv).

## Output

[`output/demand_plan.csv`](output/demand_plan.csv) for December 2025: 27,760 units to order. 16 lines have less than 10 days of stock and are marked urgent.

| product | channel | forecast | stock | open orders | order qty | days of stock |
|---|---|---|---|---|---|---|
| Sesame Oil | Marketplace A | 1,597 | 320 | 280 | 1,770 | 6.2 |
| Tomato Paste | Marketplace A | 2,607 | 800 | 650 | 2,420 | 9.5 |

## Limits

- No festive season or offers. These need to be added by hand
- A new product needs 3 months of sales before it gets a forecast
- The data is made up (`data/create_data.py`)

Columns, rules and assumptions are in [DOCUMENTATION.md](DOCUMENTATION.md).
