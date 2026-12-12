-- how many orders have more than one payment row? (the cause of the trap)
SELECT COUNT(*) AS orders_with_multi_payment_rows
FROM (SELECT order_id FROM order_payments GROUP BY order_id HAVING COUNT(*) > 1);

-- reconciliation: delivered revenue OUTSIDE 2017-01..2018-08
SELECT ROUND(SUM(oi.price), 0) AS outside_period
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND strftime(o.order_purchase_timestamp, '%Y-%m') NOT BETWEEN '2017-01' AND '2018-08';