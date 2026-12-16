"""Auto-generated from tutorials/08_advanced_topics/02_databases.md. Do not edit by hand."""

# Source: tutorials/08_advanced_topics/02_databases.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 27
    (27, 'from pathlib import Path\nimport tempfile\n\nimport pandas as pd\nfrom sqlalchemy import create_engine, text\n\ntmp = Path(tempfile.mkdtemp())\ndb_path = tmp / "research.db"\nengine = create_engine(f"sqlite:///{db_path}")\n\nsales = pd.DataFrame({\n    "sale_id": [1, 2, 3, 4, 5],\n    "region": ["East", "West", "East", "West", "East"],\n    "amount": [100.0, 150.0, 90.0, 120.0, 110.0],\n})\n\nsales.to_sql("sales", engine, if_exists="replace", index=False)\n\nprint(pd.read_sql("SELECT * FROM sales", engine))'),
    # Block at source line 52
    (52, 'query = text("SELECT region, SUM(amount) AS total FROM sales WHERE amount >= :minimum GROUP BY region")\n\nwith engine.connect() as conn:\n    result = pd.read_sql(query, conn, params={"minimum": 100})\n\nprint(result)'),
    # Block at source line 62
    (62, 'summary = pd.read_sql(\n    "SELECT region, SUM(amount) AS total, COUNT(*) AS n FROM sales GROUP BY region",\n    engine,\n)\n\nsummary.to_sql("region_summary", engine, if_exists="replace", index=False)\nprint(pd.read_sql("SELECT * FROM region_summary ORDER BY total DESC", engine))'),
    # Block at source line 75
    (75, 'for chunk in pd.read_sql("SELECT * FROM sales", engine, chunksize=2):\n    print("chunk:")\n    print(chunk)'),
    # Block at source line 111
    (111, 'import urllib.parse\n\nfrom sqlalchemy import create_engine\n\nparams = urllib.parse.quote_plus(\n    "DRIVER={ODBC Driver 18 for SQL Server};"\n    "SERVER=myserver.database.windows.net;"\n    "DATABASE=research;"\n    "Trusted_Connection=yes;"\n    "Encrypt=yes;"\n    "TrustServerCertificate=no;"\n)\n\ntry:\n    sql_engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")\n    print("SQL Server engine created")\nexcept Exception as exc:\n    sql_engine = None\n    print(f"SQL Server driver not available: {exc}")'),
    # Block at source line 136
    (136, 'import os\nimport urllib.parse\n\nuser = os.getenv("SQL_USER")\npassword = os.getenv("SQL_PASSWORD")\n\nparams = urllib.parse.quote_plus(\n    "DRIVER={ODBC Driver 18 for SQL Server};"\n    "SERVER=myserver.database.windows.net;"\n    "DATABASE=research;"\n    f"UID={user};PWD={password};"\n    "Encrypt=yes;"\n    "TrustServerCertificate=no;"\n)\n\n# Prefer the ODBC connection-string form; it handles special characters safely.\ntry:\n    sql_engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")\n    print("SQL Server engine created")\nexcept Exception as exc:\n    sql_engine = None\n    print(f"SQL Server driver not available: {exc}")'),
    # Block at source line 164
    (164, 'params = urllib.parse.quote_plus(\n    "DRIVER={ODBC Driver 18 for SQL Server};"\n    "SERVER=myserver.database.windows.net;"\n    "DATABASE=research;"\n    "Authentication=ActiveDirectoryInteractive;"\n    "Encrypt=yes;"\n    "TrustServerCertificate=no;"\n)\n\n# sql_engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")'),
    # Block at source line 180
    (180, '# Service principal (credentials from environment/Key Vault)\nparams = urllib.parse.quote_plus(\n    "DRIVER={ODBC Driver 18 for SQL Server};"\n    "SERVER=myserver.database.windows.net;"\n    "DATABASE=research;"\n    f"UID={os.getenv(\'AZURE_CLIENT_ID\')};"\n    f"PWD={os.getenv(\'AZURE_CLIENT_SECRET\')};"\n    "Authentication=ActiveDirectoryServicePrincipal;"\n    "Encrypt=yes;"\n)\n\n# Managed identity (for Azure-hosted compute)\n# params = urllib.parse.quote_plus(\n#     "DRIVER={ODBC Driver 18 for SQL Server};"\n#     "SERVER=myserver.database.windows.net;"\n#     "DATABASE=research;"\n#     "Authentication=ActiveDirectoryMsi;"\n#     "Encrypt=yes;"\n# )'),
    # Block at source line 203
    (203, '# If a SQL Server engine was created, test it. Otherwise, fall back to the local SQLite engine.\ntest_engine = sql_engine if "sql_engine" in globals() and sql_engine is not None else engine\n\ntry:\n    with test_engine.connect() as conn:\n        result = pd.read_sql("SELECT * FROM sales LIMIT 5", conn)\n    print(result)\nexcept Exception as exc:\n    print(f"Could not connect: {exc}")'),
    # Block at source line 223
    (223, 'pdf = pd.read_sql("SELECT * FROM sales", engine, dtype_backend="pyarrow")\nprint(pdf.dtypes)'),
    # Block at source line 231
    (231, 'import polars as pl\n\ntry:\n    pl_df = pl.read_database("SELECT * FROM sales", connection=engine)\n    print(pl_df)\nexcept Exception as exc:\n    print(f"Polars database read failed; fall back to pandas: {exc}")'),
    # Block at source line 243
    (243, '# Example shape; connectorx/driver support varies by database.\n# pl_df = pl.read_database_uri("SELECT * FROM sales", uri="sqlite:///research.db")'),
    # Block at source line 250
    (250, 'pl_from_pandas = pl.from_pandas(pd.read_sql("SELECT * FROM sales", engine))\nprint(pl_from_pandas)'),
    # Block at source line 256
    (256, 'import pyarrow as pa\n\narrow_table = pa.Table.from_pandas(\n    pd.read_sql("SELECT * FROM sales", engine, dtype_backend="pyarrow"),\n    preserve_index=False,\n)\nprint(arrow_table.schema)'),
    # Block at source line 289
    (289, 'import os\nimport urllib.parse\nfrom sqlalchemy import create_engine\n\nserver = os.getenv("FABRIC_SQL_SERVER", "<workspace>.datawarehouse.fabric.microsoft.com")\ndatabase = os.getenv("FABRIC_SQL_DATABASE", "<warehouse-or-lakehouse>")\n\nparams = urllib.parse.quote_plus(\n    "DRIVER={ODBC Driver 18 for SQL Server};"\n    f"SERVER={server};"\n    f"DATABASE={database};"\n    "Authentication=ActiveDirectoryInteractive;"\n    "Encrypt=yes;"\n    "TrustServerCertificate=no;"\n)\n\n# fabric_engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")'),
    # Block at source line 312
    (312, 'try:\n    with fabric_engine.connect() as conn:\n        top = pd.read_sql("SELECT TOP 100 * FROM dbo.sales", conn, dtype_backend="pyarrow")\n    print(top)\nexcept Exception as exc:\n    print(f"Fabric SQL endpoint example skipped: {exc}")'),
    # Block at source line 326
    (326, 'try:\n    import notebookutils\n    token = notebookutils.credentials.getToken("https://database.windows.net/")\n    print("Got a token:", token is not None)\nexcept Exception as exc:\n    print(f"notebookutils is only available in Fabric: {exc}")'),
    # Block at source line 349
    (349, '# Only run against a real Warehouse; SQLite is used here for the runnable path.\nsummary.to_sql("region_summary", engine, if_exists="replace", index=False)\nprint("Rows written:", len(summary))'),
    # Block at source line 356
    (356, '# Inside a Fabric notebook\ntry:\n    spark_df = spark.createDataFrame(summary)\n    spark_df.write.format("delta").mode("overwrite").saveAsTable("gold_region_summary")\n    print("Wrote Delta table")\nexcept NameError:\n    print("Spark is only available inside a Fabric notebook.")'),
    # Block at source line 386
    (386, '# Aggregate in SQL, not in Python, when the table is large.\nquery = """\nSELECT region,\n       COUNT(*) AS n,\n       AVG(amount) AS mean_amount\nFROM sales\nGROUP BY region\nORDER BY mean_amount DESC\n"""\nprint(pd.read_sql(query, engine, dtype_backend="pyarrow"))'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
