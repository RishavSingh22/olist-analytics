-- TRAP demo: joining items AND payments multiplies rows
SELECT ROUND(SUM(oi.price), 0) AS naive_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN order_payments p ON p.order_id = o.order_id
WHERE o.order_status = 'delivered';

-- correct: items only
SELECT ROUND(SUM(oi.price), 0) AS correct_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered';

-- monthly revenue, one row per order first, then per month
WITH order_rev AS (
    SELECT o.order_id,
           strftime(o.order_purchase_timestamp, '%Y-%m') AS month,
           SUM(oi.price) AS items_revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_id, month
)
SELECT month,
       COUNT(*) AS orders,
       ROUND(SUM(items_revenue), 0) AS revenue,
       ROUND(SUM(items_revenue) / COUNT(*), 2) AS avg_order_value
FROM order_rev
WHERE month BETWEEN '2017-01' AND '2018-08'
GROUP BY month
ORDER BY month;

-- top 5 days by delivered orders (is November 2017 Black Friday?)
SELECT CAST(order_purchase_timestamp AS DATE) AS day, COUNT(*) AS orders
FROM orders
WHERE order_status = 'delivered'
GROUP BY day
ORDER BY orders DESC
LIMIT 5;