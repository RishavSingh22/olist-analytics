WITH latest_review AS (
    SELECT order_id, review_score
    FROM (
        SELECT order_id, review_score,
               ROW_NUMBER() OVER (
                   PARTITION BY order_id
                   ORDER BY review_creation_date DESC, review_answer_timestamp DESC
               ) AS rn
        FROM order_reviews
    )
    WHERE rn = 1
),
d AS (
    SELECT o.order_id,
           c.customer_state,
           date_diff('day', o.order_estimated_delivery_date, o.order_delivered_customer_date) AS days_vs_estimate,
           r.review_score
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN latest_review r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT customer_state,
       COUNT(*) AS orders,
       ROUND(100.0 * AVG(CASE WHEN days_vs_estimate > 0 THEN 1 ELSE 0 END), 1) AS pct_late,
       ROUND(AVG(CASE WHEN days_vs_estimate > 0 THEN review_score END), 2) AS avg_score_late,
       ROUND(AVG(CASE WHEN days_vs_estimate <= 0 THEN review_score END), 2) AS avg_score_not_late
FROM d
GROUP BY customer_state
HAVING COUNT(*) >= 1000
ORDER BY orders DESC;