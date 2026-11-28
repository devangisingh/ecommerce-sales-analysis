-- Q9. How much revenue comes from the biggest sellers?
-- NTILE(10) splits sellers into 10 equal groups by revenue (1 = top 10%).

WITH seller_sales AS (
    SELECT
        i.seller_id,
        SUM(i.price)                AS revenue,
        COUNT(DISTINCT i.order_id)  AS orders,
        AVG(o.review_score)         AS avg_review
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    WHERE o.is_delivered = 1
    GROUP BY i.seller_id
),
ranked AS (
    SELECT *, NTILE(10) OVER (ORDER BY revenue DESC) AS seller_decile
    FROM seller_sales
)
SELECT
    seller_decile,
    COUNT(*)                                                    AS sellers,
    ROUND(SUM(revenue), 0)                                      AS revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1)  AS revenue_share_pct,
    ROUND(AVG(avg_review), 2)                                   AS avg_review_score
FROM ranked
GROUP BY seller_decile
ORDER BY seller_decile;
