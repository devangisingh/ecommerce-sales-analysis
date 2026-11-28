-- Q2. How did revenue and orders change month by month?
-- LAG() gives last month's revenue so we can work out growth;
-- SUM() OVER gives the running total.

WITH monthly AS (
    SELECT
        order_month,
        COUNT(*)              AS orders,
        ROUND(SUM(sales), 0)  AS revenue
    FROM orders
    WHERE is_delivered = 1
    GROUP BY order_month
)
SELECT
    order_month,
    orders,
    revenue,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY order_month))
          / LAG(revenue) OVER (ORDER BY order_month), 1)        AS revenue_growth_pct,
    SUM(revenue) OVER (ORDER BY order_month)                    AS running_total_revenue
FROM monthly
ORDER BY order_month;
