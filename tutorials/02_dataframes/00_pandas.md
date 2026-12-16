# Lesson 03: pandas Fundamentals

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 2: DataFrames](../README.md#part-2-dataframes) › **Lesson 03 of 26**

[⬅️ Previous: Jupyter, VS Code & Fabric notebooks](../01_foundations/02_jupyter.md) · [Next: Polars fundamentals ➡️](01_polars.md)

---
<!-- nav:end -->

## Overview
**pandas** is the library most R users reach for first. It has the widest ecosystem, the most Stack Overflow answers, and near-universal support in Python tooling. Its `DataFrame` will feel like a cross between an R `data.frame` and a named list, with a very powerful index.

This lesson teaches pandas as a **modern** library: method chaining, nullable dtypes, Arrow-backed data, and copy-on-write behavior. If you learned pandas from an older tutorial, several habits there are now considered outdated.

> **Fabric note:** pandas runs on a single node. In a Fabric notebook, it is excellent for driver-side work, small/medium tables, and final result sets. For data that does not fit in memory, use Spark and only convert the aggregated result to pandas.

---

## 1. Setup and inspection
```python
import numpy as np
import pandas as pd

# A small "cars" table used throughout this lesson.
cars = pd.DataFrame({
    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],
    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],
    "hp": [110, 95, 245, 62, 180, 205, 60, 130],
    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],
    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, np.nan],
    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],
})

cars
```

The core objects:

| Object | R analogue | Description |
| --- | --- | --- |
| `Series` | named vector | One-dimensional labeled array |
| `DataFrame` | `data.frame` / tibble | Two-dimensional table |
| `Index` | `rownames()` | Row labels used for alignment |
| `dtype` | `typeof()` / `class()` | The type of a column |

```python
print(cars.shape)          # (rows, columns)
print(cars.columns.tolist())
print(cars.dtypes)
print(cars.info())
print(cars.describe())
```

`describe()` gives numeric summaries by default. Include categorical columns explicitly:

```python
cars.describe(include="all").T
```

---

## 2. Selecting columns and rows
pandas has two indexers:

- `.loc[]` selects by **label** (and is inclusive of the end label).
- `.iloc[]` selects by **integer position** (and is exclusive of the end position, like a Python slice).

```python
# A single column is a Series
print(cars["mpg"].head())

# A list of columns is a DataFrame
print(cars[["model", "mpg"]].head())

# Label-based row selection (inclusive)
print(cars.loc[0:2, ["model", "mpg"]])

# Position-based row selection (exclusive)
print(cars.iloc[0:3, 0:3])

# Boolean mask
print(cars[cars["cyl"] == 4])

# The query() string API is often more readable
print(cars.query("cyl == 4 and mpg > 20"))
```

`query()` supports `@variable` references:

```python
min_mpg = 20
cars.query("mpg >= @min_mpg")
```

### Sorting and ranking
```python
print(cars.sort_values(["cyl", "mpg"], ascending=[True, False]))
print(cars.nlargest(3, "hp"))
print(cars["hp"].rank(ascending=False))
```

---

## 3. Creating and modifying columns
Prefer **method chaining** and `assign()` over mutating the DataFrame in many small steps. It reads like a dplyr pipeline and avoids hidden side effects.

```python
result = (
    cars
    .assign(
        hp_per_wt=lambda d: d["hp"] / d["wt"],
        efficient=lambda d: d["mpg"] >= 20,
        country=lambda d: d["origin"].map({"USA": "United States"}).fillna(d["origin"]),
    )
    .loc[:, ["model", "cyl", "hp_per_wt", "efficient", "country"]]
    .sort_values("hp_per_wt", ascending=False)
)
result
```

### Copy-on-write and chained assignment
Modern pandas uses **copy-on-write (CoW)**: a DataFrame derived from another behaves like an independent object, and modifications do not silently propagate.

```python
# pandas 2.x: enable CoW explicitly if it is not already on.
# pandas 3.x: CoW is the default.
pd.options.mode.copy_on_write = True

subset = cars[cars["cyl"] == 4]
subset = subset.assign(mpg=subset["mpg"].fillna(0))
print(subset[["model", "mpg"]])
```

Avoid this older pattern:

```python
# BAD: chained assignment may not modify the original and raises warnings.
# cars[cars["cyl"] == 4]["mpg"] = 0
```

Instead, use `.loc` on the original object or `assign()`:

```python
cars.loc[cars["cyl"] == 4, "mpg"] = cars.loc[cars["cyl"] == 4, "mpg"].fillna(0)
```

### Missing values
```python
# Count and inspect missing values
print(cars.isna().sum())
print(cars[cars["mpg"].isna()])

# Fill with a constant, or forward/backward fill (time series)
filled = cars.assign(mpg=cars["mpg"].fillna(cars["mpg"].median()))
print(filled["mpg"])

# Drop rows where a required column is missing
print(cars.dropna(subset=["mpg"]))
```

### Nullable dtypes
pandas has two families of dtypes:

| Family | Example | Missing value | Notes |
| --- | --- | --- | --- |
| NumPy dtypes | `int64`, `float64`, `bool`, `object` | `NaN`, `None` | Fast, but integers cannot hold `NA` |
| Nullable dtypes | `Int64`, `boolean`, `string` | `pd.NA` | Cleaner semantics, slightly slower |
| Arrow-backed | `int64[pyarrow]`, `string[pyarrow]` | `pd.NA` | Excellent for Parquet/Arrow interop |

```python
typed = cars.astype({
    "cyl": "Int64",
    "mpg": "Float64",
    "model": "string",
    "origin": "category",
})
print(typed.dtypes)
```

Use nullable dtypes when missing integer or boolean values matter. Use Arrow-backed dtypes when you are moving data between pandas, Polars, PyArrow, and Parquet.

---

## 4. Grouping and aggregation
The `split → apply → combine` model is the same as dplyr's `group_by()` + `summarise()`.

```python
summary = (
    cars
    .groupby("cyl", as_index=False)
    .agg(
        n=("model", "size"),
        mean_mpg=("mpg", "mean"),
        max_hp=("hp", "max"),
        min_wt=("wt", "min"),
    )
    .sort_values("cyl")
)
summary
```

### Multiple grouping columns
```python
cars.groupby(["origin", "cyl"], as_index=False).agg(
    n=("model", "size"),
    mean_hp=("hp", "mean"),
)
```

### Named aggregation vs. dictionary aggregation
```python
# Dictionary form: one output column per input column
cars.groupby("cyl").agg({"hp": "mean", "mpg": "max"})

# Named aggregation: explicit output names (recommended)
cars.groupby("cyl").agg(mean_hp=("hp", "mean"), max_mpg=("mpg", "max"))
```

### `transform()`: keep the original row count
R users often use `mutate()` after `group_by()`. In pandas, use `transform()`:

```python
cars.assign(
    cyl_mean_hp=lambda d: d.groupby("cyl")["hp"].transform("mean"),
    hp_vs_cyl=lambda d: d["hp"] - d.groupby("cyl")["hp"].transform("mean"),
)
```

### `filter()`: keep groups that satisfy a condition
```python
cars.groupby("cyl").filter(lambda g: len(g) >= 2)
```

---

## 5. Reshaping: wide and long
### Wide → long (`pivot_longer` / `melt`)
```python
wide = pd.DataFrame({
    "id": [1, 2],
    "Jan": [10.0, 20.0],
    "Feb": [15.0, 25.0],
    "Mar": [12.0, 22.0],
})

long = wide.melt(
    id_vars="id",
    value_vars=["Jan", "Feb", "Mar"],
    var_name="month",
    value_name="temperature",
)
long
```

### Long → wide (`pivot_wider` / `pivot`)
```python
long.pivot(index="id", columns="month", values="temperature").reset_index()
```

### `pivot_table()`: aggregation included
```python
sales = pd.DataFrame({
    "region": ["East", "East", "West", "West", "East", "West"],
    "product": ["A", "B", "A", "B", "A", "B"],
    "revenue": [100, 150, 90, 120, 110, 130],
})

sales.pivot_table(index="region", columns="product", values="revenue", aggfunc="sum", fill_value=0)
```

### `stack()` / `unstack()` and `crosstab()`
```python
print(pd.crosstab(index=sales["region"], columns=sales["product"], values=sales["revenue"], aggfunc="sum"))
print(sales.groupby(["region", "product"])["revenue"].sum().unstack())
```

---

## 6. Combining tables
### Joins (`merge`)
```python
models = pd.DataFrame({
    "model": ["mazda", "honda", "ford", "tesla"],
    "brand_country": ["Japan", "Japan", "USA", "USA"],
})

left = cars.merge(models, on="model", how="left", validate="many_to_one", indicator=True)
left[["model", "origin", "brand_country", "_merge"]]
```

Use `validate=` to catch unexpected duplicate keys:

| `validate` | Meaning |
| --- | --- |
| `"one_to_one"` | Keys are unique on both sides |
| `"one_to_many"` | Keys unique on the left |
| `"many_to_one"` | Keys unique on the right |
| `"many_to_many"` | No uniqueness requirement (usually a warning sign) |

### Concatenation
```python
part_a = cars.iloc[:4]
part_b = cars.iloc[4:]

# Row bind
stacked = pd.concat([part_a, part_b], ignore_index=True)
print(stacked.shape)

# Column bind (aligns on the index)
print(pd.concat([part_a[["model"]], part_a[["hp"]]], axis=1).head())
```

### Set operations
```python
set_a = set(cars["origin"])
set_b = set(models["brand_country"])
print("Only in cars:", set_a - set_b)
print("In both:", set_a & set_b)
```

---

## 7. Strings, categories, and dates
### Strings (`.str`)
```python
cars.assign(
    model_upper=cars["model"].str.upper(),
    is_japan=cars["origin"].str.contains("Japan", case=False),
    first_letter=cars["model"].str[0],
    label=cars["model"].str.cat(cars["origin"], sep=" / "),
)[["model", "model_upper", "is_japan", "first_letter", "label"]]
```

### Categoricals (factors)
```python
cars["origin"] = pd.Categorical(
    cars["origin"],
    categories=["Japan", "USA", "Germany", "Korea", "Sweden"],
    ordered=False,
)
print(cars["origin"].cat.categories)
print(cars["origin"].value_counts())
```

When grouping by a categorical, use `observed=True` to avoid empty category combinations:

```python
cars.groupby("origin", observed=True).agg(n=("model", "size"))
```

### Dates (`.dt`)
Dates are covered in depth in Lesson 07. The accessor is `.dt`:

```python
dated = pd.DataFrame({
    "event": ["start", "middle", "end"],
    "date": pd.to_datetime(["2024-01-01", "2024-02-15", "2024-03-20"]),
})
print(dated["date"].dt.year)
print(dated["date"].dt.day_name())
print(dated["date"].dt.to_period("M"))
```

---

## 8. Apply, map, and vectorization
R users often reach for `apply()`. In pandas, it is usually the **slowest** option. Prefer built-in vectorized operations.

```python
import time

# Vectorized: fast
start = time.perf_counter()
fast = cars["hp"] * 2
print(f"vectorized: {time.perf_counter() - start:.5f}s")

# Element-wise Python function: slower
start = time.perf_counter()
slow = cars["hp"].apply(lambda x: x * 2)
print(f"apply:      {time.perf_counter() - start:.5f}s")

# Row-wise apply: slowest; avoid unless truly necessary
start = time.perf_counter()
row_result = cars.apply(lambda row: row["hp"] / row["wt"], axis=1)
print(f"row apply:  {time.perf_counter() - start:.5f}s")
```

| Need | Use |
| --- | --- |
| Element-wise math | Vectorized operators / NumPy |
| Element-wise mapping with a dict | `Series.map()` |
| Conditional logic | `np.select`, `np.where`, or `Series.mask()` |
| Row-wise custom logic | `apply(axis=1)` only as a last resort |
| Group-wise custom logic | `groupby().apply()` or `transform()` |

### Conditional logic
```python
cars.assign(
    power_class=np.select(
        [cars["hp"] < 100, cars["hp"] < 200],
        ["low", "medium"],
        default="high",
    )
)[["model", "hp", "power_class"]]
```

### Rolling windows and shifts
```python
# Sort by a date-like order first in real data
ts = pd.DataFrame({
    "month": pd.date_range("2024-01-01", periods=6, freq="MS"),
    "value": [10, 12, 11, 15, 14, 18],
})
ts = ts.assign(
    prev=ts["value"].shift(1),
    change=ts["value"].diff(),
    rolling_mean=ts["value"].rolling(window=3).mean(),
    cumulative=ts["value"].cumsum(),
)
ts
```

### Window functions with `groupby`
```python
cars.assign(
    rank_in_cyl=cars.groupby("cyl")["hp"].rank(ascending=False),
    pct_of_cyl=cars["hp"] / cars.groupby("cyl")["hp"].transform("sum"),
)[["model", "cyl", "hp", "rank_in_cyl", "pct_of_cyl"]]
```

---

## 9. MultiIndex
A MultiIndex is like a composite key. It is powerful for hierarchical data, but it makes simple operations harder. Use it deliberately.

```python
indexed = sales.set_index(["region", "product"])
print(indexed)
print(indexed.loc["East"])
print(indexed.xs("A", level="product"))
print(indexed.reset_index())
```

---

## 10. Input/output
pandas reads and writes many formats. For analytics, **Parquet** should be your default for intermediate data.

```python
from pathlib import Path
import tempfile

tmp = Path(tempfile.mkdtemp())

# CSV: portable, but no types and no compression by default
cars.to_csv(tmp / "cars.csv", index=False)

# Parquet: typed, compressed, columnar
cars.to_parquet(tmp / "cars.parquet", index=False)

# Read back, using Arrow-backed dtypes where possible
cars_csv = pd.read_csv(tmp / "cars.csv")
cars_parquet = pd.read_parquet(tmp / "cars.parquet", dtype_backend="pyarrow")

print(cars_parquet.dtypes)
print(cars_parquet.head())
```

### Why Parquet?
| Format | Types preserved | Compression | Column pruning | Good for |
| --- | --- | --- | --- | --- |
| CSV | No | Poor | No | Exchange with non-technical users |
| Excel | Partial | No | No | Small, human-edited files |
| Parquet | Yes | Excellent | Yes | Analytics, Fabric, Spark, Polars, PyArrow |
| Delta | Yes | Excellent | Yes | Lakehouse tables with transactions |

### SQL
`pd.read_sql()` works with any SQLAlchemy engine. Databases are covered in Lesson 16.

```python
# Example shape; see Lesson 16 for a runnable SQLite example.
# from sqlalchemy import create_engine
# engine = create_engine("sqlite:///research.db")
# df = pd.read_sql("SELECT * FROM sales", engine, dtype_backend="pyarrow")
```

---

## 11. The PyArrow bridge
pandas and PyArrow are designed to work together. Arrow-backed dtypes reduce memory use and make Parquet round-trips lossless.

```python
import pyarrow as pa

# pandas -> Arrow (preserve_index=False keeps the table clean)
table = pa.Table.from_pandas(cars, preserve_index=False)
print(table.schema)

# Arrow -> pandas with Arrow dtypes
back = table.to_pandas(types_mapper=pd.ArrowDtype)
print(back.dtypes)
```

See Lesson 05 for the full PyArrow story.

---

## 12. pandas in Microsoft Fabric
| Task | Recommendation |
| --- | --- |
| Read a small/medium Parquet file in a notebook | `pd.read_parquet(..., dtype_backend="pyarrow")` |
| Read a Lakehouse Delta table | Use Spark (`spark.table(...).toPandas()`) or `deltalake`; do not assume `pd.read_parquet` understands Delta |
| Convert a Spark DataFrame to pandas | `spark_df.toPandas()` (Arrow-accelerated, but collects to the driver) |
| Write a result for Power BI | Write Delta via Spark, or Parquet to `Files/` |
| Large table | Aggregate/filter in Spark first; only collect the result |

```python
# Guarded example: only runs inside a Fabric notebook with Spark.
try:
    spark_df = spark.table("silver_sales")
    pdf = spark_df.limit(100_000).toPandas()
    print(pdf.shape)
except NameError:
    print("Spark is not available locally; this pattern is for Fabric notebooks.")
```

**Memory rule:** `toPandas()` materializes the entire result on the driver. Always `filter`, `groupBy`, or `limit` before collecting.

---

## 🏆 Challenge Exercise: The Car Cleanup
Using the `cars` DataFrame:
1. **Filter** cars with `hp > 100`.
2. **Mutate** a column `efficiency = mpg / wt`.
3. **Group** by `cyl`.
4. **Summarize** the mean efficiency, count, and maximum horsepower per group.
5. **Sort** by mean efficiency descending.
6. **Join** the result back to `cars` so every row has its group's mean efficiency.
7. **Write** the final result to Parquet and read it back with `dtype_backend="pyarrow"`.

**Bonus:** Implement the same chain with a Polars DataFrame (Lesson 04) and compare the syntax.

---

<!-- footer-nav:start -->
[⬅️ Previous: Jupyter, VS Code & Fabric notebooks](../01_foundations/02_jupyter.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Polars fundamentals ➡️](01_polars.md)
<!-- footer-nav:end -->
