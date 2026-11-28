-- Q10. When do customers shop? Orders by weekday and time of day.

SELECT
    order_weekday,
    SUM(CASE WHEN order_hour BETWEEN  0 AND  5 THEN 1 ELSE 0 END) AS night_0_6,
    SUM(CASE WHEN order_hour BETWEEN  6 AND 11 THEN 1 ELSE 0 END) AS morning_6_12,
    SUM(CASE WHEN order_hour BETWEEN 12 AND 17 THEN 1 ELSE 0 END) AS afternoon_12_18,
    SUM(CASE WHEN order_hour BETWEEN 18 AND 23 THEN 1 ELSE 0 END) AS evening_18_24,
    COUNT(*)                                                      AS total_orders
FROM orders
GROUP BY order_weekday
ORDER BY CASE order_weekday
    WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3
    WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 ELSE 7 END;
