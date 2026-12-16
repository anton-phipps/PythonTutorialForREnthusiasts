# Lesson 05: PyArrow, Parquet & the Columnar Foundation

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 2: DataFrames](../README.md#part-2-dataframes) › **Lesson 05 of 26**

[⬅️ Previous: Polars fundamentals](01_polars.md) · [Next: The Data Wrangling Rosetta Stone ➡️](03_rosetta_stone.md)

---
<!-- nav:end -->

## Overview
**PyArrow** is Python's interface to **Apache Arrow**, the columnar in-memory format that underpins pandas, Polars, Spark, DuckDB, Parquet, and Delta Lake. Even if you never call PyArrow directly, you are using it constantly:

- pandas uses Arrow for Parquet I/O and optional Arrow-backed dtypes.
- Polars stores data in Arrow memory.
- Spark uses Arrow to convert between JVM and Python objects.
- Power BI's Direct Lake reads Delta/Parquet, which are Arrow-compatible.
- Fabric's Lakehouse stores Delta tables built from Parquet files.

PyArrow is **not** a replacement for pandas or Polars. It is the shared data layer that makes them interoperable.

> **Fabric note:** In Fabric, Parquet and Delta are the native storage formats. PyArrow is the best tool for inspecting files, reading selected columns, writing partitioned Parquet, and moving data between Spark and Python without unnecessary copies.

---

## 1. The Arrow data model
Arrow has a small set of concepts. Learn these and the rest is straightforward.

| Concept | What it is | R analogue |
| --- | --- | --- |
| `DataType` | A column type (`int64`, `string`, `timestamp[ms]`, `list<int32>`) | `typeof()` / `class()` |
| `Field` | A named, typed column (nullable or not) | A column in a `data.frame` |
| `Schema` | An ordered collection of fields | `names()` + types |
| `Array` | Contiguous values of one type | An atomic vector |
| `ChunkedArray` | A sequence of arrays (chunks) of the same type | A long vector split into pieces |
| `RecordBatch` | A collection of equal-length arrays (a horizontal slice) | A "page" of a data.frame |
| `Table` | A collection of chunked arrays; the main tabular object | A `data.frame` |

### Build a table
```python
import pyarrow as pa

table = pa.table({
    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],
    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],
    "hp": [110, 95, 245, 62, 180, 205, 60, 130],
    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],
    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, None],
    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],
})

print(table)
print(table.schema)
print(table.num_rows, table.num_columns)
```

Notice that Arrow uses `null` for missing values and keeps the type as `double` (not `object`).

### Explicit schemas
For production pipelines, define the schema instead of relying on inference. This catches bad data early and keeps Parquet files consistent.

```python
schema = pa.schema([
    ("model", pa.string()),
    ("cyl", pa.int8()),
    ("hp", pa.int16()),
    ("wt", pa.float32()),
    ("mpg", pa.float64()),
    ("origin", pa.string()),
])

typed_table = pa.Table.from_pylist(table.to_pylist(), schema=schema)
print(typed_table.schema)
```

### Arrays, chunked arrays, and record batches
```python
hp = table["hp"]
print(type(hp))              # ChunkedArray
print(hp.type)

# Combine chunks into a single contiguous array
hp_array = hp.combine_chunks()
print(type(hp_array))        # Array

# A RecordBatch is a horizontal slice with a shared schema
batch = table.to_batches(max_chunksize=3)[0]
print(batch.num_rows, batch.schema)

# A Table can be rebuilt from batches
print(pa.Table.from_batches([batch]))
```

Chunking matters for performance: a chunked array can be processed in parallel and avoids copying when concatenating tables.

---

## 2. Vectorized computation with `pyarrow.compute`
PyArrow provides fast, vectorized functions in `pyarrow.compute` (`pc`). It is not as expressive as Polars, but it is useful for lightweight transformations and for code that must avoid pandas.

```python
import pyarrow.compute as pc

enriched = table.append_column(
    "hp_per_wt", pc.divide(table["hp"], table["wt"])
).append_column(
    "power_class",
    pc.if_else(
        pc.less(table["hp"], 100),
        pa.scalar("low"),
        pc.if_else(pc.less(table["hp"], 200), pa.scalar("medium"), pa.scalar("high")),
    ),
)

print(enriched.select(["model", "hp", "hp_per_wt", "power_class"]))
```

Common functions:

| Task | PyArrow |
| --- | --- |
| Arithmetic | `pc.add`, `pc.subtract`, `pc.multiply`, `pc.divide` |
| Comparison | `pc.equal`, `pc.greater`, `pc.less` |
| Boolean logic | `pc.and_`, `pc.or_`, `pc.invert` |
| Null handling | `pc.fill_null`, `pc.is_null`, `pc.drop_null` |
| Strings | `pc.utf8_upper`, `pc.utf8_lower`, `pc.match_substring`, `pc.split_pattern` |
| Casting | `pc.cast` |
| Aggregation | `pc.sum`, `pc.mean`, `pc.min_max`, `pc.count` |
| Sorting | `pc.sort_indices` |

```python
print(pc.mean(table["hp"]))
print(pc.sum(table["mpg"]))
print(pc.min_max(table["hp"]))
print(pc.utf8_upper(table["model"]))
```

---

## 3. Conversion between pandas, Polars, and Arrow
Conversions are a fact of life. The important question is whether a copy occurs.

```python
import pandas as pd
import polars as pl

# Arrow -> pandas
pdf = table.to_pandas()
print(pdf.dtypes)

# Arrow -> pandas with Arrow-backed dtypes (best for round-trips)
pdf_arrow = table.to_pandas(types_mapper=pd.ArrowDtype)
print(pdf_arrow.dtypes)

# pandas -> Arrow
back_to_arrow = pa.Table.from_pandas(pdf_arrow, preserve_index=False)
print(back_to_arrow.schema)

# Arrow -> Polars
pldf = pl.from_arrow(table)
print(pldf)

# Polars -> Arrow
print(pldf.to_arrow().schema)
```

### Zero-copy rules of thumb
| Conversion | Usually zero-copy? | Notes |
| --- | --- | --- |
| Arrow → Polars | Yes | Polars is Arrow-native |
| Polars → Arrow | Usually | Some types may be copied |
| Arrow → pandas (numeric) | Sometimes | pandas block layout may require a copy |
| Arrow → pandas (strings) | Rarely | pandas object/string dtype differs |
| pandas → Arrow | Rarely | pandas index and object columns need conversion |

Use `pa.Table.from_pandas(..., preserve_index=False)` unless you actually need the index. Preserving a pandas index adds hidden columns and makes downstream schemas confusing.

### Why Arrow-backed pandas dtypes matter
```python
# Convert an existing pandas DataFrame to Arrow-backed dtypes
arrow_typed = pdf.convert_dtypes(dtype_backend="pyarrow")
print(arrow_typed.dtypes)
```

Benefits:
- missing values use `pd.NA` consistently;
- strings are stored efficiently;
- Parquet round-trips preserve types;
- less memory for large string columns.

---

## 4. Parquet: the analytics file format
Parquet is a columnar, compressed, typed file format. It is the default for Fabric Lakehouse `Files/`, Spark, Polars, and pandas intermediate data.

### Write and read
```python
from pathlib import Path
import tempfile

import pyarrow.parquet as pq

tmp = Path(tempfile.mkdtemp())
parquet_path = tmp / "cars.parquet"

pq.write_table(
    typed_table,
    parquet_path,
    compression="zstd",
    row_group_size=100_000,
    write_statistics=True,
)

read_back = pq.read_table(parquet_path)
print(read_back.schema)
print(read_back.num_rows)
```

### Inspect metadata without reading all data
```python
parquet_file = pq.ParquetFile(parquet_path)
metadata = parquet_file.metadata

print("Rows:", metadata.num_rows)
print("Row groups:", metadata.num_row_groups)
print("Created by:", metadata.created_by)
print(metadata.schema)
print(metadata.row_group(0).column(0))
```

Metadata is cheap to read. In a lakehouse with thousands of files, metadata is how engines decide which files and row groups to skip.

### Compression choices
| Codec | Speed | Ratio | Use |
| --- | --- | --- | --- |
| `snappy` | Fast | Moderate | Default for many engines |
| `zstd` | Moderate | Excellent | Best general-purpose choice |
| `gzip` | Slow | Good | Compatibility |
| `lz4` | Very fast | Moderate | Low-latency scans |
| `none` | Fastest | None | Temporary/debug data |

### Projection and row-group pruning
```python
# Read only two columns
subset = pq.read_table(parquet_path, columns=["model", "hp"])
print(subset)

# Read row groups selectively (advanced)
pf = pq.ParquetFile(parquet_path)
first_group = pf.read_row_group(0, columns=["model", "mpg"])
print(first_group)
```

### Iterate in batches (memory-safe)
```python
pf = pq.ParquetFile(parquet_path)
for batch in pf.iter_batches(batch_size=3, columns=["model", "hp"]):
    print(batch.to_pydict())
```

This pattern is essential for files that are larger than memory.

---

## 5. The Dataset API: files, partitions, and pushdown
A **Dataset** is a collection of files with a shared schema. It is how PyArrow reads a folder of Parquet files as one table.

### Write a partitioned dataset
```python
import pyarrow.dataset as ds

dataset_dir = tmp / "cars_dataset"
ds.write_dataset(
    typed_table,
    base_dir=dataset_dir,
    format="parquet",
    partitioning=["origin"],
    partitioning_flavor="hive",
    existing_data_behavior="overwrite_or_ignore",
)

print(sorted(p.name for p in dataset_dir.rglob("*.parquet")))
```

The directory layout looks like:

```text
cars_dataset/
  origin=Japan/part-0.parquet
  origin=USA/part-0.parquet
  origin=Germany/part-0.parquet
  ...
```

### Read with filters and column projection
```python
dataset = ds.dataset(dataset_dir, format="parquet", partitioning="hive")

result = dataset.to_table(
    columns=["model", "hp", "origin"],
    filter=(ds.field("hp") > 100) & (ds.field("origin") == "Japan"),
)
print(result)
```

The filter is applied at the dataset level. PyArrow can skip partitions (for example, only read `origin=Japan`) and row groups whose statistics prove that no row can match.

### Inspect the plan
```python
print(dataset.to_table(columns=["model"], filter=ds.field("hp") > 100).schema)
```

For a deeper look, use the scanner API:

```python
scanner = dataset.scanner(columns=["model", "hp"], filter=ds.field("hp") > 100)
for batch in scanner.to_batches():
    print(batch.num_rows)
```

### Dataset from a list of files
```python
files = [str(p) for p in dataset_dir.rglob("*.parquet")]
multi = ds.dataset(files, format="parquet")
print(multi.to_table(columns=["model"]).num_rows)
```

---

## 6. Arrow IPC and Feather
Arrow IPC is an in-memory/on-disk format for Arrow data. **Feather V2** is Arrow IPC with a conventional file extension. It is faster than CSV and preserves types, but it is not partitioned and not as widely supported as Parquet.

```python
import pyarrow.feather as feather
import pyarrow.ipc as ipc

feather_path = tmp / "cars.feather"
feather.write_feather(typed_table, feather_path, compression="zstd")
print(feather.read_table(feather_path).schema)

ipc_path = tmp / "cars.arrow"
with pa.OSFile(str(ipc_path), "wb") as sink:
    with ipc.new_file(sink, typed_table.schema) as writer:
        writer.write_table(typed_table)

with pa.OSFile(str(ipc_path), "rb") as source:
    with ipc.open_file(source) as reader:
        print(reader.read_all().num_rows)
```

**When to use which:**

| Format | Best for |
| --- | --- |
| Parquet | Analytics, lakehouse storage, long-term |
| Delta | Lakehouse tables with transactions and time travel |
| Arrow IPC / Feather | Fast local interchange between Arrow-aware tools |
| CSV | Human exchange, small data |
| Excel | Human editing, small data |

---

## 7. Filesystems and cloud paths
PyArrow can read and write to local paths and cloud filesystems. In Fabric, you will often use `abfss://` OneLake paths or the local Lakehouse mount.

```python
import pyarrow.fs as fs

# Local filesystem
local = fs.LocalFileSystem()
print(local.get_file_info(str(parquet_path)))

# Cloud filesystems require credentials and optional packages:
# - Azure: adlfs or the Azure SDK
# - S3: s3fs
# - GCS: gcsfs
#
# Example shape (not executed here):
# azure = fs.AzureBlobFileSystem(account_name="...", account_key="...")
# dataset = ds.dataset("abfss://...", filesystem=azure, format="parquet")
```

For OneLake, the simplest Fabric-native path is usually the mounted Lakehouse path inside a notebook (`/lakehouse/default/Files/...`) or a Spark read. Use `notebookutils.credentials.getToken` and `storage_options` when a library needs an explicit token.

### Reading Delta with `deltalake`
Delta is Parquet plus a transaction log. PyArrow alone does not understand the log. Use the `deltalake` package (delta-rs), which returns Arrow tables.

```python
try:
    from deltalake import DeltaTable

    # Example path; replace with a real Lakehouse table.
    dt = DeltaTable("Tables/silver_sales")
    arrow_table = dt.to_pyarrow_table()
    print(arrow_table.schema)
except Exception as exc:
    print(f"Delta example requires deltalake and a real table path: {exc}")
```

---

## 8. PyArrow as a lightweight relational engine
PyArrow has some relational operations, but it is not a full DataFrame library. Use them for simple tasks; use pandas/Polars for complex logic.

```python
# Select and filter
selected = table.select(["model", "origin", "hp"]).filter(pc.greater(table["hp"], 100))
print(selected)

# Sort
indices = pc.sort_indices(table, sort_keys=[("hp", "descending")])
print(table.take(indices).select(["model", "hp"]))

# Group by (simple aggregation)
summary = (
    table.group_by("origin")
    .aggregate([("hp", "mean"), ("hp", "max"), ("model", "count")])
    .sort_by([("hp_mean", "descending")])
)
print(summary)

# Join
countries = pa.table({
    "origin": ["Japan", "USA", "Germany", "Korea", "Sweden"],
    "region": ["Asia", "Americas", "Europe", "Asia", "Europe"],
})
joined = table.join(countries, keys="origin", join_type="left outer")
print(joined.select(["model", "origin", "region"]))
```

### What PyArrow does not do well
- Rich indexing and label alignment (pandas).
- Expressive window functions (Polars).
- Large relational pipelines (DuckDB/Spark).
- Distributed processing (Spark).

Treat PyArrow as the **substrate**, not the primary analysis API.

---

## 9. PyArrow in Microsoft Fabric
| Task | PyArrow approach |
| --- | --- |
| Inspect a Parquet file in `Files/` | `pq.ParquetFile("Files/...")` |
| Read selected columns from many files | `ds.dataset("Files/...", format="parquet").to_table(columns=[...], filter=...)` |
| Write partitioned Parquet | `ds.write_dataset(...)` |
| Convert Spark → Python | `spark_df.toPandas()` uses Arrow under the hood |
| Convert Python → Spark | `spark.createDataFrame(pdf)` uses Arrow |
| Read Delta | `deltalake.DeltaTable(...).to_pyarrow_table()` |
| Feed a model or chart | Convert to pandas/Polars/NumPy after filtering |

```python
# Inside a Fabric notebook, this pattern avoids collecting the full table.
try:
    spark_df = spark.table("silver_sales")
    arrow_batches = spark_df.toArrow()   # not available in all Spark versions
except Exception:
    print("Use spark_df.toPandas() for small results, or write Parquet and read with PyArrow.")
```

> **Accuracy note:** Spark's Python API does not expose a universal `toArrow()` method. The portable pattern is `toPandas()` (Arrow-accelerated) for small results, or `spark_df.write.parquet(...)` and then `pq.read_table(...)` / `ds.dataset(...)` for larger data. The guarded block above reflects that most Fabric environments use `toPandas()`.

### A robust Fabric pattern
```python
from pathlib import Path

# 1. Spark does the heavy lifting and writes Parquet.
try:
    spark_df = spark.table("silver_sales").filter("amount > 0")
    output = "Files/curated/sales_positive"
    spark_df.write.mode("overwrite").parquet(output)
except NameError:
    output = None
    print("Spark is not available locally.")

# 2. PyArrow reads only the columns needed for the final analysis.
if output:
    import pyarrow.dataset as ds
    dataset = ds.dataset(output, format="parquet")
    arrow_table = dataset.to_table(columns=["sale_id", "amount"])
    print(arrow_table.num_rows)
```

This pattern is common in Fabric: **Spark for scale, Arrow for the last mile**.

---

## 10. Choosing the right tool
| Need | Use |
| --- | --- |
| Tidyverse-like data manipulation with maximum package compatibility | pandas |
| Fast single-node expressions, lazy Parquet/Delta scans | Polars |
| File formats, schemas, zero-copy interchange, Parquet datasets | PyArrow |
| SQL over files and DataFrames | DuckDB |
| Distributed processing in OneLake | Spark |
| Interactive dashboards | Power BI (Direct Lake) |

A practical Fabric pipeline:

```text
OneLake Delta (bronze)
   → Spark (clean/validate)
   → Delta (silver)
   → Polars/pandas (feature engineering on an extract)
   → Parquet/Delta (gold)
   → Power BI Direct Lake
```

PyArrow is the glue at every boundary.

---

## 🏆 Challenge Exercise: The Parquet Detective
1. Write the `cars` table to a partitioned Parquet dataset partitioned by `origin`.
2. Use `pyarrow.dataset` to read only `model`, `hp`, and `origin` for cars with `hp > 100`.
3. Inspect the Parquet metadata: how many row groups exist? What compression codec was used?
4. Read the dataset in batches of 2 rows and print each batch.
5. Convert the filtered table to pandas with Arrow-backed dtypes, then to Polars.
6. **Fabric bonus:** in a Fabric notebook, write a Spark DataFrame to `Files/curated/` as Parquet, then read it with `pyarrow.dataset` and compare the row count with `spark.read.parquet(...).count()`.

**Discussion:** Why is reading a folder of Parquet files with `ds.dataset(..., partitioning="hive")` usually faster than reading each file with `pd.read_parquet` in a loop?

---

<!-- footer-nav:start -->
[⬅️ Previous: Polars fundamentals](01_polars.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: The Data Wrangling Rosetta Stone ➡️](03_rosetta_stone.md)
<!-- footer-nav:end -->
