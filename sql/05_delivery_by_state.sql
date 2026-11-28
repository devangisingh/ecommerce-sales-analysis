-- Q5. How fast and how reliable is delivery in each state?
-- Only orders that reached the customer have a delivery time.
-- States with fewer than 100 delivered orders are left out.

SELECT
    customer_state,
    COUNT(*)                                     AS delivered_orders,
    ROUND(AVG(delivery_days), 1)                 AS avg_delivery_days,
    ROUND(100.0 * AVG(is_late), 1)               AS late_pct,
    ROUND(AVG(freight), 2)                       AS avg_freight
FROM orders
WHERE is_late IS NOT NULL
GROUP BY customer_state
HAVING COUNT(*) >= 100
ORDER BY late_pct DESC;
