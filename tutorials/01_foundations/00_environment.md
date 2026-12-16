# Lesson 00: Environment & Package Management

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 1: Foundations](../README.md#part-1-foundations) › **Lesson 00 of 26**

[⬅️ Previous: Start here](../../README.md) · [Next: Python language overview ➡️](01_introduction.md)

---
<!-- nav:end -->

## Overview
For R users, moving to Python can feel like leaving a well-manicured garden (CRAN + RStudio) for a much larger, less standardized ecosystem. In R, `install.packages()` is usually all you need. In Python you have several package managers, several ways to isolate projects, and—in Microsoft Fabric—a managed runtime that you do **not** fully control.

This lesson sets up a reproducible environment that will work for the rest of the tutorial and maps cleanly onto Fabric notebooks.

> **Fabric-first mindset:** everything you install locally should have a Fabric equivalent. Local environments are for development; Fabric **Environments** and `%pip install` are how the same code runs in the service.

---

## 1. Why environments matter
In R you typically have one library per R version. In Python, different projects often need different versions of the same package (for example, one project needs `pandas 2.2`, another needs `pandas 3.x`). Installing everything globally is the fastest route to "works on my machine" bugs.

| Feature | R | Python |
| --- | --- | --- |
| Package repository | CRAN / Bioconductor | PyPI (Python Package Index) |
| Install | `install.packages("dplyr")` | `pip install pandas` |
| Load | `library(dplyr)` | `import pandas as pd` |
| Isolation | `renv` (recommended) | `venv`, `uv`, `conda` (essential) |
| Lock file | `renv.lock` | `uv.lock`, `requirements.txt`, `conda-lock` |
| Project metadata | `DESCRIPTION` | `pyproject.toml` |

### The mental model
- **A virtual environment** is a folder containing a Python interpreter and its own `site-packages`.
- **Activating** an environment only changes which interpreter and packages your shell uses.
- **A lock file** records exact versions so a colleague (or a future Fabric run) gets the same result.

---

## 2. The recommended local setup: `uv`
`uv` is a fast package and environment manager written in Rust. It is the closest thing Python has to a modern, "just works" R workflow.

```bash
# Install uv (macOS/Linux; see docs for Windows)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create a project in the current folder
uv init --python 3.12

# Add the core data stack
uv add pandas polars pyarrow numpy

# Add development tools
uv add --dev jupyterlab ipykernel pytest ruff

# Reproduce an environment exactly from the lock file
uv sync
```

After `uv init`, the project has a `pyproject.toml` (dependencies) and `uv.lock` (exact versions). Commit both. Do **not** commit `.venv/`.

### Running code without activating
`uv run` is convenient and avoids "which Python am I using?" mistakes:

```bash
uv run python analysis.py
uv run jupyter lab
```

---

## 3. Alternatives you will still encounter

### Option A: `venv` + `pip` (built in)
This is the lowest-common-denominator approach and works everywhere Python is installed.

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Option B: Conda / Miniconda
Conda is common in scientific computing because it can install non-Python dependencies (CUDA, MKL, GDAL). It is also useful when you need an older Python version.

```bash
conda create -n research python=3.12
conda activate research
conda install pandas polars pyarrow jupyterlab
```

### Option C: Fabric notebooks
Fabric is managed. You usually install into the **notebook session** or attach a Fabric **Environment**:

```python
# In a Fabric notebook cell
%pip install polars pyarrow deltalake
```

Important Fabric rules:
- `%pip install` affects the current Spark session and may require a restart.
- For scheduled jobs and pipelines, put packages in a **Fabric Environment** instead of relying on a notebook cell.
- Pin versions. A silent package upgrade can change results between runs.
- The Fabric runtime already includes `pandas`, `pyarrow`, `numpy`, `scikit-learn`, and Spark. Check what is preinstalled before adding packages.

---

## 4. This tutorial's dependency sets
The repository includes two files:

| File | Purpose |
| --- | --- |
| `requirements.txt` | The core stack used by the lessons (pandas, Polars, PyArrow, plotting, stats, scikit-learn, PyMC, PyTorch). |
| `requirements-optional.txt` | Specialized or optional packages (Plotnine, XGBoost, Delta Lake, DuckDB, Streamlit, Shiny, pyodbc, Semantic Link, MLflow). |

Install the core stack:

```bash
uv pip install -r requirements.txt
```

Install everything, including the optional lessons:

```bash
uv pip install -r requirements.txt -r requirements-optional.txt
```

If you use Fabric, install the same versions in a Fabric Environment or at the top of your notebook. The tutorial is written so that the core data lessons only need `pandas`, `polars`, `pyarrow`, and `numpy`.

---

## 5. Import conventions
These aliases are community standards. Use them consistently; other analysts will immediately recognize your code.

```python
import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import pyarrow.parquet as pq
import matplotlib.pyplot as plt
```

Check what is available in your current environment:

```python
import importlib.util

packages = [
    "numpy", "pandas", "polars", "pyarrow",
    "matplotlib", "seaborn", "plotly", "plotnine",
    "statsmodels", "sklearn", "pymc", "torch",
    "sqlalchemy", "deltalake", "duckdb", "streamlit",
]

for name in packages:
    status = "installed" if importlib.util.find_spec(name) else "missing"
    print(f"{name:12} {status}")
```

A quick smoke test of the three data libraries:

```python
import pandas as pd
import polars as pl
import pyarrow as pa

pdf = pd.DataFrame({"id": [1, 2], "value": [10.5, 20.3]})
pldf = pl.from_pandas(pdf)
table = pa.Table.from_pandas(pdf, preserve_index=False)

print(pdf)
print(pldf)
print(table)
```

---

## 6. Which data library should I use?
You will learn all three in Section 2. For now, keep this rule of thumb:

| Situation | Start with |
| --- | --- |
| Familiar Tidyverse-style work, broad package compatibility | **pandas** |
| Fast single-machine transformations, lazy scans, large Parquet files | **Polars** |
| File formats, Parquet/Delta, Spark interop, zero-copy exchange | **PyArrow** |
| Data already in OneLake and too large for one machine | **Spark** in a Fabric notebook |

They are not mutually exclusive. A common Fabric pattern is: **PyArrow** reads Parquet/Delta, **Polars** or **pandas** transforms it, and **Spark** handles data that does not fit on one node.

---

## 7. Quarto: the R Markdown successor
Quarto is language-agnostic and renders `.qmd` files with Python, R, or both. It is covered in Lesson 23, but the setup is simple:

```bash
quarto check
quarto render report.qmd
```

In a `.qmd` file, Python chunks use `{python}` instead of `{r}`. Quarto uses the Python environment that is active when you render, so activate your `uv`/`venv`/`conda` environment first.

---

## 🏆 Challenge Exercise: Fresh Start
1. **Create** a new project with `uv init` (or a `venv` if you prefer).
2. **Install** `pandas`, `polars`, `pyarrow`, `matplotlib`, and `jupyterlab`.
3. **Verify** the install by running the smoke-test block above.
4. **Freeze** your environment: with `uv`, commit `pyproject.toml` and `uv.lock`; with `pip`, run `pip freeze > requirements.txt`.
5. **Fabric check:** open a Fabric notebook and run `%pip list` (or `!pip list`) to see which versions are already available. Compare them with your local versions. Which packages would you need to install in a Fabric Environment?

---

<!-- footer-nav:start -->
[⬅️ Previous: Start here](../../README.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Python language overview ➡️](01_introduction.md)
<!-- footer-nav:end -->
