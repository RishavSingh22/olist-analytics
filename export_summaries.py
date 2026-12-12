import duckdb
from pathlib import Path

out = Path("app/data")
out.mkdir(parents=True, exist_ok=True)
con = duckdb.connect("data/olist.duckdb", read_only=True)

PERIOD = "strftime(o.order_purchase_timestamp, '%Y-%m') BETWEEN '2017-01' AND '2018-08'"

LATEST = """
latest_review AS (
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
)
"""

queries = {}

queries["monthly"] = f"""
WITH order_rev AS (
    SELECT o.order_id,
           strftime(o.order_purchase_timestamp, '%Y-%m') AS month,
           SUM(oi.price) AS items_revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_id, month
)
SELECT month, COUNT(*) AS orders,
       ROUND(SUM(items_revenue), 2) AS revenue,
       ROUND(SUM(items_revenue) / COUNT(*), 2) AS avg_order_value
FROM order_rev
WHERE month BETWEEN '2017-01' AND '2018-08'
GROUP BY month ORDER BY month
"""

queries["daily_nov2017"] = """
SELECT CAST(order_purchase_timestamp AS DATE) AS day, COUNT(*) AS orders
FROM orders
WHERE order_status = 'delivered'
  AND strftime(order_purchase_timestamp, '%Y-%m') = '2017-11'
GROUP BY day ORDER BY day
"""

queries["delivery_buckets"] = f"""
WITH {LATEST},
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
FROM d GROUP BY bucket ORDER BY bucket
"""

queries["state_late"] = f"""
WITH {LATEST},
d AS (
    SELECT o.order_id, c.customer_state,
           date_diff('day', o.order_estimated_delivery_date, o.order_delivered_customer_date) AS days_vs_estimate,
           r.review_score
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN latest_review r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT customer_state, COUNT(*) AS orders,
       ROUND(100.0 * AVG(CASE WHEN days_vs_estimate > 0 THEN 1 ELSE 0 END), 1) AS pct_late,
       ROUND(AVG(CASE WHEN days_vs_estimate > 0 THEN review_score END), 2) AS avg_score_late,
       ROUND(AVG(CASE WHEN days_vs_estimate <= 0 THEN review_score END), 2) AS avg_score_not_late
FROM d GROUP BY customer_state
HAVING COUNT(*) >= 1000
ORDER BY orders DESC
"""

queries["categories"] = f"""
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       COUNT(DISTINCT oi.order_id) AS orders,
       ROUND(SUM(oi.price), 0) AS revenue,
       ROUND(100.0 * SUM(oi.price) / SUM(SUM(oi.price)) OVER (), 1) AS pct_of_revenue,
       ROUND(AVG(oi.price), 1) AS avg_item_price
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name
WHERE o.order_status = 'delivered' AND {PERIOD}
GROUP BY category ORDER BY revenue DESC LIMIT 15
"""

queries["repeat"] = f"""
WITH per_person AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS n_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered' AND {PERIOD}
    GROUP BY c.customer_unique_id
)
SELECT CASE WHEN n_orders >= 3 THEN '3+' ELSE CAST(n_orders AS VARCHAR) END AS orders_per_person,
       COUNT(*) AS people,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_people
FROM per_person GROUP BY orders_per_person ORDER BY orders_per_person
"""

queries["seller_concentration"] = f"""
WITH seller_rev AS (
    SELECT oi.seller_id, SUM(oi.price) AS revenue
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered' AND {PERIOD}
    GROUP BY oi.seller_id
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rnk,
           COUNT(*) OVER () AS n_sellers, SUM(revenue) OVER () AS total
    FROM seller_rev
)
SELECT MAX(n_sellers) AS sellers,
       ROUND(100.0 * SUM(CASE WHEN rnk <= 10 THEN revenue END) / MAX(total), 1) AS pct_top_10_sellers,
       ROUND(100.0 * SUM(CASE WHEN rnk <= CEIL(0.01 * n_sellers) THEN revenue END) / MAX(total), 1) AS pct_top_1pct,
       ROUND(100.0 * SUM(CASE WHEN rnk <= CEIL(0.10 * n_sellers) THEN revenue END) / MAX(total), 1) AS pct_top_10pct,
       ROUND(100.0 * SUM(CASE WHEN rnk > CEIL(0.50 * n_sellers) THEN revenue END) / MAX(total), 1) AS pct_bottom_half
FROM ranked
"""

for name, q in queries.items():
    df = con.execute(q).df()
    df.to_csv(out / f"{name}.csv", index=False)
    print(f"{name}: {len(df)} rows")

m = con.execute(queries["monthly"]).df()
print("monthly revenue total:", round(m["revenue"].sum()))
con.close()