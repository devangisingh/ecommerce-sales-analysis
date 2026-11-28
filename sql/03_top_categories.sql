-- Q3. Which product categories bring in the most revenue?
-- SUM() OVER () with an empty window gives the grand total, so each
-- category's share can be shown on the same row.

WITH category_sales AS (
    SELECT
        i.category,
        COUNT(DISTINCT i.order_id)  AS orders,
        ROUND(SUM(i.price), 0)      AS revenue,
        ROUND(AVG(i.price), 2)      AS avg_item_price
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.is_delivered = 1
    GROUP BY i.category
)
SELECT
    category,
    orders,
    revenue,
    avg_item_price,
    ROUND(100.0 * revenue / SUM(revenue) OVER (), 1) AS revenue_share_pct
FROM category_sales
ORDER BY revenue DESC
LIMIT 10;
