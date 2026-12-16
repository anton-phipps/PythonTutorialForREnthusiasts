"""Auto-generated from tutorials/02_dataframes/00_pandas.md. Do not edit by hand."""

# Source: tutorials/02_dataframes/00_pandas.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 13
    (13, 'import numpy as np\nimport pandas as pd\n\n# A small "cars" table used throughout this lesson.\ncars = pd.DataFrame({\n    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],\n    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],\n    "hp": [110, 95, 245, 62, 180, 205, 60, 130],\n    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],\n    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, np.nan],\n    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],\n})\n\ncars'),
    # Block at source line 39
    (39, 'print(cars.shape)          # (rows, columns)\nprint(cars.columns.tolist())\nprint(cars.dtypes)\nprint(cars.info())\nprint(cars.describe())'),
    # Block at source line 49
    (49, 'cars.describe(include="all").T'),
    # Block at source line 61
    (61, '# A single column is a Series\nprint(cars["mpg"].head())\n\n# A list of columns is a DataFrame\nprint(cars[["model", "mpg"]].head())\n\n# Label-based row selection (inclusive)\nprint(cars.loc[0:2, ["model", "mpg"]])\n\n# Position-based row selection (exclusive)\nprint(cars.iloc[0:3, 0:3])\n\n# Boolean mask\nprint(cars[cars["cyl"] == 4])\n\n# The query() string API is often more readable\nprint(cars.query("cyl == 4 and mpg > 20"))'),
    # Block at source line 83
    (83, 'min_mpg = 20\ncars.query("mpg >= @min_mpg")'),
    # Block at source line 89
    (89, 'print(cars.sort_values(["cyl", "mpg"], ascending=[True, False]))\nprint(cars.nlargest(3, "hp"))\nprint(cars["hp"].rank(ascending=False))'),
    # Block at source line 100
    (100, 'result = (\n    cars\n    .assign(\n        hp_per_wt=lambda d: d["hp"] / d["wt"],\n        efficient=lambda d: d["mpg"] >= 20,\n        country=lambda d: d["origin"].map({"USA": "United States"}).fillna(d["origin"]),\n    )\n    .loc[:, ["model", "cyl", "hp_per_wt", "efficient", "country"]]\n    .sort_values("hp_per_wt", ascending=False)\n)\nresult'),
    # Block at source line 117
    (117, '# pandas 2.x: enable CoW explicitly if it is not already on.\n# pandas 3.x: CoW is the default.\npd.options.mode.copy_on_write = True\n\nsubset = cars[cars["cyl"] == 4]\nsubset = subset.assign(mpg=subset["mpg"].fillna(0))\nprint(subset[["model", "mpg"]])'),
    # Block at source line 129
    (129, '# BAD: chained assignment may not modify the original and raises warnings.\n# cars[cars["cyl"] == 4]["mpg"] = 0'),
    # Block at source line 136
    (136, 'cars.loc[cars["cyl"] == 4, "mpg"] = cars.loc[cars["cyl"] == 4, "mpg"].fillna(0)'),
    # Block at source line 141
    (141, '# Count and inspect missing values\nprint(cars.isna().sum())\nprint(cars[cars["mpg"].isna()])\n\n# Fill with a constant, or forward/backward fill (time series)\nfilled = cars.assign(mpg=cars["mpg"].fillna(cars["mpg"].median()))\nprint(filled["mpg"])\n\n# Drop rows where a required column is missing\nprint(cars.dropna(subset=["mpg"]))'),
    # Block at source line 163
    (163, 'typed = cars.astype({\n    "cyl": "Int64",\n    "mpg": "Float64",\n    "model": "string",\n    "origin": "category",\n})\nprint(typed.dtypes)'),
    # Block at source line 180
    (180, 'summary = (\n    cars\n    .groupby("cyl", as_index=False)\n    .agg(\n        n=("model", "size"),\n        mean_mpg=("mpg", "mean"),\n        max_hp=("hp", "max"),\n        min_wt=("wt", "min"),\n    )\n    .sort_values("cyl")\n)\nsummary'),
    # Block at source line 196
    (196, 'cars.groupby(["origin", "cyl"], as_index=False).agg(\n    n=("model", "size"),\n    mean_hp=("hp", "mean"),\n)'),
    # Block at source line 204
    (204, '# Dictionary form: one output column per input column\ncars.groupby("cyl").agg({"hp": "mean", "mpg": "max"})\n\n# Named aggregation: explicit output names (recommended)\ncars.groupby("cyl").agg(mean_hp=("hp", "mean"), max_mpg=("mpg", "max"))'),
    # Block at source line 215
    (215, 'cars.assign(\n    cyl_mean_hp=lambda d: d.groupby("cyl")["hp"].transform("mean"),\n    hp_vs_cyl=lambda d: d["hp"] - d.groupby("cyl")["hp"].transform("mean"),\n)'),
    # Block at source line 223
    (223, 'cars.groupby("cyl").filter(lambda g: len(g) >= 2)'),
    # Block at source line 231
    (231, 'wide = pd.DataFrame({\n    "id": [1, 2],\n    "Jan": [10.0, 20.0],\n    "Feb": [15.0, 25.0],\n    "Mar": [12.0, 22.0],\n})\n\nlong = wide.melt(\n    id_vars="id",\n    value_vars=["Jan", "Feb", "Mar"],\n    var_name="month",\n    value_name="temperature",\n)\nlong'),
    # Block at source line 249
    (249, 'long.pivot(index="id", columns="month", values="temperature").reset_index()'),
    # Block at source line 254
    (254, 'sales = pd.DataFrame({\n    "region": ["East", "East", "West", "West", "East", "West"],\n    "product": ["A", "B", "A", "B", "A", "B"],\n    "revenue": [100, 150, 90, 120, 110, 130],\n})\n\nsales.pivot_table(index="region", columns="product", values="revenue", aggfunc="sum", fill_value=0)'),
    # Block at source line 265
    (265, 'print(pd.crosstab(index=sales["region"], columns=sales["product"], values=sales["revenue"], aggfunc="sum"))\nprint(sales.groupby(["region", "product"])["revenue"].sum().unstack())'),
    # Block at source line 274
    (274, 'models = pd.DataFrame({\n    "model": ["mazda", "honda", "ford", "tesla"],\n    "brand_country": ["Japan", "Japan", "USA", "USA"],\n})\n\nleft = cars.merge(models, on="model", how="left", validate="many_to_one", indicator=True)\nleft[["model", "origin", "brand_country", "_merge"]]'),
    # Block at source line 294
    (294, 'part_a = cars.iloc[:4]\npart_b = cars.iloc[4:]\n\n# Row bind\nstacked = pd.concat([part_a, part_b], ignore_index=True)\nprint(stacked.shape)\n\n# Column bind (aligns on the index)\nprint(pd.concat([part_a[["model"]], part_a[["hp"]]], axis=1).head())'),
    # Block at source line 307
    (307, 'set_a = set(cars["origin"])\nset_b = set(models["brand_country"])\nprint("Only in cars:", set_a - set_b)\nprint("In both:", set_a & set_b)'),
    # Block at source line 318
    (318, 'cars.assign(\n    model_upper=cars["model"].str.upper(),\n    is_japan=cars["origin"].str.contains("Japan", case=False),\n    first_letter=cars["model"].str[0],\n    label=cars["model"].str.cat(cars["origin"], sep=" / "),\n)[["model", "model_upper", "is_japan", "first_letter", "label"]]'),
    # Block at source line 328
    (328, 'cars["origin"] = pd.Categorical(\n    cars["origin"],\n    categories=["Japan", "USA", "Germany", "Korea", "Sweden"],\n    ordered=False,\n)\nprint(cars["origin"].cat.categories)\nprint(cars["origin"].value_counts())'),
    # Block at source line 340
    (340, 'cars.groupby("origin", observed=True).agg(n=("model", "size"))'),
    # Block at source line 347
    (347, 'dated = pd.DataFrame({\n    "event": ["start", "middle", "end"],\n    "date": pd.to_datetime(["2024-01-01", "2024-02-15", "2024-03-20"]),\n})\nprint(dated["date"].dt.year)\nprint(dated["date"].dt.day_name())\nprint(dated["date"].dt.to_period("M"))'),
    # Block at source line 362
    (362, 'import time\n\n# Vectorized: fast\nstart = time.perf_counter()\nfast = cars["hp"] * 2\nprint(f"vectorized: {time.perf_counter() - start:.5f}s")\n\n# Element-wise Python function: slower\nstart = time.perf_counter()\nslow = cars["hp"].apply(lambda x: x * 2)\nprint(f"apply:      {time.perf_counter() - start:.5f}s")\n\n# Row-wise apply: slowest; avoid unless truly necessary\nstart = time.perf_counter()\nrow_result = cars.apply(lambda row: row["hp"] / row["wt"], axis=1)\nprint(f"row apply:  {time.perf_counter() - start:.5f}s")'),
    # Block at source line 390
    (390, 'cars.assign(\n    power_class=np.select(\n        [cars["hp"] < 100, cars["hp"] < 200],\n        ["low", "medium"],\n        default="high",\n    )\n)[["model", "hp", "power_class"]]'),
    # Block at source line 401
    (401, '# Sort by a date-like order first in real data\nts = pd.DataFrame({\n    "month": pd.date_range("2024-01-01", periods=6, freq="MS"),\n    "value": [10, 12, 11, 15, 14, 18],\n})\nts = ts.assign(\n    prev=ts["value"].shift(1),\n    change=ts["value"].diff(),\n    rolling_mean=ts["value"].rolling(window=3).mean(),\n    cumulative=ts["value"].cumsum(),\n)\nts'),
    # Block at source line 417
    (417, 'cars.assign(\n    rank_in_cyl=cars.groupby("cyl")["hp"].rank(ascending=False),\n    pct_of_cyl=cars["hp"] / cars.groupby("cyl")["hp"].transform("sum"),\n)[["model", "cyl", "hp", "rank_in_cyl", "pct_of_cyl"]]'),
    # Block at source line 429
    (429, 'indexed = sales.set_index(["region", "product"])\nprint(indexed)\nprint(indexed.loc["East"])\nprint(indexed.xs("A", level="product"))\nprint(indexed.reset_index())'),
    # Block at source line 442
    (442, 'from pathlib import Path\nimport tempfile\n\ntmp = Path(tempfile.mkdtemp())\n\n# CSV: portable, but no types and no compression by default\ncars.to_csv(tmp / "cars.csv", index=False)\n\n# Parquet: typed, compressed, columnar\ncars.to_parquet(tmp / "cars.parquet", index=False)\n\n# Read back, using Arrow-backed dtypes where possible\ncars_csv = pd.read_csv(tmp / "cars.csv")\ncars_parquet = pd.read_parquet(tmp / "cars.parquet", dtype_backend="pyarrow")\n\nprint(cars_parquet.dtypes)\nprint(cars_parquet.head())'),
    # Block at source line 473
    (473, '# Example shape; see Lesson 16 for a runnable SQLite example.\n# from sqlalchemy import create_engine\n# engine = create_engine("sqlite:///research.db")\n# df = pd.read_sql("SELECT * FROM sales", engine, dtype_backend="pyarrow")'),
    # Block at source line 485
    (485, 'import pyarrow as pa\n\n# pandas -> Arrow (preserve_index=False keeps the table clean)\ntable = pa.Table.from_pandas(cars, preserve_index=False)\nprint(table.schema)\n\n# Arrow -> pandas with Arrow dtypes\nback = table.to_pandas(types_mapper=pd.ArrowDtype)\nprint(back.dtypes)'),
    # Block at source line 510
    (510, '# Guarded example: only runs inside a Fabric notebook with Spark.\ntry:\n    spark_df = spark.table("silver_sales")\n    pdf = spark_df.limit(100_000).toPandas()\n    print(pdf.shape)\nexcept NameError:\n    print("Spark is not available locally; this pattern is for Fabric notebooks.")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
