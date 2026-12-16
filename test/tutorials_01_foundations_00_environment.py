"""Auto-generated from tutorials/01_foundations/00_environment.md. Do not edit by hand."""

# Source: tutorials/01_foundations/00_environment.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 101
    (101, '# In a Fabric notebook cell\n# %pip install polars pyarrow deltalake'),
    # Block at source line 141
    (141, 'import numpy as np\nimport pandas as pd\nimport polars as pl\nimport pyarrow as pa\nimport pyarrow.parquet as pq\nimport matplotlib.pyplot as plt'),
    # Block at source line 152
    (152, 'import importlib.util\n\npackages = [\n    "numpy", "pandas", "polars", "pyarrow",\n    "matplotlib", "seaborn", "plotly", "plotnine",\n    "statsmodels", "sklearn", "pymc", "torch",\n    "sqlalchemy", "deltalake", "duckdb", "streamlit",\n]\n\nfor name in packages:\n    status = "installed" if importlib.util.find_spec(name) else "missing"\n    print(f"{name:12} {status}")'),
    # Block at source line 169
    (169, 'import pandas as pd\nimport polars as pl\nimport pyarrow as pa\n\npdf = pd.DataFrame({"id": [1, 2], "value": [10.5, 20.3]})\npldf = pl.from_pandas(pdf)\ntable = pa.Table.from_pandas(pdf, preserve_index=False)\n\nprint(pdf)\nprint(pldf)\nprint(table)'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
