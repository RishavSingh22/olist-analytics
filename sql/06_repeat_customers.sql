SELECT COUNT(*) AS customer_ids_with_2plus_orders_WRONG_WAY
FROM (SELECT customer_id FROM orders GROUP BY customer_id HAVING COUNT(*) > 1);

WITH per_person AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS n_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
      AND strftime(o.order_purchase_timestamp, '%Y-%m') BETWEEN '2017-01' AND '2018-08'
    GROUP BY c.customer_unique_id
)
SELECT n_orders,
       COUNT(*) AS people,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_people
FROM per_person
GROUP BY n_orders
ORDER BY n_orders;

WITH order_rev AS (
    SELECT o.order_id, c.customer_unique_id, SUM(oi.price) AS rev
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND strftime(o.order_purchase_timestamp, '%Y-%m') BETWEEN '2017-01' AND '2018-08'
    GROUP BY o.order_id, c.customer_unique_id
),
person AS (
    SELECT customer_unique_id, COUNT(*) AS n_orders, SUM(rev) AS rev
    FROM order_rev
    GROUP BY customer_unique_id
)
SELECT COUNT(*) AS people,
       SUM(CASE WHEN n_orders >= 2 THEN 1 ELSE 0 END) AS repeat_people,
       ROUND(100.0 * AVG(CASE WHEN n_orders >= 2 THEN 1 ELSE 0 END), 2) AS repeat_rate_pct,
       ROUND(100.0 * SUM(CASE WHEN n_orders >= 2 THEN rev ELSE 0 END) / SUM(rev), 1) AS pct_revenue_from_repeat
FROM person;