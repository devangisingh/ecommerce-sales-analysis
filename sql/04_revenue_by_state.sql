-- Q4. Which states do customers buy from, and how do they rank?

SELECT
    customer_state,
    COUNT(*)                                          AS orders,
    ROUND(SUM(sales), 0)                              AS revenue,
    ROUND(AVG(sales), 2)                              AS avg_order_value,
    ROUND(AVG(freight), 2)                            AS avg_freight,
    RANK() OVER (ORDER BY SUM(sales) DESC)            AS revenue_rank,
    ROUND(100.0 * SUM(sales) / SUM(SUM(sales)) OVER (), 1) AS revenue_share_pct
FROM orders
WHERE is_delivered = 1
GROUP BY customer_state
ORDER BY revenue DESC;
