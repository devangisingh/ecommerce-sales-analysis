# DAX measures

Create these in Power BI Desktop: in the Data pane, right-click the `orders` table, choose **New measure**, and paste one measure at a time. Then put them all in a display folder called "KPIs" so they are easy to find.

## Date table

Choose **Modeling > New table** and paste:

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

Then right-click `Calendar`, choose **Mark as date table**, and pick the `Date` column. Sort `Weekday` by `Weekday No` (select the column, then Column tools > Sort by column).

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

Use `Item Revenue` (not `Revenue`) in any visual that is split by product category or seller, because an order can contain items from several categories.

## Expected values (whole period, no filters)

Use these to check the measures are right.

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
