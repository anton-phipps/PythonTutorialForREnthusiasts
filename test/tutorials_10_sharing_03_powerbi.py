"""Auto-generated from tutorials/10_sharing/03_powerbi.md. Do not edit by hand."""

# Source: tutorials/10_sharing/03_powerbi.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 54
    (54, 'import pandas as pd\n\ncounty = pd.DataFrame({\n    "county": ["A", "B", "C"],\n    "year": [2024, 2024, 2024],\n    "population": [10_000, 25_000, 7_500],\n})\n\ngold = (\n    county.groupby("year", as_index=False)["population"]\n    .sum()\n    .rename(columns={"population": "total_population"})\n)\nprint(gold)'),
    # Block at source line 103
    (103, '# Power Query Python example\nimport pandas as pd\n\ndataset = pd.DataFrame({\n    "id": [1, 2, 3],\n    "value": [10.5, 20.3, 15.8],\n    "group": ["A", "B", "A"],\n})\n\ndataset["value_z"] = (\n    dataset["value"] - dataset["value"].mean()\n) / dataset["value"].std(ddof=0)'),
    # Block at source line 147
    (147, 'import matplotlib.pyplot as plt\nimport pandas as pd\n\n# \'dataset\' is provided by Power BI; do not assign it.\ndf = dataset.groupby("group", as_index=False)["value"].mean()\n\nfig, ax = plt.subplots(figsize=(4, 3))\nax.bar(df["group"], df["value"], color="steelblue")\nax.set_ylabel("Mean value")\nax.set_title("Mean value by group")\nplt.tight_layout()\nplt.show()'),
    # Block at source line 178
    (178, 'try:\n    import sempy.fabric as fabric\n\n    datasets = fabric.list_datasets()\n    print(datasets[["Dataset Name", "Workspace Name"]])\nexcept ImportError:\n    print("sempy is optional; install it with \'pip install semantic-link\'.")\nexcept Exception as exc:\n    print(f"Semantic Link requires a Fabric workspace: {exc}")'),
    # Block at source line 191
    (191, 'try:\n    import sempy.fabric as fabric\n\n    result = fabric.evaluate_dax(\n        dataset="Sales Model",\n        dax_string="""\n        EVALUATE\n        SUMMARIZECOLUMNS(\n            \'Date\'[Year],\n            "Revenue", [Total Revenue]\n        )\n        """,\n    )\n    print(result)\nexcept Exception as exc:\n    print(f"DAX evaluation skipped: {exc}")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
