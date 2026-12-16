"""Auto-generated from tutorials/02_dataframes/01_polars.md. Do not edit by hand."""

# Source: tutorials/02_dataframes/01_polars.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 24
    (24, 'import numpy as np\nimport polars as pl\n\ncars = pl.DataFrame({\n    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],\n    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],\n    "hp": [110, 95, 245, 62, 180, 205, 60, 130],\n    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],\n    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, None],\n    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],\n})\n\nprint(cars)\nprint(cars.schema)\nprint(cars.shape)\nprint(cars.describe())'),
    # Block at source line 50
    (50, '# Eager: executes immediately\neager = cars.filter(pl.col("cyl") == 4)\nprint(eager)\n\n# Lazy: builds a query plan; nothing runs until collect()\nlazy = (\n    pl.scan_parquet("cars.parquet")   # example path\n    .filter(pl.col("cyl") == 4)\n    .select(["model", "hp", "mpg"])\n)\n# print(lazy.explain())               # inspect the optimized plan\n# result = lazy.collect()'),
    # Block at source line 72
    (72, 'expr = (pl.col("hp") / pl.col("wt")).alias("hp_per_wt")\n\nresult = cars.with_columns(expr).select(["model", "hp", "wt", "hp_per_wt"])\nresult'),
    # Block at source line 81
    (81, 'standardize = (pl.col("hp") - pl.col("hp").mean()) / pl.col("hp").std()\ncars.with_columns(standardize.alias("hp_z"))'),
    # Block at source line 99
    (99, '# Select columns\nprint(cars.select(["model", "mpg"]))\n\n# Select by pattern\nprint(cars.select(pl.col("^.*p$")))  # columns ending in "p"\n\n# Filter rows\nprint(cars.filter(pl.col("cyl") == 4))\nprint(cars.filter((pl.col("cyl") == 4) & (pl.col("mpg") > 20)))\n\n# Multiple boolean conditions with is_in\nprint(cars.filter(pl.col("origin").is_in(["Japan", "Germany"])))\n\n# Create/overwrite columns\nenriched = cars.with_columns(\n    hp_per_wt=(pl.col("hp") / pl.col("wt")),\n    efficient=(pl.col("mpg") >= 20),\n    model_upper=pl.col("model").str.to_uppercase(),\n)\nprint(enriched)'),
    # Block at source line 123
    (123, 'cars.with_columns(\n    pl.when(pl.col("hp") < 100)\n      .then(pl.lit("low"))\n      .when(pl.col("hp") < 200)\n      .then(pl.lit("medium"))\n      .otherwise(pl.lit("high"))\n      .alias("power_class")\n).select(["model", "hp", "power_class"])'),
    # Block at source line 135
    (135, 'print(cars.null_count())\n\nfilled = cars.with_columns(\n    mpg=pl.col("mpg").fill_null(pl.col("mpg").median()),\n    origin=pl.col("origin").fill_null("Unknown"),\n)\nprint(filled)\n\n# Drop rows with any null\nprint(cars.drop_nulls())\n\n# Drop only if specific columns are null\nprint(cars.drop_nulls(subset=["mpg"]))'),
    # Block at source line 156
    (156, 'summary = (\n    cars\n    .group_by("cyl")\n    .agg(\n        n=pl.len(),\n        mean_mpg=pl.col("mpg").mean(),\n        max_hp=pl.col("hp").max(),\n        min_wt=pl.col("wt").min(),\n    )\n    .sort("cyl")\n)\nprint(summary)'),
    # Block at source line 172
    (172, 'cars.group_by(["origin", "cyl"]).agg(\n    n=pl.len(),\n    mean_hp=pl.col("hp").mean(),\n    models=pl.col("model").sort().implode(),\n).sort(["origin", "cyl"])'),
    # Block at source line 183
    (183, 'cars.with_columns(\n    cyl_mean_hp=pl.col("hp").mean().over("cyl"),\n    hp_vs_cyl=pl.col("hp") - pl.col("hp").mean().over("cyl"),\n    rank_in_cyl=pl.col("hp").rank(descending=True).over("cyl"),\n).select(["model", "cyl", "hp", "cyl_mean_hp", "hp_vs_cyl", "rank_in_cyl"])'),
    # Block at source line 192
    (192, 'ts = pl.DataFrame({\n    "month": pl.date_range(\n        start=pl.date(2024, 1, 1),\n        end=pl.date(2024, 6, 1),\n        interval="1mo",\n        eager=True,\n    ),\n    "value": [10, 12, 11, 15, 14, 18],\n})\n\nts.with_columns(\n    prev=pl.col("value").shift(1),\n    change=pl.col("value").diff(),\n    rolling_mean=pl.col("value").rolling_mean(window_size=3),\n    cumulative=pl.col("value").cum_sum(),\n)'),
    # Block at source line 214
    (214, 'models = pl.DataFrame({\n    "model": ["mazda", "honda", "ford", "tesla"],\n    "brand_country": ["Japan", "Japan", "USA", "USA"],\n})\n\njoined = cars.join(models, on="model", how="left", validate="m:1")\nprint(joined)\n\n# Anti-join: rows in cars with no match in models\nprint(cars.join(models, on="model", how="anti"))\n\n# Semi-join: rows in cars that have a match\nprint(cars.join(models, on="model", how="semi"))'),
    # Block at source line 244
    (244, 'trades = pl.DataFrame({\n    "time": [1, 4, 7, 10],\n    "price": [100.0, 101.0, 99.0, 102.0],\n}).sort("time")\n\nquotes = pl.DataFrame({\n    "time": [0, 3, 6, 9],\n    "quote": [99.5, 100.5, 99.5, 101.5],\n}).sort("time")\n\ntrades.join_asof(quotes, on="time", strategy="backward")'),
    # Block at source line 259
    (259, 'part_a = cars.head(4)\npart_b = cars.tail(4)\nstacked = pl.concat([part_a, part_b], how="vertical")\nprint(stacked)\n\n# Horizontal concatenation (same row count)\npl.concat([cars.select("model"), cars.select("hp")], how="horizontal")'),
    # Block at source line 273
    (273, 'long = pl.DataFrame({\n    "id": [1, 1, 1, 2, 2, 2],\n    "month": ["Jan", "Feb", "Mar", "Jan", "Feb", "Mar"],\n    "temperature": [10.0, 15.0, 12.0, 20.0, 25.0, 22.0],\n})\n\nwide = long.pivot(on="month", index="id", values="temperature")\nprint(wide)'),
    # Block at source line 285
    (285, 'wide.unpivot(\n    index="id",\n    on=["Jan", "Feb", "Mar"],\n    variable_name="month",\n    value_name="temperature",\n)'),
    # Block at source line 295
    (295, 'sales = pl.DataFrame({\n    "region": ["East", "East", "West", "West", "East", "West"],\n    "product": ["A", "B", "A", "B", "A", "B"],\n    "revenue": [100, 150, 90, 120, 110, 130],\n})\n\nsales.pivot(on="product", index="region", values="revenue", aggregate_function="sum")'),
    # Block at source line 311
    (311, 'cars.with_columns(\n    model_upper=pl.col("model").str.to_uppercase(),\n    is_japan=pl.col("origin").str.contains("Japan"),\n    first_letter=pl.col("model").str.slice(0, 1),\n    label=pl.concat_str(["model", "origin"], separator=" / "),\n).select(["model", "model_upper", "is_japan", "first_letter", "label"])'),
    # Block at source line 321
    (321, 'dated = pl.DataFrame({\n    "event": ["start", "middle", "end"],\n    "date": ["2024-01-01", "2024-02-15", "2024-03-20"],\n}).with_columns(pl.col("date").str.to_datetime("%Y-%m-%d"))\n\ndated.with_columns(\n    year=pl.col("date").dt.year(),\n    month=pl.col("date").dt.month(),\n    day_name=pl.col("date").dt.strftime("%A"),\n)'),
    # Block at source line 335
    (335, 'nested = pl.DataFrame({\n    "id": [1, 2],\n    "scores": [[80, 90, 85], [70, 75, 72]],\n    "address": [\n        {"city": "Boston", "state": "MA"},\n        {"city": "Austin", "state": "TX"},\n    ],\n})\n\nprint(\n    nested.with_columns(\n        mean_score=pl.col("scores").list.mean(),\n        city=pl.col("address").struct.field("city"),\n    )\n)'),
    # Block at source line 354
    (354, 'categorized = cars.with_columns(\n    origin=pl.col("origin").cast(pl.Enum(["Japan", "USA", "Germany", "Korea", "Sweden"])),\n    cyl=pl.col("cyl").cast(pl.String).cast(pl.Enum(["4", "5", "6", "8"])),\n)\nprint(categorized.schema)\nprint(categorized.group_by("origin").agg(n=pl.len()).sort("origin"))'),
    # Block at source line 370
    (370, 'from pathlib import Path\nimport tempfile\n\ntmp = Path(tempfile.mkdtemp())\nparquet_path = tmp / "cars.parquet"\ncars.write_parquet(parquet_path, compression="zstd")\n\nlazy = pl.scan_parquet(parquet_path)\n\nquery = (\n    lazy\n    .filter(pl.col("cyl") == 4)\n    .with_columns((pl.col("hp") / pl.col("wt")).alias("hp_per_wt"))\n    .select(["model", "hp_per_wt", "mpg"])\n    .sort("hp_per_wt", descending=True)\n)\n\nprint(query.explain())\nprint(query.collect())'),
    # Block at source line 401
    (401, 'query.sink_parquet(tmp / "efficient_cars.parquet")\nprint(pl.read_parquet(tmp / "efficient_cars.parquet"))'),
    # Block at source line 409
    (409, 'csv_path = tmp / "cars.csv"\ncars.write_csv(csv_path)\nprint(pl.scan_csv(csv_path).filter(pl.col("hp") > 100).collect())'),
    # Block at source line 420
    (420, 'import pyarrow as pa\n\n# Polars -> pandas (requires pyarrow)\npdf = cars.to_pandas()\n\n# pandas -> Polars\nback = pl.from_pandas(pdf)\n\n# Polars -> Arrow Table\ntable = cars.to_arrow()\nprint(type(table))\n\n# Arrow -> Polars\nprint(pl.from_arrow(table))'),
    # Block at source line 442
    (442, 'try:\n    import duckdb\n    print(duckdb.sql("SELECT origin, AVG(hp) AS mean_hp FROM cars GROUP BY origin").pl())\nexcept ImportError:\n    print("DuckDB is optional; install it with \'uv add duckdb\'.")'),
    # Block at source line 464
    (464, '# Python callback: slow, last resort\nslow = cars.with_columns(\n    pl.col("hp").map_elements(lambda x: "high" if x > 150 else "low", return_dtype=pl.String).alias("class")\n)\n\n# Expression: fast\nfast = cars.with_columns(\n    pl.when(pl.col("hp") > 150).then(pl.lit("high")).otherwise(pl.lit("low")).alias("class")\n)\nprint(fast)'),
    # Block at source line 489
    (489, '# Inside a Fabric notebook with deltalake installed\ntry:\n    import polars as pl\n    df = pl.scan_delta("Tables/silver_sales").filter(pl.col("amount") > 0).collect()\n    print(df.head())\nexcept Exception as exc:\n    print(f"Delta example requires a Fabric/Lakehouse path and deltalake: {exc}")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
