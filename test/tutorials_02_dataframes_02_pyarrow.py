"""Auto-generated from tutorials/02_dataframes/02_pyarrow.md. Do not edit by hand."""

# Source: tutorials/02_dataframes/02_pyarrow.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 40
    (40, 'import pyarrow as pa\n\ntable = pa.table({\n    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],\n    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],\n    "hp": [110, 95, 245, 62, 180, 205, 60, 130],\n    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],\n    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, None],\n    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],\n})\n\nprint(table)\nprint(table.schema)\nprint(table.num_rows, table.num_columns)'),
    # Block at source line 62
    (62, 'schema = pa.schema([\n    ("model", pa.string()),\n    ("cyl", pa.int8()),\n    ("hp", pa.int16()),\n    ("wt", pa.float32()),\n    ("mpg", pa.float64()),\n    ("origin", pa.string()),\n])\n\ntyped_table = pa.Table.from_pylist(table.to_pylist(), schema=schema)\nprint(typed_table.schema)'),
    # Block at source line 77
    (77, 'hp = table["hp"]\nprint(type(hp))              # ChunkedArray\nprint(hp.type)\n\n# Combine chunks into a single contiguous array\nhp_array = hp.combine_chunks()\nprint(type(hp_array))        # Array\n\n# A RecordBatch is a horizontal slice with a shared schema\nbatch = table.to_batches(max_chunksize=3)[0]\nprint(batch.num_rows, batch.schema)\n\n# A Table can be rebuilt from batches\nprint(pa.Table.from_batches([batch]))'),
    # Block at source line 101
    (101, 'import pyarrow.compute as pc\n\nenriched = table.append_column(\n    "hp_per_wt", pc.divide(table["hp"], table["wt"])\n).append_column(\n    "power_class",\n    pc.if_else(\n        pc.less(table["hp"], 100),\n        pa.scalar("low"),\n        pc.if_else(pc.less(table["hp"], 200), pa.scalar("medium"), pa.scalar("high")),\n    ),\n)\n\nprint(enriched.select(["model", "hp", "hp_per_wt", "power_class"]))'),
    # Block at source line 131
    (131, 'print(pc.mean(table["hp"]))\nprint(pc.sum(table["mpg"]))\nprint(pc.min_max(table["hp"]))\nprint(pc.utf8_upper(table["model"]))'),
    # Block at source line 143
    (143, 'import pandas as pd\nimport polars as pl\n\n# Arrow -> pandas\npdf = table.to_pandas()\nprint(pdf.dtypes)\n\n# Arrow -> pandas with Arrow-backed dtypes (best for round-trips)\npdf_arrow = table.to_pandas(types_mapper=pd.ArrowDtype)\nprint(pdf_arrow.dtypes)\n\n# pandas -> Arrow\nback_to_arrow = pa.Table.from_pandas(pdf_arrow, preserve_index=False)\nprint(back_to_arrow.schema)\n\n# Arrow -> Polars\npldf = pl.from_arrow(table)\nprint(pldf)\n\n# Polars -> Arrow\nprint(pldf.to_arrow().schema)'),
    # Block at source line 179
    (179, '# Convert an existing pandas DataFrame to Arrow-backed dtypes\narrow_typed = pdf.convert_dtypes(dtype_backend="pyarrow")\nprint(arrow_typed.dtypes)'),
    # Block at source line 197
    (197, 'from pathlib import Path\nimport tempfile\n\nimport pyarrow.parquet as pq\n\ntmp = Path(tempfile.mkdtemp())\nparquet_path = tmp / "cars.parquet"\n\npq.write_table(\n    typed_table,\n    parquet_path,\n    compression="zstd",\n    row_group_size=100_000,\n    write_statistics=True,\n)\n\nread_back = pq.read_table(parquet_path)\nprint(read_back.schema)\nprint(read_back.num_rows)'),
    # Block at source line 220
    (220, 'parquet_file = pq.ParquetFile(parquet_path)\nmetadata = parquet_file.metadata\n\nprint("Rows:", metadata.num_rows)\nprint("Row groups:", metadata.num_row_groups)\nprint("Created by:", metadata.created_by)\nprint(metadata.schema)\nprint(metadata.row_group(0).column(0))'),
    # Block at source line 243
    (243, '# Read only two columns\nsubset = pq.read_table(parquet_path, columns=["model", "hp"])\nprint(subset)\n\n# Read row groups selectively (advanced)\npf = pq.ParquetFile(parquet_path)\nfirst_group = pf.read_row_group(0, columns=["model", "mpg"])\nprint(first_group)'),
    # Block at source line 255
    (255, 'pf = pq.ParquetFile(parquet_path)\nfor batch in pf.iter_batches(batch_size=3, columns=["model", "hp"]):\n    print(batch.to_pydict())'),
    # Block at source line 269
    (269, 'import pyarrow.dataset as ds\n\ndataset_dir = tmp / "cars_dataset"\nds.write_dataset(\n    typed_table,\n    base_dir=dataset_dir,\n    format="parquet",\n    partitioning=["origin"],\n    partitioning_flavor="hive",\n    existing_data_behavior="overwrite_or_ignore",\n)\n\nprint(sorted(p.name for p in dataset_dir.rglob("*.parquet")))'),
    # Block at source line 296
    (296, 'dataset = ds.dataset(dataset_dir, format="parquet", partitioning="hive")\n\nresult = dataset.to_table(\n    columns=["model", "hp", "origin"],\n    filter=(ds.field("hp") > 100) & (ds.field("origin") == "Japan"),\n)\nprint(result)'),
    # Block at source line 309
    (309, 'print(dataset.to_table(columns=["model"], filter=ds.field("hp") > 100).schema)'),
    # Block at source line 315
    (315, 'scanner = dataset.scanner(columns=["model", "hp"], filter=ds.field("hp") > 100)\nfor batch in scanner.to_batches():\n    print(batch.num_rows)'),
    # Block at source line 322
    (322, 'files = [str(p) for p in dataset_dir.rglob("*.parquet")]\nmulti = ds.dataset(files, format="parquet")\nprint(multi.to_table(columns=["model"]).num_rows)'),
    # Block at source line 333
    (333, 'import pyarrow.feather as feather\nimport pyarrow.ipc as ipc\n\nfeather_path = tmp / "cars.feather"\nfeather.write_feather(typed_table, feather_path, compression="zstd")\nprint(feather.read_table(feather_path).schema)\n\nipc_path = tmp / "cars.arrow"\nwith pa.OSFile(str(ipc_path), "wb") as sink:\n    with ipc.new_file(sink, typed_table.schema) as writer:\n        writer.write_table(typed_table)\n\nwith pa.OSFile(str(ipc_path), "rb") as source:\n    with ipc.open_file(source) as reader:\n        print(reader.read_all().num_rows)'),
    # Block at source line 366
    (366, 'import pyarrow.fs as fs\n\n# Local filesystem\nlocal = fs.LocalFileSystem()\nprint(local.get_file_info(str(parquet_path)))\n\n# Cloud filesystems require credentials and optional packages:\n# - Azure: adlfs or the Azure SDK\n# - S3: s3fs\n# - GCS: gcsfs\n#\n# Example shape (not executed here):\n# azure = fs.AzureBlobFileSystem(account_name="...", account_key="...")\n# dataset = ds.dataset("abfss://...", filesystem=azure, format="parquet")'),
    # Block at source line 388
    (388, 'try:\n    from deltalake import DeltaTable\n\n    # Example path; replace with a real Lakehouse table.\n    dt = DeltaTable("Tables/silver_sales")\n    arrow_table = dt.to_pyarrow_table()\n    print(arrow_table.schema)\nexcept Exception as exc:\n    print(f"Delta example requires deltalake and a real table path: {exc}")'),
    # Block at source line 405
    (405, '# Select and filter\nselected = table.select(["model", "origin", "hp"]).filter(pc.greater(table["hp"], 100))\nprint(selected)\n\n# Sort\nindices = pc.sort_indices(table, sort_keys=[("hp", "descending")])\nprint(table.take(indices).select(["model", "hp"]))\n\n# Group by (simple aggregation)\nsummary = (\n    table.group_by("origin")\n    .aggregate([("hp", "mean"), ("hp", "max"), ("model", "count")])\n    .sort_by([("hp_mean", "descending")])\n)\nprint(summary)\n\n# Join\ncountries = pa.table({\n    "origin": ["Japan", "USA", "Germany", "Korea", "Sweden"],\n    "region": ["Asia", "Americas", "Europe", "Asia", "Europe"],\n})\njoined = table.join(countries, keys="origin", join_type="left outer")\nprint(joined.select(["model", "origin", "region"]))'),
    # Block at source line 452
    (452, '# Inside a Fabric notebook, this pattern avoids collecting the full table.\ntry:\n    spark_df = spark.table("silver_sales")\n    arrow_batches = spark_df.toArrow()   # not available in all Spark versions\nexcept Exception:\n    print("Use spark_df.toPandas() for small results, or write Parquet and read with PyArrow.")'),
    # Block at source line 464
    (464, 'from pathlib import Path\n\n# 1. Spark does the heavy lifting and writes Parquet.\ntry:\n    spark_df = spark.table("silver_sales").filter("amount > 0")\n    output = "Files/curated/sales_positive"\n    spark_df.write.mode("overwrite").parquet(output)\nexcept NameError:\n    output = None\n    print("Spark is not available locally.")\n\n# 2. PyArrow reads only the columns needed for the final analysis.\nif output:\n    import pyarrow.dataset as ds\n    dataset = ds.dataset(output, format="parquet")\n    arrow_table = dataset.to_table(columns=["sale_id", "amount"])\n    print(arrow_table.num_rows)'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
