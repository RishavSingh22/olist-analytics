WITH seller_rev AS (
    SELECT oi.seller_id, SUM(oi.price) AS revenue, COUNT(DISTINCT oi.order_id) AS orders
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
      AND strftime(o.order_purchase_timestamp, '%Y-%m') BETWEEN '2017-01' AND '2018-08'
    GROUP BY oi.seller_id
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rnk,
           COUNT(*) OVER () AS n_sellers,
           SUM(revenue) OVER () AS total
    FROM seller_rev
)
SELECT MAX(n_sellers) AS sellers,
       ROUND(100.0 * SUM(CASE WHEN rnk <= 10 THEN revenue END) / MAX(total), 1) AS pct_top_10_sellers,
       ROUND(100.0 * SUM(CASE WHEN rnk <= CEIL(0.01 * n_sellers) THEN revenue END) / MAX(total), 1) AS pct_top_1pct,
       ROUND(100.0 * SUM(CASE WHEN rnk <= CEIL(0.10 * n_sellers) THEN revenue END) / MAX(total), 1) AS pct_top_10pct,
       ROUND(100.0 * SUM(CASE WHEN rnk > CEIL(0.50 * n_sellers) THEN revenue END) / MAX(total), 1) AS pct_bottom_half
FROM ranked;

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
seller_order AS (
    SELECT oi.seller_id, oi.order_id, SUM(oi.price) AS rev
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
      AND strftime(o.order_purchase_timestamp, '%Y-%m') BETWEEN '2017-01' AND '2018-08'
    GROUP BY oi.seller_id, oi.order_id
)
SELECT so.seller_id,
       COUNT(*) AS orders,
       ROUND(SUM(so.rev), 0) AS revenue,
       ROUND(100.0 * SUM(so.rev) / SUM(SUM(so.rev)) OVER (), 1) AS pct_of_revenue,
       ROUND(AVG(r.review_score), 2) AS avg_score
FROM seller_order so
LEFT JOIN latest_review r ON r.order_id = so.order_id
GROUP BY so.seller_id
ORDER BY revenue DESC
LIMIT 10;