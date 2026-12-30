# Documentation

## Business problem

Every month the team decides how much stock each channel needs. Too little means lost sales, too much blocks money. Doing it by hand for every product and channel takes long and people do it differently.

## Data

**monthly_sales.csv** - January to November 2025

| Column | Meaning |
|---|---|
| month | First day of the month |
| product, channel | 15 products, 4 channels |
| units_sold | Units sold in the month |
| out_of_stock_days | Days when the product was not available |

**stock.csv** - current stock_in_hand and open_orders for each product and channel

**demand_plan.csv** (output)

| Column | Meaning |
|---|---|
| forecast | Expected sale next month |
| safety_stock | Extra stock for late deliveries or higher demand |
| order_qty | What to order |
| days_of_stock | How long current stock will last |
| note | Urgent, or enough stock |

## Settings

They are at the top of `plan_demand.py`:

| Setting | Value | Why |
|---|---|---|
| WEIGHTS | 50%, 30%, 20% | Recent months say more about next month |
| SAFETY_DAYS | 15 or 7 | Quick commerce is refilled more often |
| MAX_CHANGE | 40% | One unusual month should not change the plan too much |

These are example values. With real data they should be tested, not copied.

## How it was tested

For each month from April to November, the script only used the months before it. Months with stock-outs are left out of the test, because the real demand is not known.

## Known gaps

- Current stock is taken as it is today. Sales until the start of the next month are not deducted.
- No season, offers or price changes.
