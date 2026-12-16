# Lesson 16: Databases — SQL Server, Fabric SQL Endpoints & Local Practice

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 6: Advanced Python](../README.md#part-6-advanced-python) › **Lesson 16 of 26**

[⬅️ Previous: Advanced Python for analysts](01_advanced_features.md) · [Next: Interacting with APIs ➡️](03_apis.md)

---
<!-- nav:end -->

## Overview
For analysts in the Microsoft ecosystem, connecting to **SQL Server**, **Azure SQL**, and **Microsoft Fabric** is a daily task. In R you likely used `DBI` + `odbc`. In Python the standard stack is:

- **pyodbc** — the ODBC driver interface.
- **SQLAlchemy** — the engine and connection abstraction.
- **pandas / Polars / PyArrow** — the result formats.

This lesson starts with **SQLite**, which needs no server, so you can practice the entire workflow. Then we move to SQL Server and Fabric.

> **Fabric note:** Fabric exposes several SQL surfaces: the **SQL analytics endpoint** of a Lakehouse, a **Warehouse**, and mirrored databases. They look like SQL Server, but authentication, permissions, and some T-SQL features differ. Always copy the exact connection string from the Fabric portal.

---

## 1. Local practice with SQLite
`sqlite3` is built into Python. Use a temporary file so the database survives multiple connections.

```python
from pathlib import Path
import tempfile

import pandas as pd
from sqlalchemy import create_engine, text

tmp = Path(tempfile.mkdtemp())
db_path = tmp / "research.db"
engine = create_engine(f"sqlite:///{db_path}")

sales = pd.DataFrame({
    "sale_id": [1, 2, 3, 4, 5],
    "region": ["East", "West", "East", "West", "East"],
    "amount": [100.0, 150.0, 90.0, 120.0, 110.0],
})

sales.to_sql("sales", engine, if_exists="replace", index=False)

print(pd.read_sql("SELECT * FROM sales", engine))
```

### Query with parameters
Never build SQL strings with user input. Use bound parameters.

```python
query = text("SELECT region, SUM(amount) AS total FROM sales WHERE amount >= :minimum GROUP BY region")

with engine.connect() as conn:
    result = pd.read_sql(query, conn, params={"minimum": 100})

print(result)
```

### Write results back
```python
summary = pd.read_sql(
    "SELECT region, SUM(amount) AS total, COUNT(*) AS n FROM sales GROUP BY region",
    engine,
)

summary.to_sql("region_summary", engine, if_exists="replace", index=False)
print(pd.read_sql("SELECT * FROM region_summary ORDER BY total DESC", engine))
```

### Chunked reads
For large results, process in chunks instead of loading everything at once.

```python
for chunk in pd.read_sql("SELECT * FROM sales", engine, chunksize=2):
    print("chunk:")
    print(chunk)
```

---

## 2. The R → Python database map
| Task | R (DBI/odbc) | Python (SQLAlchemy) |
| --- | --- | --- |
| Driver | `odbc()` | `pyodbc` |
| Connect | `dbConnect()` | `create_engine()` |
| Query | `dbGetQuery(con, sql)` | `pd.read_sql(sql, engine)` |
| Write | `dbWriteTable(con, name, df)` | `df.to_sql(name, engine)` |
| Chunk | `dbFetch(res, n = 1000)` | `pd.read_sql(sql, engine, chunksize=1000)` |
| Execute DDL | `dbExecute(con, sql)` | `with engine.begin() as conn: conn.execute(text(sql))` |
| Close | `dbDisconnect(con)` | `engine.dispose()` |

---

## 3. Connecting to SQL Server
You need:

1. An ODBC driver installed on the machine (for example, **ODBC Driver 18 for SQL Server**).
2. The `pyodbc` package.
3. A connection string.

### Install the Python driver
```bash
uv add pyodbc sqlalchemy
```

On macOS, the ODBC driver is a separate system package (Homebrew/Microsoft installer). On Windows, install the MSI. On Linux, use the Microsoft package repository.

### Windows integrated authentication
```python
import urllib.parse

from sqlalchemy import create_engine

params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=myserver.database.windows.net;"
    "DATABASE=research;"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
)

try:
    sql_engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
    print("SQL Server engine created")
except Exception as exc:
    sql_engine = None
    print(f"SQL Server driver not available: {exc}")
```

### SQL authentication (username/password)
Do not hard-code credentials. Read them from environment variables or a secret store.

```python
import os
import urllib.parse

user = os.getenv("SQL_USER")
password = os.getenv("SQL_PASSWORD")

params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=myserver.database.windows.net;"
    "DATABASE=research;"
    f"UID={user};PWD={password};"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
)

# Prefer the ODBC connection-string form; it handles special characters safely.
try:
    sql_engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
    print("SQL Server engine created")
except Exception as exc:
    sql_engine = None
    print(f"SQL Server driver not available: {exc}")
```

### Azure AD interactive authentication
This is common for analysts connecting from a laptop. It opens a browser login.

```python
params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=myserver.database.windows.net;"
    "DATABASE=research;"
    "Authentication=ActiveDirectoryInteractive;"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
)

# sql_engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
```

### Service principal / managed identity
For scheduled jobs, use a service principal or managed identity, not an interactive login.

```python
# Service principal (credentials from environment/Key Vault)
params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=myserver.database.windows.net;"
    "DATABASE=research;"
    f"UID={os.getenv('AZURE_CLIENT_ID')};"
    f"PWD={os.getenv('AZURE_CLIENT_SECRET')};"
    "Authentication=ActiveDirectoryServicePrincipal;"
    "Encrypt=yes;"
)

# Managed identity (for Azure-hosted compute)
# params = urllib.parse.quote_plus(
#     "DRIVER={ODBC Driver 18 for SQL Server};"
#     "SERVER=myserver.database.windows.net;"
#     "DATABASE=research;"
#     "Authentication=ActiveDirectoryMsi;"
#     "Encrypt=yes;"
# )
```

### Test the connection
```python
# If a SQL Server engine was created, test it. Otherwise, fall back to the local SQLite engine.
test_engine = sql_engine if "sql_engine" in globals() and sql_engine is not None else engine

try:
    with test_engine.connect() as conn:
        result = pd.read_sql("SELECT * FROM sales LIMIT 5", conn)
    print(result)
except Exception as exc:
    print(f"Could not connect: {exc}")
```

The `LIMIT` clause is SQLite syntax. For SQL Server, use `SELECT TOP 5 ...`. The example deliberately falls back to SQLite so the lesson runs without a server.

The `try/except` is deliberate: the tutorial examples must run without a real SQL Server. In production, do not swallow connection errors silently; log them and fail the job.

---

## 4. pandas, Polars, and PyArrow over SQL
### pandas
```python
pdf = pd.read_sql("SELECT * FROM sales", engine, dtype_backend="pyarrow")
print(pdf.dtypes)
```

`dtype_backend="pyarrow"` returns Arrow-backed pandas dtypes, which preserve types and reduce memory for strings.

### Polars
```python
import polars as pl

try:
    pl_df = pl.read_database("SELECT * FROM sales", connection=engine)
    print(pl_df)
except Exception as exc:
    print(f"Polars database read failed; fall back to pandas: {exc}")
```

For a connection URI, use `pl.read_database_uri`:

```python
# Example shape; connectorx/driver support varies by database.
# pl_df = pl.read_database_uri("SELECT * FROM sales", uri="sqlite:///research.db")
```

Polars' database support depends on the installed engine/connector. For SQL Server, converting a pandas result is often the most predictable route:

```python
pl_from_pandas = pl.from_pandas(pd.read_sql("SELECT * FROM sales", engine))
print(pl_from_pandas)
```

### PyArrow
```python
import pyarrow as pa

arrow_table = pa.Table.from_pandas(
    pd.read_sql("SELECT * FROM sales", engine, dtype_backend="pyarrow"),
    preserve_index=False,
)
print(arrow_table.schema)
```

For high-throughput database-to-Arrow transfer, consider **ADBC** drivers (`adbc_driver_sqlserver`, `adbc_driver_snowflake`, etc.). ADBC avoids some pandas/ODBC overhead and returns Arrow directly.

---

## 5. Microsoft Fabric SQL surfaces
Fabric is not one database. It has several SQL-accessible surfaces:

| Surface | What it is | Best for |
| --- | --- | --- |
| **Lakehouse SQL analytics endpoint** | Read-only T-SQL over Delta tables in a Lakehouse | Ad-hoc SQL, Power BI DirectQuery, exploration |
| **Warehouse** | A T-SQL warehouse with its own storage | Governed relational models, multi-table SQL |
| **Mirrored database** | A read-only replica of an external database (SQL Server, Snowflake, etc.) | Near-real-time analytics without ETL |
| **Eventhouse / KQL** | Real-time analytics over streaming data | Time-series and telemetry |

### Connection string
Copy the connection string from the Fabric item:

1. Open the Lakehouse or Warehouse in Fabric.
2. Choose **Settings** → **SQL connection string** (wording varies by item).
3. Copy the server and database names.

Use the same SQLAlchemy pattern:

```python
import os
import urllib.parse
from sqlalchemy import create_engine

server = os.getenv("FABRIC_SQL_SERVER", "<workspace>.datawarehouse.fabric.microsoft.com")
database = os.getenv("FABRIC_SQL_DATABASE", "<warehouse-or-lakehouse>")

params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={server};"
    f"DATABASE={database};"
    "Authentication=ActiveDirectoryInteractive;"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
)

# fabric_engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
```

> **Accuracy note:** Fabric server names and authentication options change. The portal's connection string is the source of truth. Do not copy an old `*.pbidedicated.windows.net` endpoint from a Synapse tutorial; Fabric uses `*.fabric.microsoft.com` endpoints.

### Querying a Lakehouse SQL endpoint
```python
try:
    with fabric_engine.connect() as conn:
        top = pd.read_sql("SELECT TOP 100 * FROM dbo.sales", conn, dtype_backend="pyarrow")
    print(top)
except Exception as exc:
    print(f"Fabric SQL endpoint example skipped: {exc}")
```

The SQL analytics endpoint is **read-only**. To write, use Spark/Delta, a Warehouse `INSERT`, or a Fabric pipeline.

### Fabric notebooks and authentication
Inside a Fabric notebook, you can get a token for Azure SQL/Fabric SQL:

```python
try:
    import notebookutils
    token = notebookutils.credentials.getToken("https://database.windows.net/")
    print("Got a token:", token is not None)
except Exception as exc:
    print(f"notebookutils is only available in Fabric: {exc}")
```

Passing the token to `pyodbc` requires `attrs_before={1256: token}` (the access-token attribute). Many teams instead use a service principal or managed identity via SQLAlchemy. Choose one pattern and document it.

---

## 6. Writing data to a Warehouse vs. a Lakehouse
| Destination | How to write | Notes |
| --- | --- | --- |
| Lakehouse `Tables/` | Spark `write.format("delta").saveAsTable(...)` | Managed Delta table; best for Power BI Direct Lake |
| Lakehouse `Files/` | `df.write_parquet(...)` / `write_delta(...)` | Raw or curated files; not automatically a SQL table |
| Warehouse | `df.to_sql(...)` or `INSERT` | T-SQL tables; transactional; not Delta |
| Fabric pipeline | Copy activity / notebook activity | Orchestration and scheduling |
| Power BI | Direct Lake on Delta, or DirectQuery on SQL | Choose based on latency and model design |

### pandas to Warehouse
```python
# Only run against a real Warehouse; SQLite is used here for the runnable path.
summary.to_sql("region_summary", engine, if_exists="replace", index=False)
print("Rows written:", len(summary))
```

### Spark to Lakehouse
```python
# Inside a Fabric notebook
try:
    spark_df = spark.createDataFrame(summary)
    spark_df.write.format("delta").mode("overwrite").saveAsTable("gold_region_summary")
    print("Wrote Delta table")
except NameError:
    print("Spark is only available inside a Fabric notebook.")
```

---

## 7. Security and performance
### Security
- Never commit credentials. Use environment variables, Key Vault, or `notebookutils.credentials`.
- Use the least-privileged account.
- Prefer service principals/managed identities for scheduled jobs.
- Use `Encrypt=yes` and validate certificates; do not disable TLS to "make it work."
- Audit who can read the Lakehouse/Warehouse and the semantic model.

### Performance
| Issue | Fix |
| --- | --- |
| `SELECT *` on a huge table | Select only needed columns |
| Pulling millions of rows to pandas | Aggregate/filter in SQL or Spark |
| Slow repeated queries | Create views, indexes (Warehouse), or gold tables |
| Python loops over rows | Set-based SQL or vectorized DataFrame operations |
| ODBC overhead | Use ADBC or Arrow-backed reads where possible |
| Encoding issues | Specify UTF-8; check collation |

```python
# Aggregate in SQL, not in Python, when the table is large.
query = """
SELECT region,
       COUNT(*) AS n,
       AVG(amount) AS mean_amount
FROM sales
GROUP BY region
ORDER BY mean_amount DESC
"""
print(pd.read_sql(query, engine, dtype_backend="pyarrow"))
```

---

## 8. R → Fabric map
| Need | R | Python/Fabric |
| --- | --- | --- |
| Connect to SQL Server | `odbc::dbConnect(odbc(), ...)` | `create_engine("mssql+pyodbc://...")` |
| Query | `dbGetQuery()` | `pd.read_sql()` / `pl.read_database()` |
| Write | `dbWriteTable()` | `df.to_sql()` / Spark Delta write |
| Lakehouse Delta | `sparklyr` / `arrow` | Spark, `deltalake`, Polars `read_delta` |
| Power BI model | `powerbiR` / XMLA | Semantic Link (`sempy`) / XMLA |
| Scheduling | cron / Airflow | Fabric Data Pipelines |

---

## 🏆 Challenge Exercise: The SQL Roundtrip
1. Ensure you have access to a SQL Server/Fabric SQL endpoint, or use the local SQLite database.
2. Create an engine for your database.
3. Upload a small DataFrame to a table named `stg_sales`.
4. Write a SQL query that calculates total and average sales by region.
5. Use `pd.read_sql()` with `dtype_backend="pyarrow"` to bring the result back.
6. Convert the result to Polars and print the schema.
7. **Fabric bonus:** connect to a Lakehouse SQL analytics endpoint, query a Delta table, and compare the row count with `spark.table(...).count()`.
8. **Discussion:** when would you use a Warehouse instead of a Lakehouse SQL endpoint? When would you avoid SQL entirely and use Spark/Delta?

---

<!-- footer-nav:start -->
[⬅️ Previous: Advanced Python for analysts](01_advanced_features.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Interacting with APIs ➡️](03_apis.md)
<!-- footer-nav:end -->
