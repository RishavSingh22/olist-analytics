# Olist E-Commerce Analytics (SQL + DuckDB + Streamlit)



Analysis of ~99,000 orders from the Olist Brazilian marketplace (2016–2018), done in SQL with DuckDB and presented in a Streamlit dashboard.



**Live dashboard:** https://olist-analytics-45vg.onrender.com/. It runs on a free tier, so it sleeps when idle and the first load can take about a minute.



## Screenshots

![Overview](docs/screenshots/dashboard-overview.png)

![Delivery vs reviews](docs/screenshots/dashboard-delivery.png)

![Sellers](docs/screenshots/dashboard-sellers.png)

## Questions and findings



All numbers come from delivered orders between 2017-01 and 2018-08 unless stated otherwise. Revenue means the sum of item prices (freight excluded).



1. **A common join mistake inflates revenue.** Joining order items to payments directly repeats each item once per payment row. This gave 13.81M BRL versus the correct 13.22M, an overstatement of about 4.5%. 2,961 orders have more than one payment row.

2. **Growth came from order volume, not bigger orders.** Orders per month rose from about 750 (Jan 2017) to about 6,500. Average order value stayed between 124 and 149 BRL with no trend.

3. **One day stands out.** 2017-11-24 had 1,147 delivered orders, about 2.3x the next-busiest day. This is consistent with Black Friday, but the data cannot prove the cause.

4. **Late delivery is strongly associated with bad reviews.** Orders delivered 8+ days after the estimate average 1.70 stars (79.3% gave 1–2 stars). Orders delivered 7+ days early average 4.31. The gap holds in all 12 states with at least 1,000 orders (1.6–2.3 stars). This is an association, not proof that lateness causes low scores: seller, product category, damaged or wrong items and padded estimates are not ruled out.

5. **Revenue is spread across categories.** The top 5 categories make up 39.8% of revenue. `watches_gifts` ranks 2nd by revenue with about 41% fewer orders than `bed_bath_table`, because of its higher average price.

6. **Few customers come back.** Counted by `customer_unique_id`, 3.0% of customers (2,789 of 93,104) ordered more than once, and they account for 5.5% of revenue.

7. **Seller revenue is concentrated, but no seller dominates.** Of 2,945 active sellers, the top 10% earn 67.0% of revenue and the bottom half earns 3.3%. The largest single seller is 1.7%. Two of the ten largest sellers average below 4.0 stars.



More detail is in [FINDINGS.md](FINDINGS.md).



## Method decisions



- **Per-order revenue is computed before joining**, to avoid the join-multiplication trap in finding 1 (see `sql/04_trap_proof.sql`).

- **Only delivered orders** are used. 8 delivered orders with no delivery date are excluded from delivery-time calculations.

- **Trend period is 2017-01 to 2018-08.** 2016 and Sep–Oct 2018 contain only a handful of orders, which reflects incomplete data, not a collapse.

- **Repeat customers use `customer_unique_id`.** The `customer_id` column is new for every order, so counting by it finds zero repeat buyers.

- **One review per order** (the latest) is used, via `ROW_NUMBER`. Some orders have 2–3 reviews.



## Limitations



- Observational data from one marketplace in one period. Nothing here is causal.

- The repeat rate is based on a short window (about 20 months), so it understates long-term repeat behaviour. Recent customers had less time to come back.

- `customer_unique_id` is imperfect; the same person can appear under different ids.

- Review scores are only available for orders where the customer left a review.

- Category revenue shares are by item, and an order containing several categories is counted in each of them.



## Repository contents



- `sql/` – all queries, numbered in the order the analysis was done

- `load_data.py` – loads the raw CSVs into DuckDB

- `run_sql.py` – small helper to run a `.sql` file and print the result

- `export_summaries.py` – exports the small summary tables the dashboard uses

- `app/streamlit_app.py` – the dashboard

- `app/data/` – the 7 small summary CSVs (aggregates only)

- `FINDINGS.md` – written findings



The raw Olist CSVs are **not** included. To rebuild from scratch, download the dataset from Kaggle (link below), unzip into `data/raw`, then run `load_data.py`, then `export_summaries.py`.



## Run the dashboard locally



```

pip install -r requirements.txt

streamlit run app/streamlit_app.py

```



## Data and license



Data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle, licensed under CC BY-NC-SA 4.0. The summary tables in `app/data/` are derived from it and are shared under the same license (attribution to Olist, non-commercial use, share-alike).

