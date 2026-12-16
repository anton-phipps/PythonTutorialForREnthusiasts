"""Auto-generated from tutorials/02_dataframes/03_rosetta_stone.md. Do not edit by hand."""

# Source: tutorials/02_dataframes/03_rosetta_stone.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 25
    (25, 'import numpy as np\nimport pandas as pd\nimport polars as pl\nimport pyarrow as pa\nimport pyarrow.compute as pc\n\ndata = {\n    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],\n    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],\n    "hp": [110, 95, 245, 62, 180, 205, 60, 130],\n    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],\n    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, None],\n    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],\n}\n\ndf = pd.DataFrame(data)\ndf_pl = pl.DataFrame(data)\ntbl = pa.table(data)\n\n# Join examples\nmodels = pd.DataFrame({\n    "model": ["mazda", "honda", "ford", "tesla"],\n    "brand_country": ["Japan", "Japan", "USA", "USA"],\n})\nmodels_pl = pl.from_pandas(models)\nmodels_tbl = pa.Table.from_pandas(models, preserve_index=False)\n\n# Reshaping examples\nwide = pd.DataFrame({\n    "id": [1, 2],\n    "Jan": [10.0, 20.0],\n    "Feb": [15.0, 25.0],\n    "Mar": [12.0, 22.0],\n})\nwide_pl = pl.from_pandas(wide)'),
    # Block at source line 99
    (99, '(\n    df\n    .query("cyl == 4")\n    .assign(hp_wt=lambda d: d["hp"] / d["wt"])\n    .loc[:, ["mpg", "hp_wt"]]\n)'),
    # Block at source line 109
    (109, '(\n    df_pl\n    .filter(pl.col("cyl") == 4)\n    .with_columns((pl.col("hp") / pl.col("wt")).alias("hp_wt"))\n    .select(["mpg", "hp_wt"])\n)'),
    # Block at source line 119
    (119, 'filtered = tbl.filter(pc.equal(tbl["cyl"], 4))\nfiltered = filtered.append_column("hp_wt", pc.divide(filtered["hp"], filtered["wt"]))\nfiltered.select(["mpg", "hp_wt"])'),
    # Block at source line 131
    (131, 'df[df["mpg"] > 20]\n# or\ndf.query("mpg > 20")'),
    # Block at source line 138
    (138, 'df_pl.filter(pl.col("mpg") > 20)'),
    # Block at source line 143
    (143, 'tbl.filter(pc.greater(tbl["mpg"], 20))'),
    # Block at source line 150
    (150, '# pandas\ndf[(df["cyl"] == 4) & (df["mpg"] > 20)]\n\n# Polars\ndf_pl.filter((pl.col("cyl") == 4) & (pl.col("mpg") > 20))\n\n# PyArrow\ntbl.filter(pc.and_(pc.equal(tbl["cyl"], 4), pc.greater(tbl["mpg"], 20)))'),
    # Block at source line 164
    (164, '# pandas\ndf[df["origin"].isin(["Japan", "USA"])]\n\n# Polars\ndf_pl.filter(pl.col("origin").is_in(["Japan", "USA"]))\n\n# PyArrow\ntbl.filter(pc.is_in(tbl["origin"], value_set=pa.array(["Japan", "USA"])))'),
    # Block at source line 180
    (180, '# pandas\ndf[["mpg", "hp"]]\ndf.drop(columns=["wt"])\n\n# Polars\ndf_pl.select(["mpg", "hp"])\ndf_pl.drop(["wt"])\n\n# PyArrow\ntbl.select(["mpg", "hp"])\ntbl.drop_columns(["wt"])'),
    # Block at source line 195
    (195, '# pandas: columns containing "p"\ndf.filter(like="p")\n\n# Polars: regex\ndf_pl.select(pl.col("^.*p$"))\n\n# PyArrow: manual list (no regex selector)\ntbl.select([name for name in tbl.column_names if name.endswith("p")])'),
    # Block at source line 211
    (211, '# pandas\ndf.assign(\n    new_col=lambda d: d["hp"] * 2,\n    hp_wt=lambda d: d["hp"] / d["wt"],\n)\n\n# Polars\ndf_pl.with_columns(\n    (pl.col("hp") * 2).alias("new_col"),\n    (pl.col("hp") / pl.col("wt")).alias("hp_wt"),\n)\n\n# PyArrow\ntbl.append_column("new_col", pc.multiply(tbl["hp"], 2)).append_column(\n    "hp_wt", pc.divide(tbl["hp"], tbl["wt"])\n)'),
    # Block at source line 231
    (231, '# pandas\ndf.assign(mpg=df["mpg"].fillna(0))\n\n# Polars\ndf_pl.with_columns(pl.col("mpg").fill_null(0))\n\n# PyArrow\ntbl.set_column(tbl.schema.get_field_index("mpg"), "mpg", pc.fill_null(tbl["mpg"], 0))'),
    # Block at source line 253
    (253, '# pandas: np.select\ndf.assign(\n    power_class=np.select(\n        [df["hp"] < 100, df["hp"] < 200],\n        ["low", "medium"],\n        default="high",\n    )\n)\n\n# Polars\ndf_pl.with_columns(\n    pl.when(pl.col("hp") < 100).then(pl.lit("low"))\n      .when(pl.col("hp") < 200).then(pl.lit("medium"))\n      .otherwise(pl.lit("high"))\n      .alias("power_class")\n)\n\n# PyArrow\ntbl.append_column(\n    "power_class",\n    pc.if_else(\n        pc.less(tbl["hp"], 100),\n        pa.scalar("low"),\n        pc.if_else(pc.less(tbl["hp"], 200), pa.scalar("medium"), pa.scalar("high")),\n    ),\n)'),
    # Block at source line 287
    (287, '# pandas\ndf.sort_values("mpg", ascending=False, na_position="last")\n\n# Polars\ndf_pl.sort("mpg", descending=True, nulls_last=True)\n\n# PyArrow\ntbl.sort_by([("mpg", "descending")])'),
    # Block at source line 299
    (299, '# pandas\ndf.sort_values(["cyl", "hp"], ascending=[True, False])\n\n# Polars\ndf_pl.sort(["cyl", "hp"], descending=[False, True])\n\n# PyArrow\ntbl.sort_by([("cyl", "ascending"), ("hp", "descending")])'),
    # Block at source line 315
    (315, '# pandas\ndf.rename(columns={"hp": "horsepower", "wt": "weight"})\n\n# Polars\ndf_pl.rename({"hp": "horsepower", "wt": "weight"})\n\n# PyArrow\ntbl.rename_columns(["horsepower" if n == "hp" else "weight" if n == "wt" else n for n in tbl.column_names])'),
    # Block at source line 331
    (331, '# pandas\ndf[["cyl"]].drop_duplicates()\ndf["cyl"].value_counts().sort_index()\n\n# Polars\ndf_pl.select("cyl").unique()\ndf_pl["cyl"].value_counts().sort("cyl")\n\n# PyArrow\npc.unique(tbl["cyl"])\ntbl.group_by("cyl").aggregate([("model", "count")]).sort_by([("cyl", "ascending")])'),
    # Block at source line 346
    (346, '# pandas\ndf["origin"].nunique()\n\n# Polars\ndf_pl["origin"].n_unique()\n\n# PyArrow\npc.count_distinct(tbl["origin"])'),
    # Block at source line 362
    (362, '# pandas\n(\n    df.groupby("cyl", as_index=False)\n      .agg(n=("model", "size"), mean_mpg=("mpg", "mean"))\n      .sort_values("cyl")\n)\n\n# Polars\n(\n    df_pl.group_by("cyl")\n         .agg(n=pl.len(), mean_mpg=pl.col("mpg").mean())\n         .sort("cyl")\n)\n\n# PyArrow\n(\n    tbl.group_by("cyl")\n       .aggregate([("model", "count"), ("mpg", "mean")])\n       .sort_by([("cyl", "ascending")])\n)'),
    # Block at source line 386
    (386, '# pandas\ndf.groupby(["origin", "cyl"], as_index=False).agg(n=("model", "size"))\n\n# Polars\ndf_pl.group_by(["origin", "cyl"]).agg(n=pl.len())\n\n# PyArrow\ntbl.group_by(["origin", "cyl"]).aggregate([("model", "count")])'),
    # Block at source line 400
    (400, '# pandas: transform\ndf.assign(cyl_mean=df.groupby("cyl")["hp"].transform("mean"))\n\n# Polars: over\ndf_pl.with_columns(pl.col("hp").mean().over("cyl").alias("cyl_mean"))\n\n# PyArrow: join the summary back\nsummary = tbl.group_by("cyl").aggregate([("hp", "mean")])\ntbl.join(summary, keys="cyl", join_type="left outer")'),
    # Block at source line 417
    (417, '# pandas\ndf.merge(models, on="model", how="left", validate="many_to_one")\n\n# Polars\ndf_pl.join(models_pl, on="model", how="left", validate="m:1")\n\n# PyArrow\ntbl.join(models_tbl, keys="model", join_type="left outer")'),
    # Block at source line 444
    (444, '# pandas\npd.concat([df.iloc[:4], df.iloc[4:]], ignore_index=True)\n\n# Polars\npl.concat([df_pl.head(4), df_pl.tail(4)], how="vertical")\n\n# PyArrow\npa.concat_tables([tbl.slice(0, 4), tbl.slice(4, 4)])'),
    # Block at source line 461
    (461, '# pandas\nwide.melt(id_vars="id", value_vars=["Jan", "Feb", "Mar"], var_name="month", value_name="temp")\n\n# Polars\nwide_pl.unpivot(index="id", on=["Jan", "Feb", "Mar"], variable_name="month", value_name="temp")\n\n# PyArrow: not a natural operation; convert to pandas/Polars or build with compute functions.'),
    # Block at source line 472
    (472, 'long_pd = wide.melt(id_vars="id", value_vars=["Jan", "Feb", "Mar"], var_name="month", value_name="temp")\nlong_pl = wide_pl.unpivot(index="id", on=["Jan", "Feb", "Mar"], variable_name="month", value_name="temp")\n\n# pandas\nlong_pd.pivot(index="id", columns="month", values="temp").reset_index()\n\n# Polars\nlong_pl.pivot(on="month", index="id", values="temp")'),
    # Block at source line 484
    (484, 'sales = pd.DataFrame({\n    "region": ["East", "East", "West", "West", "East", "West"],\n    "product": ["A", "B", "A", "B", "A", "B"],\n    "revenue": [100, 150, 90, 120, 110, 130],\n})\n\nsales.pivot_table(index="region", columns="product", values="revenue", aggfunc="sum", fill_value=0)'),
    # Block at source line 499
    (499, '# pandas\ndf.assign(\n    upper=df["model"].str.upper(),\n    has_a=df["model"].str.contains("a"),\n    first=df["model"].str[0],\n)\n\n# Polars\ndf_pl.with_columns(\n    upper=pl.col("model").str.to_uppercase(),\n    has_a=pl.col("model").str.contains("a"),\n    first=pl.col("model").str.slice(0, 1),\n)\n\n# PyArrow\ntbl.append_column("upper", pc.utf8_upper(tbl["model"]))\ntbl.append_column("has_a", pc.match_substring(tbl["model"], "a"))'),
    # Block at source line 524
    (524, '# pandas\ndf["mpg"].isna()\ndf["mpg"].fillna(df["mpg"].median())\ndf.dropna(subset=["mpg"])\n\n# Polars\ndf_pl["mpg"].is_null()\ndf_pl.with_columns(pl.col("mpg").fill_null(pl.col("mpg").median()))\ndf_pl.drop_nulls(subset=["mpg"])\n\n# PyArrow\npc.is_null(tbl["mpg"])\npc.fill_null(tbl["mpg"], pc.mean(tbl["mpg"]))\ntbl.filter(pc.is_valid(tbl["mpg"]))'),
    # Block at source line 557
    (557, '# pandas: .iloc is end-exclusive\ndf.iloc[0:5]\n\n# Polars: slice(offset, length)\ndf_pl.slice(0, 5)\n\n# PyArrow: slice(offset, length)\ntbl.slice(0, 5)'),
    # Block at source line 570
    (570, 'df.loc[0:4, ["mpg", "hp"]]     # label-based, inclusive\ndf.iloc[0:5, [4, 2]]           # position-based\ndf_pl.select(["mpg", "hp"]).slice(0, 5)\ntbl.select(["mpg", "hp"]).slice(0, 5)'),
    # Block at source line 582
    (582, '# pandas\ndf.assign(rank_in_cyl=df.groupby("cyl")["hp"].rank(ascending=False, method="first"))\n\n# Polars\ndf_pl.with_columns(pl.col("hp").rank(descending=True).over("cyl").alias("rank_in_cyl"))\n\n# PyArrow: use a group_by + join, or move to Polars/pandas for complex windows.'),
    # Block at source line 594
    (594, '# pandas\ndf.assign(cum_hp=df["hp"].cumsum(), rolling_hp=df["hp"].rolling(3).mean())\n\n# Polars\ndf_pl.with_columns(\n    cum_hp=pl.col("hp").cum_sum(),\n    rolling_hp=pl.col("hp").rolling_mean(window_size=3),\n)'),
    # Block at source line 608
    (608, '# pandas\nset(df["origin"]) & set(models["brand_country"])\n\n# Polars: use is_in / anti joins for table-level set logic\ndf_pl.filter(pl.col("origin").is_in(models_pl["brand_country"].to_list()))\n\n# PyArrow\npc.unique(tbl["origin"])'),
    # Block at source line 636
    (636, '# 1. PyArrow: write a small Parquet dataset, then inspect only the columns you need.\nfrom pathlib import Path\nimport tempfile\n\nimport pyarrow.dataset as ds\nimport pyarrow.parquet as pq\n\ntmp = Path(tempfile.mkdtemp())\ndataset_dir = tmp / "curated" / "sales"\ndataset_dir.mkdir(parents=True)\n\nsales = (\n    df.assign(sale_id=range(1, len(df) + 1))[["sale_id", "origin", "mpg"]]\n    .rename(columns={"origin": "region", "mpg": "amount"})\n    .fillna({"amount": 0.0})\n)\npq.write_table(\n    pa.Table.from_pandas(sales, preserve_index=False),\n    dataset_dir / "part-0.parquet",\n)\n\ndataset = ds.dataset(dataset_dir, format="parquet")\nsubset = dataset.to_table(columns=["sale_id", "region", "amount"])\n\n# 2. Polars: fast feature engineering on the extract.\nimport polars as pl\nfeatures = (\n    pl.from_arrow(subset)\n    .group_by("region")\n    .agg(total=pl.col("amount").sum(), n=pl.len())\n    .sort("total", descending=True)\n)\n\n# 3. pandas: hand off to a library that expects pandas.\npdf = features.to_pandas()\nprint(pdf)'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
