-- Q7. How do customers pay, and does it change how much they spend?
-- payment_type in orders is the method that covered most of the order.

SELECT
    payment_type,
    COUNT(*)                                            AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)  AS order_share_pct,
    ROUND(AVG(sales), 2)                                AS avg_order_value,
    ROUND(AVG(payment_installments), 1)                 AS avg_installments
FROM orders
WHERE is_delivered = 1
  AND payment_type IS NOT NULL
GROUP BY payment_type
ORDER BY orders DESC;
