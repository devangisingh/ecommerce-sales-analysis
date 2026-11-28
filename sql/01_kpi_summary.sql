-- Q1. What are the headline numbers for Jan 2017 - Aug 2018?
-- Revenue = item prices on delivered orders (freight excluded).

SELECT
    COUNT(*)                                                     AS total_orders,
    SUM(is_delivered)                                            AS delivered_orders,
    SUM(CASE WHEN order_status IN ('canceled', 'unavailable')
             THEN 1 ELSE 0 END)                                  AS cancelled_or_unavailable,
    ROUND(SUM(CASE WHEN is_delivered = 1 THEN sales END), 0)     AS revenue,
    ROUND(AVG(CASE WHEN is_delivered = 1 THEN sales END), 2)     AS avg_order_value,
    COUNT(DISTINCT customer_unique_id)                           AS customers,
    ROUND(100.0 * SUM(CASE WHEN is_late = 0 THEN 1 ELSE 0 END)
          / COUNT(is_late), 1)                                   AS on_time_pct,
    ROUND(AVG(review_score), 2)                                  AS avg_review_score
FROM orders;
