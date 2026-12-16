# Lesson 04: Polars Fundamentals

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 2: DataFrames](../README.md#part-2-dataframes) › **Lesson 04 of 26**

[⬅️ Previous: pandas fundamentals](00_pandas.md) · [Next: PyArrow, Parquet & columnar data ➡️](02_pyarrow.md)

---
<!-- nav:end -->

## Overview
**Polars** is a modern DataFrame library written in Rust and built on Apache Arrow. It is designed for fast, memory-efficient, single-machine analytics. For many R users it feels **more** like dplyr than pandas does:

- Expressions are explicit and composable.
- The API is strict about types and nulls.
- Lazy evaluation and query optimization are first-class.
- Multi-threaded execution is the default.

Polars is **not** a distributed engine. In Fabric, it is excellent for driver-side transforms, Parquet/Delta exploration, and feature engineering on data that fits on one node. Use Spark when the data does not.

---

## 1. Setup and the two execution modes
```python
import numpy as np
import polars as pl

cars = pl.DataFrame({
    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],
    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],
    "hp": [110, 95, 245, 62, 180, 205, 60, 130],
    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],
    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, None],
    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],
})

print(cars)
print(cars.schema)
print(cars.shape)
print(cars.describe())
```

Polars has two modes:

| Mode | Object | When to use |
| --- | --- | --- |
| Eager | `pl.DataFrame` | Small data, exploration, final results |
| Lazy | `pl.LazyFrame` | Files, pipelines, large data, optimization |

```python
# Eager: executes immediately
eager = cars.filter(pl.col("cyl") == 4)
print(eager)

# Lazy: builds a query plan; nothing runs until collect()
lazy = (
    pl.scan_parquet("cars.parquet")   # example path
    .filter(pl.col("cyl") == 4)
    .select(["model", "hp", "mpg"])
)
# print(lazy.explain())               # inspect the optimized plan
# result = lazy.collect()
```

The lazy path is one of Polars' biggest advantages: filters and column selections are pushed down to the file reader, so you only read what you need. We will create a real Parquet file below.

---

## 2. Expressions: the core idea
An **expression** describes a computation without running it. You build expressions with `pl.col()`, `pl.lit()`, and functions such as `pl.when()`.

```python
expr = (pl.col("hp") / pl.col("wt")).alias("hp_per_wt")

result = cars.with_columns(expr).select(["model", "hp", "wt", "hp_per_wt"])
result
```

An expression can be reused across columns and dataframes:

```python
standardize = (pl.col("hp") - pl.col("hp").mean()) / pl.col("hp").std()
cars.with_columns(standardize.alias("hp_z"))
```

| Need | Polars expression |
| --- | --- |
| Reference a column | `pl.col("hp")` |
| A constant | `pl.lit(10)` |
| Conditional | `pl.when(...).then(...).otherwise(...)` |
| Alias | `.alias("name")` |
| Cast | `.cast(pl.Float64)` |
| Null handling | `.fill_null()`, `.drop_nulls()` |
| Aggregate | `.mean()`, `.sum()`, `.count()` |

---

## 3. Selecting, filtering, and creating columns
```python
# Select columns
print(cars.select(["model", "mpg"]))

# Select by pattern
print(cars.select(pl.col("^.*p$")))  # columns ending in "p"

# Filter rows
print(cars.filter(pl.col("cyl") == 4))
print(cars.filter((pl.col("cyl") == 4) & (pl.col("mpg") > 20)))

# Multiple boolean conditions with is_in
print(cars.filter(pl.col("origin").is_in(["Japan", "Germany"])))

# Create/overwrite columns
enriched = cars.with_columns(
    hp_per_wt=(pl.col("hp") / pl.col("wt")),
    efficient=(pl.col("mpg") >= 20),
    model_upper=pl.col("model").str.to_uppercase(),
)
print(enriched)
```

### Conditional logic (`case_when`)
```python
cars.with_columns(
    pl.when(pl.col("hp") < 100)
      .then(pl.lit("low"))
      .when(pl.col("hp") < 200)
      .then(pl.lit("medium"))
      .otherwise(pl.lit("high"))
      .alias("power_class")
).select(["model", "hp", "power_class"])
```

### Null handling
```python
print(cars.null_count())

filled = cars.with_columns(
    mpg=pl.col("mpg").fill_null(pl.col("mpg").median()),
    origin=pl.col("origin").fill_null("Unknown"),
)
print(filled)

# Drop rows with any null
print(cars.drop_nulls())

# Drop only if specific columns are null
print(cars.drop_nulls(subset=["mpg"]))
```

Polars distinguishes `null` (missing value) from `NaN` (floating-point "not a number"). Use `.is_null()` and `.is_nan()` deliberately.

---

## 4. Grouping and aggregation
```python
summary = (
    cars
    .group_by("cyl")
    .agg(
        n=pl.len(),
        mean_mpg=pl.col("mpg").mean(),
        max_hp=pl.col("hp").max(),
        min_wt=pl.col("wt").min(),
    )
    .sort("cyl")
)
print(summary)
```

### Multiple keys and expressions
```python
cars.group_by(["origin", "cyl"]).agg(
    n=pl.len(),
    mean_hp=pl.col("hp").mean(),
    models=pl.col("model").sort().implode(),
).sort(["origin", "cyl"])
```

### `over()`: window functions without collapsing rows
In dplyr, `group_by()` + `mutate()` keeps every row. In Polars, use `.over()`:

```python
cars.with_columns(
    cyl_mean_hp=pl.col("hp").mean().over("cyl"),
    hp_vs_cyl=pl.col("hp") - pl.col("hp").mean().over("cyl"),
    rank_in_cyl=pl.col("hp").rank(descending=True).over("cyl"),
).select(["model", "cyl", "hp", "cyl_mean_hp", "hp_vs_cyl", "rank_in_cyl"])
```

### Rolling and cumulative calculations
```python
ts = pl.DataFrame({
    "month": pl.date_range(
        start=pl.date(2024, 1, 1),
        end=pl.date(2024, 6, 1),
        interval="1mo",
        eager=True,
    ),
    "value": [10, 12, 11, 15, 14, 18],
})

ts.with_columns(
    prev=pl.col("value").shift(1),
    change=pl.col("value").diff(),
    rolling_mean=pl.col("value").rolling_mean(window_size=3),
    cumulative=pl.col("value").cum_sum(),
)
```

---

## 5. Joins and concatenation
```python
models = pl.DataFrame({
    "model": ["mazda", "honda", "ford", "tesla"],
    "brand_country": ["Japan", "Japan", "USA", "USA"],
})

joined = cars.join(models, on="model", how="left", validate="m:1")
print(joined)

# Anti-join: rows in cars with no match in models
print(cars.join(models, on="model", how="anti"))

# Semi-join: rows in cars that have a match
print(cars.join(models, on="model", how="semi"))
```

Join strategies:

| `how` | Meaning |
| --- | --- |
| `"inner"` | Keep matching keys only |
| `"left"` | Keep all left rows |
| `"right"` | Keep all right rows |
| `"full"` | Keep all rows |
| `"semi"` | Keep left rows with a match (no right columns) |
| `"anti"` | Keep left rows without a match |

### As-of joins
As-of joins are ideal for time-series data (for example, matching each transaction to the most recent price).

```python
trades = pl.DataFrame({
    "time": [1, 4, 7, 10],
    "price": [100.0, 101.0, 99.0, 102.0],
}).sort("time")

quotes = pl.DataFrame({
    "time": [0, 3, 6, 9],
    "quote": [99.5, 100.5, 99.5, 101.5],
}).sort("time")

trades.join_asof(quotes, on="time", strategy="backward")
```

### Concatenation
```python
part_a = cars.head(4)
part_b = cars.tail(4)
stacked = pl.concat([part_a, part_b], how="vertical")
print(stacked)

# Horizontal concatenation (same row count)
pl.concat([cars.select("model"), cars.select("hp")], how="horizontal")
```

---

## 6. Reshaping
### Long → wide (`pivot`)
```python
long = pl.DataFrame({
    "id": [1, 1, 1, 2, 2, 2],
    "month": ["Jan", "Feb", "Mar", "Jan", "Feb", "Mar"],
    "temperature": [10.0, 15.0, 12.0, 20.0, 25.0, 22.0],
})

wide = long.pivot(on="month", index="id", values="temperature")
print(wide)
```

### Wide → long (`unpivot`)
```python
wide.unpivot(
    index="id",
    on=["Jan", "Feb", "Mar"],
    variable_name="month",
    value_name="temperature",
)
```

### Aggregating pivot
```python
sales = pl.DataFrame({
    "region": ["East", "East", "West", "West", "East", "West"],
    "product": ["A", "B", "A", "B", "A", "B"],
    "revenue": [100, 150, 90, 120, 110, 130],
})

sales.pivot(on="product", index="region", values="revenue", aggregate_function="sum")
```

---

## 7. Strings, dates, lists, and structs
Polars namespaces keep operations explicit and fast.

### Strings (`.str`)
```python
cars.with_columns(
    model_upper=pl.col("model").str.to_uppercase(),
    is_japan=pl.col("origin").str.contains("Japan"),
    first_letter=pl.col("model").str.slice(0, 1),
    label=pl.concat_str(["model", "origin"], separator=" / "),
).select(["model", "model_upper", "is_japan", "first_letter", "label"])
```

### Dates (`.dt`) — full treatment in Lesson 07
```python
dated = pl.DataFrame({
    "event": ["start", "middle", "end"],
    "date": ["2024-01-01", "2024-02-15", "2024-03-20"],
}).with_columns(pl.col("date").str.to_datetime("%Y-%m-%d"))

dated.with_columns(
    year=pl.col("date").dt.year(),
    month=pl.col("date").dt.month(),
    day_name=pl.col("date").dt.strftime("%A"),
)
```

### Lists and structs
```python
nested = pl.DataFrame({
    "id": [1, 2],
    "scores": [[80, 90, 85], [70, 75, 72]],
    "address": [
        {"city": "Boston", "state": "MA"},
        {"city": "Austin", "state": "TX"},
    ],
})

print(
    nested.with_columns(
        mean_score=pl.col("scores").list.mean(),
        city=pl.col("address").struct.field("city"),
    )
)
```

### Categoricals and enums
```python
categorized = cars.with_columns(
    origin=pl.col("origin").cast(pl.Enum(["Japan", "USA", "Germany", "Korea", "Sweden"])),
    cyl=pl.col("cyl").cast(pl.String).cast(pl.Enum(["4", "5", "6", "8"])),
)
print(categorized.schema)
print(categorized.group_by("origin").agg(n=pl.len()).sort("origin"))
```

Use `pl.Enum` when the allowed values are known and finite; it is stricter and more efficient than `Categorical`.

---

## 8. Lazy evaluation and Parquet
This is where Polars shines. Create a Parquet file, then scan it lazily.

```python
from pathlib import Path
import tempfile

tmp = Path(tempfile.mkdtemp())
parquet_path = tmp / "cars.parquet"
cars.write_parquet(parquet_path, compression="zstd")

lazy = pl.scan_parquet(parquet_path)

query = (
    lazy
    .filter(pl.col("cyl") == 4)
    .with_columns((pl.col("hp") / pl.col("wt")).alias("hp_per_wt"))
    .select(["model", "hp_per_wt", "mpg"])
    .sort("hp_per_wt", descending=True)
)

print(query.explain())
print(query.collect())
```

### Predicate and projection pushdown
Because the query is lazy, Polars can:
- read only the `model`, `hp`, `wt`, `mpg`, and `cyl` columns;
- skip row groups that cannot contain `cyl == 4`;
- combine operations into a single pass.

You can see this in `explain()`. For a single file the gain is modest; for a partitioned lakehouse it is enormous.

### Sink results to disk
```python
query.sink_parquet(tmp / "efficient_cars.parquet")
print(pl.read_parquet(tmp / "efficient_cars.parquet"))
```

`sink_parquet()` streams results to disk instead of materializing the whole result in memory. It is a good pattern for larger-than-memory pipelines.

### Reading CSV lazily
```python
csv_path = tmp / "cars.csv"
cars.write_csv(csv_path)
print(pl.scan_csv(csv_path).filter(pl.col("hp") > 100).collect())
```

---

## 9. Polars ↔ pandas ↔ Arrow
Polars uses Arrow memory. Conversions are common and usually cheap.

```python
import pyarrow as pa

# Polars -> pandas (requires pyarrow)
pdf = cars.to_pandas()

# pandas -> Polars
back = pl.from_pandas(pdf)

# Polars -> Arrow Table
table = cars.to_arrow()
print(type(table))

# Arrow -> Polars
print(pl.from_arrow(table))
```

**Zero-copy caveat:** some conversions are zero-copy, some are not. Strings, categoricals, and nullable types may require a copy. Measure with large data if conversion cost matters.

### DuckDB interop
If DuckDB is installed, Polars can be queried through it without copying:

```python
try:
    import duckdb
    print(duckdb.sql("SELECT origin, AVG(hp) AS mean_hp FROM cars GROUP BY origin").pl())
except ImportError:
    print("DuckDB is optional; install it with 'uv add duckdb'.")
```

---

## 10. Performance habits
| Habit | Why |
| --- | --- |
| Use expressions, not Python loops | Polars optimizes and parallelizes expressions |
| Prefer `with_columns` over repeated assignment | One pass over the data |
| Use `scan_*` + `collect()` for files | Pushdown and streaming |
| Avoid `map_elements` / `map_batches` when an expression exists | Python callbacks break vectorization |
| Use `pl.Enum` for known categories | Less memory, faster comparisons |
| Sort before `join_asof` | Required for correctness |
| Use `sink_parquet` for large outputs | Avoids materializing everything |
| Benchmark with `%timeit` / `time.perf_counter` | Intuition is often wrong |

```python
# Python callback: slow, last resort
slow = cars.with_columns(
    pl.col("hp").map_elements(lambda x: "high" if x > 150 else "low", return_dtype=pl.String).alias("class")
)

# Expression: fast
fast = cars.with_columns(
    pl.when(pl.col("hp") > 150).then(pl.lit("high")).otherwise(pl.lit("low")).alias("class")
)
print(fast)
```

---

## 11. Polars in Microsoft Fabric
| Task | Recommendation |
| --- | --- |
| Explore a Parquet file in `Files/` | `pl.scan_parquet("Files/...")` |
| Read a Delta table | `pl.read_delta("Tables/...")` or `pl.scan_delta(...)` (requires `deltalake`) |
| Write a Delta table | `df.write_delta("Tables/...")` (requires `deltalake`) |
| Convert a Spark DataFrame | `pl.from_arrow(spark_df.toPandas())` or `pl.from_pandas(spark_df.toPandas())` |
| Data too large for one node | Use Spark; Polars is single-node |
| Power BI output | Write Delta with Spark, or Parquet to `Files/` |

```python
# Inside a Fabric notebook with deltalake installed
try:
    import polars as pl
    df = pl.scan_delta("Tables/silver_sales").filter(pl.col("amount") > 0).collect()
    print(df.head())
except Exception as exc:
    print(f"Delta example requires a Fabric/Lakehouse path and deltalake: {exc}")
```

**Fabric rule of thumb:** Polars is often the fastest way to transform a single-node extract. Do not use it to replace Spark for enterprise-scale tables.

---

## 🏆 Challenge Exercise: The Car Cleanup, Polars Edition
1. **Filter** cars with `hp > 100`.
2. **Mutate** `efficiency = mpg / wt`.
3. **Group** by `cyl`.
4. **Summarize** mean efficiency, count, and maximum horsepower.
5. **Add** each car's rank within its cylinder group using `.over()`.
6. **Join** the group summary back to the row-level data.
7. **Write** the result to Parquet and read it back lazily.

**Bonus:** Use `explain()` to confirm that the column selection and filter are pushed into the scan. Then compare the same pipeline in pandas (Lesson 03) and PyArrow (Lesson 05).

---

<!-- footer-nav:start -->
[⬅️ Previous: pandas fundamentals](00_pandas.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: PyArrow, Parquet & columnar data ➡️](02_pyarrow.md)
<!-- footer-nav:end -->
