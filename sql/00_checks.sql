-- column types of orders
DESCRIBE orders;

-- how many orders in each status
SELECT order_status, COUNT(*) AS n
FROM orders
GROUP BY order_status
ORDER BY n DESC;

-- date range of purchases
SELECT MIN(order_purchase_timestamp) AS first_order,
       MAX(order_purchase_timestamp) AS last_order
FROM orders;

-- customers vs unique customers
SELECT COUNT(*) AS customer_rows,
       COUNT(DISTINCT customer_unique_id) AS unique_people
FROM customers;

-- delivered orders with no delivery date
SELECT COUNT(*) AS delivered_but_no_date
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NULL;

-- orders per month (look for odd months at the start and end)
SELECT strftime(order_purchase_timestamp, '%Y-%m') AS month,
       COUNT(*) AS orders
FROM orders
GROUP BY month
ORDER BY month;