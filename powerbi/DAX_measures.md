# Power BI data model and DAX measures

The model loads four tables from `data/clean/` (`orders`, `order_items`, `products`, `sellers`) plus a calendar table, as a star schema:

| From (one side) | To (many side) |
|---|---|
| `Calendar[Date]` | `orders[order_date]` |
| `orders[order_id]` | `order_items[order_id]` |
| `products[product_id]` | `order_items[product_id]` |
| `sellers[seller_id]` | `order_items[seller_id]` |

All measures sit on the `orders` table in a "KPIs" display folder.

## Date table

```DAX
Calendar =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2017, 1, 1 ), DATE ( 2018, 8, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Month", FORMAT ( [Date], "YYYY-MM" ),
    "Month Name", FORMAT ( [Date], "MMM YYYY" ),
    "Weekday", FORMAT ( [Date], "dddd" ),
    "Weekday No", WEEKDAY ( [Date], 2 )
)
```

`Calendar` is marked as the date table, and `Weekday` is sorted by `Weekday No`.

## Sales

```DAX
Revenue =
CALCULATE ( SUM ( orders[sales] ), orders[is_delivered] = 1 )
```

```DAX
Delivered Orders =
CALCULATE ( COUNTROWS ( orders ), orders[is_delivered] = 1 )
```

```DAX
Avg Order Value =
DIVIDE ( [Revenue], [Delivered Orders] )
```

```DAX
Revenue Last Month =
CALCULATE ( [Revenue], DATEADD ( Calendar[Date], -1, MONTH ) )
```

```DAX
Revenue MoM % =
DIVIDE ( [Revenue] - [Revenue Last Month], [Revenue Last Month] )
```

## Delivery and reviews

```DAX
On-time Delivery % =
1 - AVERAGE ( orders[is_late] )
```

`is_late` is 1 for late, 0 for on time and blank for orders that were never delivered. AVERAGE ignores the blanks, so this is the on-time share of delivered orders.

```DAX
Avg Delivery Days =
AVERAGE ( orders[delivery_days] )
```

```DAX
Avg Review Score =
AVERAGE ( orders[review_score] )
```

```DAX
Bad Review % =
DIVIDE (
    CALCULATE ( COUNTROWS ( orders ), orders[review_score] <= 2 ),
    CALCULATE ( COUNTROWS ( orders ), NOT ISBLANK ( orders[review_score] ) )
)
```

## Customers

```DAX
Customers =
CALCULATE ( DISTINCTCOUNT ( orders[customer_unique_id] ), orders[is_delivered] = 1 )
```

```DAX
Repeat Customer % =
VAR PerCustomer =
    SUMMARIZE (
        FILTER ( orders, orders[is_delivered] = 1 ),
        orders[customer_unique_id],
        "n", COUNTROWS ( orders )
    )
RETURN
    DIVIDE ( COUNTROWS ( FILTER ( PerCustomer, [n] > 1 ) ), COUNTROWS ( PerCustomer ) )
```

```DAX
Cancelled % =
DIVIDE (
    CALCULATE ( COUNTROWS ( orders ), orders[order_status] IN { "canceled", "unavailable" } ),
    COUNTROWS ( orders )
)
```

## Category revenue (uses order_items)

```DAX
Item Revenue =
CALCULATE (
    SUM ( order_items[price] ),
    FILTER ( orders, orders[is_delivered] = 1 )
)
```

`Item Revenue` is used instead of `Revenue` in visuals split by product category or seller, because one order can contain items from several categories.

## Values for the whole period (no filters)

These match the SQL results in `outputs/sql_results/`.

| Measure | Value |
|---|---|
| Revenue | R$ 13,181,027 |
| Delivered Orders | 96,211 |
| Avg Order Value | R$ 137.00 |
| On-time Delivery % | 93.2% |
| Avg Review Score | 4.09 |
| Customers | 93,104 |
| Repeat Customer % | 3.0% |
| Cancelled % | 1.2% |
