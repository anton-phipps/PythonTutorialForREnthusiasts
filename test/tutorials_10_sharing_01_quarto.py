"""Auto-generated from tutorials/10_sharing/01_quarto.md. Do not edit by hand."""

# Source: tutorials/10_sharing/01_quarto.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 144
    (144, '#| label: tbl-summary\n#| tbl-cap: "Summary statistics"\n#| echo: false\n\nimport pandas as pd\n\ndf = pd.DataFrame({"value": [10, 20, 30]})\ndf.describe()'),
    # Block at source line 193
    (193, '#| echo: false\ntry:\n    region = params["region"]\n    year = params["year"]\nexcept NameError:\n    # Local fallback; Quarto injects `params` when the document is rendered.\n    region, year = "North", 2025\n\nprint(f"Region: {region}, Year: {year}")'),
    # Block at source line 306
    (306, 'from pathlib import Path\nimport shutil\nimport subprocess\n\nreport_dir = Path.cwd()\nreport = report_dir / "report.qmd"\n\nif shutil.which("quarto") and report.exists():\n    subprocess.run(["quarto", "render", str(report), "--to", "html"], check=True)\nelse:\n    print("Skipping render: quarto CLI or report.qmd is not available locally.")\n\nhtml = report_dir / "report.html"\n# In a Fabric notebook, the Lakehouse is mounted at /lakehouse/default/.\n# Locally, write to a project-relative fallback.\nlakehouse = Path("/lakehouse/default")\nbase = lakehouse if lakehouse.exists() else report_dir\ntarget = base / "Files" / "reports" / "report.html"\ntarget.parent.mkdir(parents=True, exist_ok=True)\n\nif html.exists():\n    target.write_bytes(html.read_bytes())\n    print(target)\nelse:\n    print("No rendered HTML found; nothing copied.")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
