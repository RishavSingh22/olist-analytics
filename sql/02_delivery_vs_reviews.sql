-- how many reviews does each order have?
SELECT n_reviews, COUNT(*) AS orders
FROM (SELECT order_id, COUNT(*) AS n_reviews FROM order_reviews GROUP BY order_id)
GROUP BY n_reviews
ORDER BY n_reviews;

-- delivered orders with no review at all
SELECT COUNT(*) AS delivered_without_review
FROM orders o
LEFT JOIN order_reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered' AND r.order_id IS NULL;

-- score by how late the delivery was vs the estimate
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
           date_diff('day', o.order_estimated_delivery_date, o.order_delivered_customer_date) AS days_vs_estimate,
           r.review_score
    FROM orders o
    JOIN latest_review r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT CASE
           WHEN days_vs_estimate <= -7 THEN '1: 7+ days early'
           WHEN days_vs_estimate <= 0 THEN '2: on time (0-6 days early)'
           WHEN days_vs_estimate <= 3 THEN '3: 1-3 days late'
           WHEN days_vs_estimate <= 7 THEN '4: 4-7 days late'
           ELSE '5: 8+ days late'
       END AS bucket,
       COUNT(*) AS orders,
       ROUND(AVG(review_score), 2) AS avg_score,
       ROUND(100.0 * AVG(CASE WHEN review_score <= 2 THEN 1 ELSE 0 END), 1) AS pct_1_or_2_stars
FROM d
GROUP BY bucket
ORDER BY bucket;