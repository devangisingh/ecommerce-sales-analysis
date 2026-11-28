-- Q8. How many customers come back for a second order?
-- customer_unique_id identifies the person; one person can have many orders.

WITH per_customer AS (
    SELECT
        customer_unique_id,
        COUNT(*)     AS orders,
        SUM(sales)   AS revenue
    FROM orders
    WHERE is_delivered = 1
    GROUP BY customer_unique_id
)
SELECT
    CASE WHEN orders = 1 THEN 'One-time' ELSE 'Repeat (2+ orders)' END AS customer_type,
    COUNT(*)                                                    AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)          AS customer_share_pct,
    ROUND(SUM(revenue), 0)                                      AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1)  AS revenue_share_pct
FROM per_customer
GROUP BY customer_type;
