"""Auto-generated from tutorials/10_sharing/02_fabric.md. Do not edit by hand."""

# Source: tutorials/10_sharing/02_fabric.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 74
    (74, '# Install packages for the current session\n# %pip install polars\n\n# Run a cell as Python (driver-side) instead of PySpark\n# %%python\n\n# Show the default Lakehouse path\n# %ls /lakehouse/default/'),
    # Block at source line 88
    (88, 'from pathlib import Path\nimport tempfile\n\nimport pandas as pd\n\nbase = Path("/lakehouse/default")  # inside Fabric\nif not base.exists():\n    base = Path(tempfile.mkdtemp())  # local fallback for this tutorial\n\nfiles = base / "Files"\ntables = base / "Tables"\n(files / "raw").mkdir(parents=True, exist_ok=True)\ntables.mkdir(parents=True, exist_ok=True)\n\ndf = pd.DataFrame({\n    "county": ["A", "B", "C"],\n    "population": [10_000, 25_000, 7_500],\n    "year": [2024, 2024, 2024],\n})\n\ndf.to_csv(files / "raw" / "county_population.csv", index=False)\nprint(df)'),
    # Block at source line 137
    (137, 'from pathlib import Path\n\ntry:\n    from deltalake import write_deltalake\n\n    table_path = str(tables / "bronze_county_population")\n    write_deltalake(table_path, df, mode="overwrite")\n    print("Wrote Delta table:", table_path)\nexcept ImportError:\n    print("Install \'deltalake\' locally; it is built in to Fabric Spark.")\nexcept Exception as exc:\n    print(f"Delta write skipped: {exc}")'),
    # Block at source line 153
    (153, 'try:\n    spark_df = spark.createDataFrame(df)\n    (\n        spark_df.write\n        .format("delta")\n        .mode("overwrite")\n        .option("overwriteSchema", "true")\n        .saveAsTable("bronze_county_population")\n    )\n    print("Wrote managed Delta table")\nexcept NameError:\n    print("Spark is only available in a Fabric/Spark environment.")'),
    # Block at source line 169
    (169, 'import polars as pl\n\ndf_pl = pl.from_pandas(df)\n\ntry:\n    df_pl.write_delta(str(tables / "bronze_county_population_pl"), mode="overwrite")\n    print("Wrote Delta table from Polars")\nexcept Exception as exc:\n    print(f"Polars Delta write skipped: {exc}")'),
    # Block at source line 184
    (184, 'try:\n    from deltalake import DeltaTable\n\n    table = DeltaTable(str(tables / "bronze_county_population"))\n    print(table.to_pandas())\nexcept Exception as exc:\n    print(f"Delta read skipped: {exc}")'),
    # Block at source line 195
    (195, 'try:\n    history = DeltaTable(str(tables / "bronze_county_population")).history()\n    print(history[:3])\n\n    version_zero = DeltaTable(str(tables / "bronze_county_population"), version=0)\n    print(version_zero.to_pandas())\nexcept Exception as exc:\n    print(f"Time travel skipped: {exc}")'),
    # Block at source line 220
    (220, 'try:\n    import notebookutils\n\n    secret = notebookutils.credentials.getSecret(\n        "https://my-key-vault.vault.azure.net/",\n        "sql-password",\n    )\n    print("Secret retrieved:", secret is not None)\nexcept Exception as exc:\n    print(f"notebookutils is only available in Fabric: {exc}")'),
    # Block at source line 236
    (236, 'try:\n    result = notebookutils.notebook.run(\n        "ingest_census",\n        timeout=3600,\n        arguments={"year": "2024", "region": "North"},\n    )\n    print("Child notebook finished:", result)\nexcept Exception as exc:\n    print(f"notebookutils.notebook.run skipped: {exc}")'),
    # Block at source line 251
    (251, 'try:\n    notebookutils.fs.ls("Files/raw")\n    notebookutils.fs.cp("Files/raw/county_population.csv", "Files/archive/county_population.csv")\n    print("File operations completed")\nexcept Exception as exc:\n    print(f"notebookutils.fs skipped: {exc}")'),
    # Block at source line 275
    (275, 'try:\n    spark_df = spark.table("bronze_county_population")\n    pdf = spark_df.limit(1000).toPandas()\n    print(pdf.head())\nexcept NameError:\n    print("Spark is only available in a Fabric/Spark environment.")'),
    # Block at source line 287
    (287, 'try:\n    arrow_table = spark_df.toPandas().to_numpy()  # simple, but goes through pandas\n    # For high-volume exchange, prefer Arrow-optimized Python UDFs or\n    # spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")\n    print(type(arrow_table))\nexcept NameError:\n    print("Spark is only available in a Fabric/Spark environment.")'),
    # Block at source line 300
    (300, 'import pyarrow as pa\nimport pyarrow.parquet as pq\n\narrow_table = pa.Table.from_pandas(df, preserve_index=False)\nparquet_path = files / "raw" / "county_population.parquet"\npq.write_table(arrow_table, parquet_path, compression="snappy")\nprint(pq.read_table(parquet_path).schema)'),
    # Block at source line 340
    (340, '# Fabric passes parameters as variables when configured.\ntry:\n    run_date = run_date  # noqa: F821 - provided by the pipeline/notebook parameter\nexcept NameError:\n    run_date = "2026-01-01"\n\nprint("Processing:", run_date)'),
    # Block at source line 368
    (368, '# Example: enable Arrow for pandas conversions\ntry:\n    spark.conf.set("spark.sql.execution.arrow.pyspark.enabled", "true")\n    print("Arrow enabled for Spark conversions")\nexcept NameError:\n    print("Spark is only available in a Fabric/Spark environment.")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
