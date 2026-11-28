# Building the Power BI dashboard

This takes about 30 minutes in Power BI Desktop (free, Windows). When it's done, save it as `powerbi/Olist_Sales_Dashboard.pbix` and add a screenshot as `reports/figures/powerbi_dashboard.png`.

## 1. Load the data

1. **Home > Get data > Text/CSV.** Load these files from `data/clean/`:
   `orders.csv`, `order_items.csv`, `products.csv`, `sellers.csv`
2. For each file, click **Transform Data** (not Load) and check the column types:
   * `orders`: `order_date` = Date; `order_purchase_timestamp` = Date/Time; `sales`, `freight` = Decimal number; `is_delivered`, `is_late`, `review_score`, `delivery_days` = Whole number
   * `order_items`: `price`, `freight_value` = Decimal number
3. **Close & Apply.**

## 2. Build the model

1. Create the `Calendar` table and mark it as the date table (see `DAX_measures.md`).
2. In **Model view**, drag to create these relationships (all one-to-many, single direction):

| From (one side) | To (many side) |
|---|---|
| `Calendar[Date]` | `orders[order_date]` |
| `orders[order_id]` | `order_items[order_id]` |
| `products[product_id]` | `order_items[product_id]` |
| `sellers[seller_id]` | `order_items[seller_id]` |

This is a simple star schema: `orders` and `order_items` are the facts, and `Calendar`, `products` and `sellers` describe them.

3. Add every measure from `DAX_measures.md`.

## 3. Page 1: Sales overview

Canvas: 1280 x 720. Use one main colour (dark blue, #2F5D8A) and red (#C8553D) only for problems.

| Area | Visual | Fields |
|---|---|---|
| Top row | 5 **Card** visuals | Revenue, Delivered Orders, Avg Order Value, On-time Delivery %, Avg Review Score |
| Left side | **Slicers** | Calendar[Year] (tile style), orders[customer_state] (dropdown), products[category] (dropdown, search on) |
| Middle left | **Line chart** | X: Calendar[Month], Y: Revenue |
| Middle right | **Bar chart** | Y: products[category], X: Item Revenue. Filter the visual to Top N = 10 by Item Revenue |
| Bottom left | **Column chart** | X: orders[customer_state], Y: Revenue, sorted descending |
| Bottom right | **Donut chart** | Legend: orders[payment_type], Values: Delivered Orders |

## 4. Page 2: Delivery and customer experience

| Area | Visual | Fields |
|---|---|---|
| Top row | 3 **Cards** | On-time Delivery %, Avg Delivery Days, Bad Review % |
| Left | **Clustered column chart** | X: a "Delivery timing" group (see below), Y: Avg Review Score |
| Right | **Table** | orders[customer_state], Delivered Orders, Avg Delivery Days, On-time Delivery %, Avg Review Score. Add conditional formatting (background colour) on On-time Delivery % |
| Bottom | **Matrix** | Rows: orders[order_weekday], Columns: orders[order_hour], Values: count of order_id. Turn on a colour scale to make it a heatmap |

To make the "Delivery timing" group, add a calculated column to `orders`:

```DAX
Delivery Timing =
SWITCH (
    TRUE (),
    ISBLANK ( orders[days_vs_estimate] ), BLANK (),
    orders[days_vs_estimate] <= -7, "1. 1+ week early",
    orders[days_vs_estimate] <= 0, "2. On time",
    orders[days_vs_estimate] <= 3, "3. 1-3 days late",
    orders[days_vs_estimate] <= 7, "4. 4-7 days late",
    "5. 1+ week late"
)
```

## 5. Finishing touches

* Give every visual a clear title that states the point, e.g. "Late orders get much worse reviews".
* Add a small text box on each page: "Source: Olist, Kaggle (CC BY-NC-SA 4.0). Jan 2017 to Aug 2018."
* Check the card values against the table at the end of `DAX_measures.md`.
* **File > Export > Export to PDF** and save a copy as `reports/powerbi_dashboard.pdf`.
