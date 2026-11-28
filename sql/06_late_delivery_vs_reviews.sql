-- Q6. Do late deliveries lead to worse reviews?
-- CASE groups orders by how early or late they arrived.

SELECT
    CASE
        WHEN days_vs_estimate <= -7 THEN '1. A week or more early'
        WHEN days_vs_estimate <=  0 THEN '2. On time (0-6 days early)'
        WHEN days_vs_estimate <=  3 THEN '3. 1-3 days late'
        WHEN days_vs_estimate <=  7 THEN '4. 4-7 days late'
        ELSE                             '5. More than a week late'
    END                                                         AS delivery_group,
    COUNT(*)                                                    AS orders,
    ROUND(AVG(review_score), 2)                                 AS avg_review_score,
    ROUND(100.0 * AVG(CASE WHEN review_score <= 2 THEN 1.0 ELSE 0 END), 1) AS bad_review_pct
FROM orders
WHERE days_vs_estimate IS NOT NULL
  AND review_score IS NOT NULL
GROUP BY delivery_group
ORDER BY delivery_group;
