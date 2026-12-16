# Lesson 24: Microsoft Fabric for Data Engineering

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 8: Sharing and Microsoft Fabric](../README.md#part-8-sharing-and-microsoft-fabric) › **Lesson 24 of 26**

[⬅️ Previous: Reproducible reporting with Quarto](01_quarto.md) · [Next: Power BI for Python analysts ➡️](03_powerbi.md)

---
<!-- nav:end -->

## Overview
**Microsoft Fabric** is an integrated analytics platform built on **OneLake**. It combines data engineering (Spark, Lakehouses, pipelines), data warehousing (T-SQL), real-time analytics, data science, and Power BI in one tenant and one permission model.

For an R analyst, the important shift is architectural:

| Old habit | Fabric pattern |
| --- | --- |
| CSV on a shared drive | Files in OneLake, governed by workspace permissions |
| Local R scripts | Notebooks + pipelines on schedules |
| One-off SQL Server tables | Delta tables in a Lakehouse, or a Warehouse |
| Email a PDF | Power BI report on a semantic model |

This lesson focuses on the **data-engineering layer**: Lakehouses, Delta, notebooks, `notebookutils`, and pipelines. Lesson 25 covers Power BI.

> **Version note:** Fabric changes frequently. Verify menu names and API versions against current Microsoft documentation. The concepts below are stable.

---

## 1. The Fabric building blocks
| Item | What it is | Use it for |
| --- | --- | --- |
| **Workspace** | A container for items and permissions | One per team/project |
| **Lakehouse** | `Files/` + `Tables/` backed by OneLake | Raw and curated data for Spark/Python |
| **Warehouse** | A T-SQL database with its own storage | Governed relational models |
| **Notebook** | Jupyter-compatible Spark/Python environment | ETL, analysis, ML |
| **Data pipeline** | Orchestration (copy, notebook, schedule) | Scheduled production runs |
| **Environment** | Pinned libraries and Spark settings | Reproducible notebook runtimes |
| **Semantic model** | Power BI model (formerly dataset) | Reporting layer |
| **Eventhouse** | Real-time/KQL analytics | Streaming telemetry |

### The Lakehouse layout
```text
MyLakehouse/
  Files/            # unmanaged files: CSV, JSON, images, Parquet
    raw/
      census_2024.csv
    reports/
      quarterly.html
  Tables/           # managed Delta tables, queryable as SQL
    bronze_census/
    silver_census/
    gold_county_summary/
```

- **`Files/`** stores arbitrary files. A Parquet file there is just a file; it is not automatically a SQL table.
- **`Tables/`** stores **Delta Lake** tables. They appear in the Lakehouse SQL analytics endpoint and can be read by Power BI Direct Lake.

### Medallion architecture
| Layer | Content | Typical operation |
| --- | --- | --- |
| **Bronze** | Raw ingestion, append-only | Copy/parse source files |
| **Silver** | Cleaned, typed, deduplicated | Filter, cast, join, validate |
| **Gold** | Business-level aggregates | Serve to Power BI |

Keep the layers as separate tables (`bronze_*`, `silver_*`, `gold_*`) so you can rebuild downstream layers without re-ingesting.

---

## 2. Notebooks in Fabric
A Fabric notebook is a Jupyter notebook with Spark and platform integrations.

| Feature | Local Jupyter | Fabric notebook |
| --- | --- | --- |
| Compute | Your CPU | Spark pool (driver + executors) |
| Default language | Python | PySpark, but `%%python` and pandas work |
| File paths | `./data.csv` | `Files/...`, `Tables/...`, or `abfss://...` |
| Libraries | `pip install` | `%pip install` or a Fabric Environment |
| Secrets | `.env` | `notebookutils.credentials.getSecret` |
| Orchestration | cron | Data pipelines, schedules |

### Magic commands
```python
# Install packages for the current session
# %pip install polars

# Run a cell as Python (driver-side) instead of PySpark
# %%python

# Show the default Lakehouse path
# %ls /lakehouse/default/
```

In Fabric, `/lakehouse/default/` is the mounted default Lakehouse. `Files/` and `Tables/` appear beneath it.

### Read and write local-style paths
```python
from pathlib import Path
import tempfile

import pandas as pd

base = Path("/lakehouse/default")  # inside Fabric
if not base.exists():
    base = Path(tempfile.mkdtemp())  # local fallback for this tutorial

files = base / "Files"
tables = base / "Tables"
(files / "raw").mkdir(parents=True, exist_ok=True)
tables.mkdir(parents=True, exist_ok=True)

df = pd.DataFrame({
    "county": ["A", "B", "C"],
    "population": [10_000, 25_000, 7_500],
    "year": [2024, 2024, 2024],
})

df.to_csv(files / "raw" / "county_population.csv", index=False)
print(df)
```

(When run locally, this writes into a temporary directory, which is fine for practice. Inside Fabric it writes to the default Lakehouse.)

---

## 3. Delta Lake: the storage format that matters
**Delta Lake** is Parquet files plus a `_delta_log/` transaction log. It provides ACID transactions, schema enforcement, time travel, and efficient incremental reads.

| Feature | Why analysts care |
| --- | --- |
| ACID writes | A failed job does not leave a half-written table |
| Schema enforcement | Bad types fail early instead of corrupting a report |
| Time travel | Reproduce "the table as of last Monday" |
| `MERGE`/upsert | Update changed rows without rewriting everything |
| Unified batch/streaming | Same table for both |

### Important: Delta is not "just Parquet"
`pd.read_parquet("Tables/my_table")` does **not** understand the Delta log and will fail or give wrong results if you point it at the table directory. Use one of:

- Spark: `spark.read.format("delta").load(path)` or `spark.table("name")`
- `deltalake` (the `deltalake` Python package): `DeltaTable(path).to_pandas()`
- Polars: `pl.read_delta(path)` (requires the `deltalake`/delta feature)
- The Lakehouse SQL analytics endpoint via T-SQL

### Write Delta with pandas + `deltalake` (small/medium data)
```python
from pathlib import Path

try:
    from deltalake import write_deltalake

    table_path = str(tables / "bronze_county_population")
    write_deltalake(table_path, df, mode="overwrite")
    print("Wrote Delta table:", table_path)
except ImportError:
    print("Install 'deltalake' locally; it is built in to Fabric Spark.")
except Exception as exc:
    print(f"Delta write skipped: {exc}")
```

### Write Delta with Spark (production path)
```python
try:
    spark_df = spark.createDataFrame(df)
    (
        spark_df.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable("bronze_county_population")
    )
    print("Wrote managed Delta table")
except NameError:
    print("Spark is only available in a Fabric/Spark environment.")
```

### Write with Polars
```python
import polars as pl

df_pl = pl.from_pandas(df)

try:
    df_pl.write_delta(str(tables / "bronze_county_population_pl"), mode="overwrite")
    print("Wrote Delta table from Polars")
except Exception as exc:
    print(f"Polars Delta write skipped: {exc}")
```

Polars' Delta support depends on the installed `deltalake` backend and version. In Fabric, Spark remains the most predictable writer.

### Read Delta
```python
try:
    from deltalake import DeltaTable

    table = DeltaTable(str(tables / "bronze_county_population"))
    print(table.to_pandas())
except Exception as exc:
    print(f"Delta read skipped: {exc}")
```

### Time travel
```python
try:
    history = DeltaTable(str(tables / "bronze_county_population")).history()
    print(history[:3])

    version_zero = DeltaTable(str(tables / "bronze_county_population"), version=0)
    print(version_zero.to_pandas())
except Exception as exc:
    print(f"Time travel skipped: {exc}")
```

---

## 4. `notebookutils`: the Fabric utility belt
`notebookutils` replaces the older `mssparkutils`. It provides file operations, credentials, notebook orchestration, and workspace access.

| Namespace | Use |
| --- | --- |
| `notebookutils.fs` | List, copy, move, mount files |
| `notebookutils.credentials` | Get secrets and tokens |
| `notebookutils.notebook` | Run another notebook and pass parameters |
| `notebookutils.lakehouse` | Lakehouse metadata |
| `notebookutils.runtime` | Runtime context |

### Secrets
```python
try:
    import notebookutils

    secret = notebookutils.credentials.getSecret(
        "https://my-key-vault.vault.azure.net/",
        "sql-password",
    )
    print("Secret retrieved:", secret is not None)
except Exception as exc:
    print(f"notebookutils is only available in Fabric: {exc}")
```

Never print the secret value itself.

### Run a child notebook
```python
try:
    result = notebookutils.notebook.run(
        "ingest_census",
        timeout=3600,
        arguments={"year": "2024", "region": "North"},
    )
    print("Child notebook finished:", result)
except Exception as exc:
    print(f"notebookutils.notebook.run skipped: {exc}")
```

This is how pipelines chain parameterized notebooks without duplicating code.

### File operations
```python
try:
    notebookutils.fs.ls("Files/raw")
    notebookutils.fs.cp("Files/raw/county_population.csv", "Files/archive/county_population.csv")
    print("File operations completed")
except Exception as exc:
    print(f"notebookutils.fs skipped: {exc}")
```

`notebookutils` paths are Lakehouse-relative (`Files/...`, `Tables/...`), not POSIX paths.

---

## 5. Pandas, Polars, and PyArrow inside Fabric
Fabric notebooks run Spark by default, but you can still use the DataFrame libraries you know.

| Tool | Best use in Fabric |
| --- | --- |
| **PySpark** | Large distributed transforms, Delta writes |
| **pandas** | Driver-side small/medium data, plotting, scikit-learn |
| **Polars** | Fast single-node transforms on extracted data |
| **PyArrow** | Reading/writing Parquet, zero-copy interchange, Arrow datasets |

### Spark → pandas (collect small results)
```python
try:
    spark_df = spark.table("bronze_county_population")
    pdf = spark_df.limit(1000).toPandas()
    print(pdf.head())
except NameError:
    print("Spark is only available in a Fabric/Spark environment.")
```

`toPandas()` collects to the **driver**. It is fine for a chart or a model extract; it is a mistake for a billion-row table.

### Spark → Arrow (faster exchange)
```python
try:
    arrow_table = spark_df.toPandas().to_numpy()  # simple, but goes through pandas
    # For high-volume exchange, prefer Arrow-optimized Python UDFs or
    # spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")
    print(type(arrow_table))
except NameError:
    print("Spark is only available in a Fabric/Spark environment.")
```

For large extracts, aggregate in Spark first, then collect a small summary.

### PyArrow Parquet in `Files/`
```python
import pyarrow as pa
import pyarrow.parquet as pq

arrow_table = pa.Table.from_pandas(df, preserve_index=False)
parquet_path = files / "raw" / "county_population.parquet"
pq.write_table(arrow_table, parquet_path, compression="snappy")
print(pq.read_table(parquet_path).schema)
```

Parquet in `Files/` is a good landing format for large files. Promote it to `Tables/` as Delta when it needs SQL/Power BI access.

---

## 6. Data pipelines
A **Data pipeline** orchestrates activities:

- **Copy data** from files, databases, or APIs into `Files/`.
- **Notebook** activity to run a Fabric notebook with parameters.
- **Stored procedure** or **script** activity for Warehouse SQL.
- **If/else**, **for each**, and **wait** for control flow.

### A typical medallion pipeline
```text
[Copy: source CSV -> Files/raw]
        |
[Notebook: bronze_ingest]
        |
[Notebook: silver_clean]
        |
[Notebook: gold_aggregate]
        |
[Refresh semantic model]
```

Schedules, retries, and failure notifications are configured on the pipeline, not inside the notebook. Keep orchestration in the pipeline and business logic in notebooks or modules.

### Parameterize the run
Pass a date or region from the pipeline into the notebook. In the notebook, read the parameter:

```python
# Fabric passes parameters as variables when configured.
try:
    run_date = run_date  # noqa: F821 - provided by the pipeline/notebook parameter
except NameError:
    run_date = "2026-01-01"

print("Processing:", run_date)
```

The `try/except` keeps local runs working; in Fabric the value is injected.

---

## 7. Environments and dependencies
Use a **Fabric Environment** to pin libraries for notebooks and Spark jobs.

| Task | Recommendation |
| --- | --- |
| Core data stack | `pandas`, `polars`, `pyarrow`, `deltalake` |
| Statistics/ML | `statsmodels`, `scikit-learn`, `mlflow` |
| Visualization | `matplotlib`, `seaborn`, `plotly` |
| In-notebook install | `%pip install <pkg>` for a quick test only |
| Production | Publish an Environment and attach it to the notebook/pipeline |

`%pip install` is session-scoped and can make a run non-reproducible. For scheduled jobs, bake dependencies into the Environment.

### Spark settings
```python
# Example: enable Arrow for pandas conversions
try:
    spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")
    print("Arrow enabled for Spark conversions")
except NameError:
    print("Spark is only available in a Fabric/Spark environment.")
```

---

## 8. Security and governance
| Concern | Practice |
| --- | --- |
| Workspace access | Use Microsoft Entra groups, not individual grants |
| Data access | Grant read on the Lakehouse, not the whole workspace, where possible |
| Secrets | Key Vault + `notebookutils.credentials.getSecret` |
| Row/column security | Enforce in the Warehouse/semantic model, not only in notebooks |
| Sensitive data | Keep PII out of `Files/` unless the workspace is appropriately restricted |
| Audit | Use Fabric activity logs and pipeline run history |
| Git | Connect the workspace to Azure DevOps/GitHub (Lesson 21) |

**OneLake shortcuts** let you reference data in another Lakehouse, ADLS, or S3 without copying it. Shortcuts inherit the source's governance, so verify permissions before exposing them to a broad workspace.

---

## 9. R → Fabric map
| Need | R ecosystem | Fabric |
| --- | --- | --- |
| Distributed compute | `sparklyr` | Spark notebooks |
| Data lake storage | `arrow`, `s3fs` | OneLake `Files/`, shortcuts |
| Table format | Delta via Spark | Delta in `Tables/` |
| Orchestration | cron, Airflow | Data pipelines |
| Secrets | `keyring`, env vars | Key Vault + `notebookutils` |
| Reporting | R Markdown, Shiny | Power BI, Quarto artifacts |
| Model tracking | `mlflow` R client | Fabric MLflow |

---

## 🏆 Challenge Exercise: Build a Mini Medallion Pipeline
1. Create a small CSV with `county`, `population`, and `year`.
2. In a notebook, write it to `Files/raw/` (use the local fallback when not in Fabric).
3. Read it with pandas, clean it (drop nulls, cast types), and write a **bronze** Delta table.
4. Create a **silver** table that deduplicates on `county` and keeps the latest `year`.
5. Create a **gold** table with total population by year.
6. Read the gold table back and print it.
7. **Bonus:** read an older version of the bronze table with Delta time travel.
8. **Fabric bonus:** create a pipeline that runs the three notebooks in order, with a parameter for the input path.
9. **Discussion:** why should Power BI read the gold table rather than the raw CSV?

---

<!-- footer-nav:start -->
[⬅️ Previous: Reproducible reporting with Quarto](01_quarto.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Power BI for Python analysts ➡️](03_powerbi.md)
<!-- footer-nav:end -->
