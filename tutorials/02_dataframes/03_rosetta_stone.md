# Lesson 06: The Data Wrangling Rosetta Stone — dplyr to pandas, Polars & PyArrow

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 2: DataFrames](../README.md#part-2-dataframes) › **Lesson 06 of 26**

[⬅️ Previous: PyArrow, Parquet & columnar data](02_pyarrow.md) · [Next: Date & time manipulation ➡️](04_datetime.md)

---
<!-- nav:end -->

## Overview
This is the translation layer. We will map the verbs of `dplyr` and `tidyr` to three Python tools:

- **pandas** — the broad, familiar ecosystem.
- **Polars** — fast, expression-based, Arrow-native.
- **PyArrow** — the columnar substrate for files, schemas, and interop.

You do not need to memorize all three. Learn the **verb**, then choose the tool that fits the job. The comparison tables are designed to be bookmarked.

> **Fabric note:** In Fabric, pandas and Polars typically run on the driver; PyArrow handles Parquet/Delta; Spark handles distributed scale. The same verbs apply in all four worlds.

---

## Setup
```python
import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import pyarrow.compute as pc

data = {
    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],
    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],
    "hp": [110, 95, 245, 62, 180, 205, 60, 130],
    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],
    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, None],
    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],
}

df = pd.DataFrame(data)
df_pl = pl.DataFrame(data)
tbl = pa.table(data)

# Join examples
models = pd.DataFrame({
    "model": ["mazda", "honda", "ford", "tesla"],
    "brand_country": ["Japan", "Japan", "USA", "USA"],
})
models_pl = pl.from_pandas(models)
models_tbl = pa.Table.from_pandas(models, preserve_index=False)

# Reshaping examples
wide = pd.DataFrame({
    "id": [1, 2],
    "Jan": [10.0, 20.0],
    "Feb": [15.0, 25.0],
    "Mar": [12.0, 22.0],
})
wide_pl = pl.from_pandas(wide)
```

---

## 1. The verb map
| dplyr / tidyr | pandas | Polars | PyArrow |
| --- | --- | --- | --- |
| `filter()` | boolean mask / `.query()` | `.filter()` | `Table.filter()` / `pc` |
| `select()` | `df[[...]]` | `.select()` | `Table.select()` |
| `mutate()` | `.assign()` | `.with_columns()` | `append_column` / `set_column` |
| `arrange()` | `.sort_values()` | `.sort()` | `Table.sort_by()` |
| `rename()` | `.rename(columns=...)` | `.rename({...})` | `Table.rename_columns()` |
| `distinct()` | `.drop_duplicates()` | `.unique()` | `pc.unique()` / `group_by` |
| `group_by()` + `summarise()` | `.groupby().agg()` | `.group_by().agg()` | `Table.group_by().aggregate()` |
| `left_join()` | `.merge(how="left")` | `.join(how="left")` | `Table.join(join_type="left outer")` |
| `bind_rows()` | `pd.concat()` | `pl.concat()` | `pa.concat_tables()` |
| `pivot_longer()` | `.melt()` | `.unpivot()` | Not a natural Arrow operation |
| `pivot_wider()` | `.pivot()` / `.pivot_table()` | `.pivot()` | Not a natural Arrow operation |
| `case_when()` | `np.select()` / `.mask()` | `pl.when().then().otherwise()` | `pc.if_else()` |
| `if_else()` | `np.where()` | `pl.when().then().otherwise()` | `pc.if_else()` |
| `coalesce()` | `.fillna()` / `.combine_first()` | `.fill_null()` / `pl.coalesce()` | `pc.fill_null()` |
| `slice()` | `.iloc[]` | `.slice()` / `.head()` | `Table.slice()` |
| `pull()` | `df["col"]` | `df["col"]` / `.to_series()` | `Table["col"]` |
| `n_distinct()` | `.nunique()` | `.n_unique()` | `pc.count_distinct()` |
| `count()` | `.size()` / `.value_counts()` | `.len()` / `.value_counts()` | `group_by().aggregate()` |

---

## 2. The pipe vs. method chaining
**R (dplyr):**
```r
df %>%
  filter(cyl == 4) %>%
  mutate(hp_wt = hp / wt) %>%
  select(mpg, hp_wt)
```

**pandas:**
```python
(
    df
    .query("cyl == 4")
    .assign(hp_wt=lambda d: d["hp"] / d["wt"])
    .loc[:, ["mpg", "hp_wt"]]
)
```

**Polars:**
```python
(
    df_pl
    .filter(pl.col("cyl") == 4)
    .with_columns((pl.col("hp") / pl.col("wt")).alias("hp_wt"))
    .select(["mpg", "hp_wt"])
)
```

**PyArrow:**
```python
filtered = tbl.filter(pc.equal(tbl["cyl"], 4))
filtered = filtered.append_column("hp_wt", pc.divide(filtered["hp"], filtered["wt"]))
filtered.select(["mpg", "hp_wt"])
```

---

## 3. Filter rows
**R:** `df %>% filter(mpg > 20)`

**pandas:**
```python
df[df["mpg"] > 20]
# or
df.query("mpg > 20")
```

**Polars:**
```python
df_pl.filter(pl.col("mpg") > 20)
```

**PyArrow:**
```python
tbl.filter(pc.greater(tbl["mpg"], 20))
```

### Multiple conditions
**R:** `filter(cyl == 4, mpg > 20)`

```python
# pandas
df[(df["cyl"] == 4) & (df["mpg"] > 20)]

# Polars
df_pl.filter((pl.col("cyl") == 4) & (pl.col("mpg") > 20))

# PyArrow
tbl.filter(pc.and_(pc.equal(tbl["cyl"], 4), pc.greater(tbl["mpg"], 20)))
```

### Membership
**R:** `filter(origin %in% c("Japan", "USA"))`

```python
# pandas
df[df["origin"].isin(["Japan", "USA"])]

# Polars
df_pl.filter(pl.col("origin").is_in(["Japan", "USA"]))

# PyArrow
tbl.filter(pc.is_in(tbl["origin"], value_set=pa.array(["Japan", "USA"])))
```

---

## 4. Select and drop columns
**R:** `select(mpg, hp)` / `select(-wt)`

```python
# pandas
df[["mpg", "hp"]]
df.drop(columns=["wt"])

# Polars
df_pl.select(["mpg", "hp"])
df_pl.drop(["wt"])

# PyArrow
tbl.select(["mpg", "hp"])
tbl.drop_columns(["wt"])
```

### Select by pattern
```python
# pandas: columns containing "p"
df.filter(like="p")

# Polars: regex
df_pl.select(pl.col("^.*p$"))

# PyArrow: manual list (no regex selector)
tbl.select([name for name in tbl.column_names if name.endswith("p")])
```

---

## 5. Create and modify columns
**R:** `mutate(new_col = x * 2, hp_wt = hp / wt)`

```python
# pandas
df.assign(
    new_col=lambda d: d["hp"] * 2,
    hp_wt=lambda d: d["hp"] / d["wt"],
)

# Polars
df_pl.with_columns(
    (pl.col("hp") * 2).alias("new_col"),
    (pl.col("hp") / pl.col("wt")).alias("hp_wt"),
)

# PyArrow
tbl.append_column("new_col", pc.multiply(tbl["hp"], 2)).append_column(
    "hp_wt", pc.divide(tbl["hp"], tbl["wt"])
)
```

### Overwrite an existing column
```python
# pandas
df.assign(mpg=df["mpg"].fillna(0))

# Polars
df_pl.with_columns(pl.col("mpg").fill_null(0))

# PyArrow
tbl.set_column(tbl.schema.get_field_index("mpg"), "mpg", pc.fill_null(tbl["mpg"], 0))
```

### Conditional column (`case_when` / `if_else`)
**R:**
```r
df %>%
  mutate(cat = case_when(
    x < 10 ~ "low",
    x < 20 ~ "med",
    TRUE   ~ "high"
  ))
```

```python
# pandas: np.select
df.assign(
    power_class=np.select(
        [df["hp"] < 100, df["hp"] < 200],
        ["low", "medium"],
        default="high",
    )
)

# Polars
df_pl.with_columns(
    pl.when(pl.col("hp") < 100).then(pl.lit("low"))
      .when(pl.col("hp") < 200).then(pl.lit("medium"))
      .otherwise(pl.lit("high"))
      .alias("power_class")
)

# PyArrow
tbl.append_column(
    "power_class",
    pc.if_else(
        pc.less(tbl["hp"], 100),
        pa.scalar("low"),
        pc.if_else(pc.less(tbl["hp"], 200), pa.scalar("medium"), pa.scalar("high")),
    ),
)
```

---

## 6. Sort rows
**R:** `arrange(desc(mpg))`

```python
# pandas
df.sort_values("mpg", ascending=False, na_position="last")

# Polars
df_pl.sort("mpg", descending=True, nulls_last=True)

# PyArrow
tbl.sort_by([("mpg", "descending")])
```

### Sort by multiple keys
```python
# pandas
df.sort_values(["cyl", "hp"], ascending=[True, False])

# Polars
df_pl.sort(["cyl", "hp"], descending=[False, True])

# PyArrow
tbl.sort_by([("cyl", "ascending"), ("hp", "descending")])
```

---

## 7. Rename columns
**R:** `rename(new_name = old_name)`

```python
# pandas
df.rename(columns={"hp": "horsepower", "wt": "weight"})

# Polars
df_pl.rename({"hp": "horsepower", "wt": "weight"})

# PyArrow
tbl.rename_columns(["horsepower" if n == "hp" else "weight" if n == "wt" else n for n in tbl.column_names])
```

---

## 8. Distinct values and counts
**R:** `distinct(cyl)` / `count(cyl)`

```python
# pandas
df[["cyl"]].drop_duplicates()
df["cyl"].value_counts().sort_index()

# Polars
df_pl.select("cyl").unique()
df_pl["cyl"].value_counts().sort("cyl")

# PyArrow
pc.unique(tbl["cyl"])
tbl.group_by("cyl").aggregate([("model", "count")]).sort_by([("cyl", "ascending")])
```

### Count distinct
```python
# pandas
df["origin"].nunique()

# Polars
df_pl["origin"].n_unique()

# PyArrow
pc.count_distinct(tbl["origin"])
```

---

## 9. Group and summarize
**R:** `df %>% group_by(cyl) %>% summarise(mean_mpg = mean(mpg), n = n())`

```python
# pandas
(
    df.groupby("cyl", as_index=False)
      .agg(n=("model", "size"), mean_mpg=("mpg", "mean"))
      .sort_values("cyl")
)

# Polars
(
    df_pl.group_by("cyl")
         .agg(n=pl.len(), mean_mpg=pl.col("mpg").mean())
         .sort("cyl")
)

# PyArrow
(
    tbl.group_by("cyl")
       .aggregate([("model", "count"), ("mpg", "mean")])
       .sort_by([("cyl", "ascending")])
)
```

### Multiple grouping columns
```python
# pandas
df.groupby(["origin", "cyl"], as_index=False).agg(n=("model", "size"))

# Polars
df_pl.group_by(["origin", "cyl"]).agg(n=pl.len())

# PyArrow
tbl.group_by(["origin", "cyl"]).aggregate([("model", "count")])
```

### Keep row count (`mutate` after `group_by`)
**R:** `group_by(cyl) %>% mutate(cyl_mean = mean(hp))`

```python
# pandas: transform
df.assign(cyl_mean=df.groupby("cyl")["hp"].transform("mean"))

# Polars: over
df_pl.with_columns(pl.col("hp").mean().over("cyl").alias("cyl_mean"))

# PyArrow: join the summary back
summary = tbl.group_by("cyl").aggregate([("hp", "mean")])
tbl.join(summary, keys="cyl", join_type="left outer")
```

---

## 10. Joins
**R:** `left_join(df, models, by = "model")`

```python
# pandas
df.merge(models, on="model", how="left", validate="many_to_one")

# Polars
df_pl.join(models_pl, on="model", how="left", validate="m:1")

# PyArrow
tbl.join(models_tbl, keys="model", join_type="left outer")
```

Join types:

| R | pandas | Polars | PyArrow |
| --- | --- | --- | --- |
| `inner_join` | `how="inner"` | `how="inner"` | `"inner"` |
| `left_join` | `how="left"` | `how="left"` | `"left outer"` |
| `right_join` | `how="right"` | `how="right"` | `"right outer"` |
| `full_join` | `how="outer"` | `how="full"` | `"full outer"` |
| `anti_join` | indicator filter | `how="anti"` | no direct equivalent |
| `semi_join` | inner + select keys | `how="semi"` | no direct equivalent |

---

## 11. Bind rows and columns
**R:** `bind_rows(a, b)` / `bind_cols(a, b)`

```python
# pandas
pd.concat([df.iloc[:4], df.iloc[4:]], ignore_index=True)

# Polars
pl.concat([df_pl.head(4), df_pl.tail(4)], how="vertical")

# PyArrow
pa.concat_tables([tbl.slice(0, 4), tbl.slice(4, 4)])
```

---

## 12. Reshape
### Wide → long (`pivot_longer` / `melt`)
**R:** `pivot_longer(cols = c(Jan, Feb, Mar), names_to = "month", values_to = "temp")`

```python
# pandas
wide.melt(id_vars="id", value_vars=["Jan", "Feb", "Mar"], var_name="month", value_name="temp")

# Polars
wide_pl.unpivot(index="id", on=["Jan", "Feb", "Mar"], variable_name="month", value_name="temp")

# PyArrow: not a natural operation; convert to pandas/Polars or build with compute functions.
```

### Long → wide (`pivot_wider` / `pivot`)
```python
long_pd = wide.melt(id_vars="id", value_vars=["Jan", "Feb", "Mar"], var_name="month", value_name="temp")
long_pl = wide_pl.unpivot(index="id", on=["Jan", "Feb", "Mar"], variable_name="month", value_name="temp")

# pandas
long_pd.pivot(index="id", columns="month", values="temp").reset_index()

# Polars
long_pl.pivot(on="month", index="id", values="temp")
```

### Aggregating pivot
```python
sales = pd.DataFrame({
    "region": ["East", "East", "West", "West", "East", "West"],
    "product": ["A", "B", "A", "B", "A", "B"],
    "revenue": [100, 150, 90, 120, 110, 130],
})

sales.pivot_table(index="region", columns="product", values="revenue", aggfunc="sum", fill_value=0)
```

---

## 13. Strings
**R:** `str_to_upper`, `str_detect`, `str_sub`, `str_c`

```python
# pandas
df.assign(
    upper=df["model"].str.upper(),
    has_a=df["model"].str.contains("a"),
    first=df["model"].str[0],
)

# Polars
df_pl.with_columns(
    upper=pl.col("model").str.to_uppercase(),
    has_a=pl.col("model").str.contains("a"),
    first=pl.col("model").str.slice(0, 1),
)

# PyArrow
tbl.append_column("upper", pc.utf8_upper(tbl["model"]))
tbl.append_column("has_a", pc.match_substring(tbl["model"], "a"))
```

---

## 14. Missing values
**R:** `is.na`, `coalesce`, `drop_na`, `replace_na`

```python
# pandas
df["mpg"].isna()
df["mpg"].fillna(df["mpg"].median())
df.dropna(subset=["mpg"])

# Polars
df_pl["mpg"].is_null()
df_pl.with_columns(pl.col("mpg").fill_null(pl.col("mpg").median()))
df_pl.drop_nulls(subset=["mpg"])

# PyArrow
pc.is_null(tbl["mpg"])
pc.fill_null(tbl["mpg"], pc.mean(tbl["mpg"]))
tbl.filter(pc.is_valid(tbl["mpg"]))
```

### The "three kinds of missing" reminder
| Value | Use |
| --- | --- |
| `None` | Python object null |
| `np.nan` / `float("nan")` | Missing float |
| `pd.NA` | pandas nullable dtype |
| `null` (Arrow/Polars) | Columnar missing value |
| `pd.NaT` | Missing datetime |

---

## 15. Slicing and indexing
R is 1-based; Python is 0-based.

**R:** `df[1:5, ]`

```python
# pandas: .iloc is end-exclusive
df.iloc[0:5]

# Polars: slice(offset, length)
df_pl.slice(0, 5)

# PyArrow: slice(offset, length)
tbl.slice(0, 5)
```

**R:** `df[1:5, c("mpg", "hp")]`

```python
df.loc[0:4, ["mpg", "hp"]]     # label-based, inclusive
df.iloc[0:5, [4, 2]]           # position-based
df_pl.select(["mpg", "hp"]).slice(0, 5)
tbl.select(["mpg", "hp"]).slice(0, 5)
```

---

## 16. Window functions
**R:** `group_by(cyl) %>% mutate(rank = row_number(desc(hp)))`

```python
# pandas
df.assign(rank_in_cyl=df.groupby("cyl")["hp"].rank(ascending=False, method="first"))

# Polars
df_pl.with_columns(pl.col("hp").rank(descending=True).over("cyl").alias("rank_in_cyl"))

# PyArrow: use a group_by + join, or move to Polars/pandas for complex windows.
```

Running totals and rolling windows:

```python
# pandas
df.assign(cum_hp=df["hp"].cumsum(), rolling_hp=df["hp"].rolling(3).mean())

# Polars
df_pl.with_columns(
    cum_hp=pl.col("hp").cum_sum(),
    rolling_hp=pl.col("hp").rolling_mean(window_size=3),
)
```

---

## 17. Set operations
```python
# pandas
set(df["origin"]) & set(models["brand_country"])

# Polars: use is_in / anti joins for table-level set logic
df_pl.filter(pl.col("origin").is_in(models_pl["brand_country"].to_list()))

# PyArrow
pc.unique(tbl["origin"])
```

For table-level set operations, pandas `merge(indicator=True)` and Polars `anti`/`semi` joins are usually clearer than Python `set`.

---

## 18. Which tool should I use?
| Situation | Recommendation |
| --- | --- |
| You need a package that expects pandas | pandas |
| You want the fastest single-node transformation | Polars |
| You are reading/writing Parquet or defining schemas | PyArrow |
| You need SQL over files | DuckDB |
| Data is too large for one machine | Spark in Fabric |
| You need a quick, familiar Tidyverse translation | pandas |
| You want strict types and lazy optimization | Polars |
| You are gluing Spark, pandas, Polars, and files together | PyArrow |

### A realistic Fabric pipeline
```python
# 1. PyArrow: write a small Parquet dataset, then inspect only the columns you need.
from pathlib import Path
import tempfile

import pyarrow.dataset as ds
import pyarrow.parquet as pq

tmp = Path(tempfile.mkdtemp())
dataset_dir = tmp / "curated" / "sales"
dataset_dir.mkdir(parents=True)

sales = (
    df.assign(sale_id=range(1, len(df) + 1))[["sale_id", "origin", "mpg"]]
    .rename(columns={"origin": "region", "mpg": "amount"})
    .fillna({"amount": 0.0})
)
pq.write_table(
    pa.Table.from_pandas(sales, preserve_index=False),
    dataset_dir / "part-0.parquet",
)

dataset = ds.dataset(dataset_dir, format="parquet")
subset = dataset.to_table(columns=["sale_id", "region", "amount"])

# 2. Polars: fast feature engineering on the extract.
import polars as pl
features = (
    pl.from_arrow(subset)
    .group_by("region")
    .agg(total=pl.col("amount").sum(), n=pl.len())
    .sort("total", descending=True)
)

# 3. pandas: hand off to a library that expects pandas.
pdf = features.to_pandas()
print(pdf)
```

---

## 🏆 Challenge Exercise: The Car Cleanup, Three Ways
Using the `cars` data:
1. **Filter** cars with `hp > 100`.
2. **Mutate** `efficiency = mpg / wt`.
3. **Group** by `cyl`.
4. **Summarize** the mean efficiency, count, and maximum horsepower.
5. **Add** each car's rank within its cylinder group.
6. **Join** the group summary back to the row-level data.
7. **Implement** the pipeline in **pandas**, **Polars**, and **PyArrow**.
8. **Bonus:** time each version with `time.perf_counter()` and explain the differences.

---

<!-- footer-nav:start -->
[⬅️ Previous: PyArrow, Parquet & columnar data](02_pyarrow.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Date & time manipulation ➡️](04_datetime.md)
<!-- footer-nav:end -->
