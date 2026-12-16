"""Auto-generated from tutorials/01_foundations/02_jupyter.md. Do not edit by hand."""

# Source: tutorials/01_foundations/02_jupyter.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 123
    (123, 'from IPython.display import display\n\ndisplay({"status": "ok"})\nprint("This also prints")'),
    # Block at source line 174
    (174, 'from pathlib import Path\nimport random\n\nimport numpy as np\n\nPROJECT_ROOT = Path.cwd()          # adjust if the notebook lives in a subfolder\nDATA_DIR = PROJECT_ROOT / "data"\nDATA_DIR.mkdir(exist_ok=True)\n\nRANDOM_SEED = 42\nrandom.seed(RANDOM_SEED)\nnp.random.seed(RANDOM_SEED)\n\nprint(PROJECT_ROOT)'),
    # Block at source line 207
    (207, '# Check the runtime and Spark version\nimport sys\nprint(sys.version)\n\ntry:\n    print(spark.version)\nexcept NameError:\n    print("Spark is only available inside a Fabric notebook.")'),
    # Block at source line 241
    (241, '# Inside a Fabric notebook attached to a lakehouse\n# Files/ holds raw files; Tables/ holds managed Delta tables.\ntry:\n    raw = spark.read.csv("Files/raw/sales.csv", header=True, inferSchema=True)\n    raw.write.format("delta").mode("overwrite").saveAsTable("bronze_sales")\n\n    silver = spark.table("bronze_sales")\n    silver.show(5)\nexcept NameError:\n    print("Spark is only available inside a Fabric notebook.")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
