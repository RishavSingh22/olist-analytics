SELECT oi.order_id,
       COUNT(DISTINCT p.payment_sequential) AS payment_rows,
       COUNT(DISTINCT oi.order_item_id) AS items,
       COUNT(*) AS joined_rows,
       SUM(oi.price) AS joined_sum,
       (SELECT SUM(x.price) FROM order_items x WHERE x.order_id = oi.order_id) AS true_items_sum
FROM order_items oi
JOIN order_payments p ON p.order_id = oi.order_id
GROUP BY oi.order_id
HAVING COUNT(DISTINCT p.payment_sequential) >= 2
ORDER BY oi.order_id
LIMIT 5;