# Findings (Jan 2017 - Aug 2018, delivered orders, revenue = item price excluding freight)



1. Join trap: joining order_items to order_payments overstated revenue by ~4.5% (13.81M vs 13.22M) because 2,961 orders have multiple payment rows and each item gets repeated per payment row.

2. Monthly revenue grew mainly through order volume (750 to ~6,500 orders/month). Average order value stayed between about 124 and 149 with no trend.

3. 2017-11-24 had 1,147 delivered orders, about 2.3x the next best day. Consistent with Black Friday; the dataset cannot prove the cause.

4. Orders delivered 8+ days late averaged 1.70 stars (79.3% gave 1-2 stars) vs 4.31 for orders delivered 7+ days early. The gap holds in all 12 large states. This is an association, not proof of cause.

5. Top 5 categories = 39.8% of revenue. watches_gifts ranks 2nd by revenue with 41% fewer orders than bed_bath_table, because of higher item price (198.7 vs 93.5).

6. 3.0% of customers (2,789 of 93,104) ordered more than once; they produced 5.5% of revenue. Window is short, so this understates the long-run rate.

7. Seller revenue is concentrated: top 10% of sellers (295 of 2,945) earn 67.0% of item revenue; bottom half earn 3.3%. No single seller exceeds 1.7%. Two of the ten largest sellers average below 4.0 stars (3.50 and 3.85).

## 7. Revenue is concentrated in the top sellers, but no single seller dominates

Of 2,945 active sellers, the top 10% earn 67.0% of item revenue and the bottom half earns 3.3%. The biggest single seller is only 1.7% of revenue, and the top 10 together are 13.3%. Two of the ten largest sellers average below 4.0 review stars (3.50 and 3.85), so size does not guarantee quality. This is a concentration pattern, not an "80/20 rule".



Data: Olist Brazilian E-Commerce (Kaggle), CC BY-NC-SA 4.0.

