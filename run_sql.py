import sys
import duckdb
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 50)
pd.set_option("display.max_rows", 100)

sql_file = sys.argv[1]
text = open(sql_file, encoding="utf-8").read()
con = duckdb.connect("data/olist.duckdb", read_only=True)

for stmt in text.split(";"):
    if not stmt.strip():
        continue
    print("-" * 70)
    print(stmt.strip())
    print()
    print(con.execute(stmt).df().to_string(index=False))
    print()