# Lesson 02: Jupyter Notebooks, VS Code & Fabric Notebooks

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 1: Foundations](../README.md#part-1-foundations) › **Lesson 02 of 26**

[⬅️ Previous: Python language overview](01_introduction.md) · [Next: pandas fundamentals ➡️](../02_dataframes/00_pandas.md)

---
<!-- nav:end -->

## Overview
R users usually live in RStudio. In Python, the equivalent experience is split across three tools:

1. **JupyterLab** — the web-based notebook environment.
2. **VS Code** — a general-purpose IDE with excellent notebook support.
3. **Fabric notebooks** — managed, Spark-backed notebooks inside Microsoft Fabric.

You do not need to choose one forever. Most analysts develop locally in VS Code or JupyterLab and then move the code into a Fabric notebook or a `.py` module for production.

---

## 1. JupyterLab: the notebook standard
A notebook is a sequence of **cells**:

- **Code cells** run Python. Press `Shift + Enter` to run and move to the next cell.
- **Markdown cells** contain documentation, equations, and images.
- **Raw cells** are rarely used (for example, to emit LaTeX or custom formats).

The **kernel** is the Python process executing your code. The kernel keeps state between cells, which is convenient but can hide bugs.

> **Rule:** before trusting a notebook, choose **Kernel → Restart Kernel and Run All Cells**. If the result changes, you had hidden state.

### Installing JupyterLab
```bash
uv add --dev jupyterlab ipykernel
uv run jupyter lab
```

If you use a project environment, register it as a kernel so the notebook can find it:

```bash
uv run python -m ipykernel install --user --name python-tutorial --display-name "Python (tutorial)"
```

---

## 2. VS Code: the closest thing to RStudio
VS Code with the **Python** and **Jupyter** extensions feels familiar to RStudio users:

| RStudio feature | VS Code equivalent |
| --- | --- |
| Environment pane | **Variables** view in the Jupyter notebook / debugger |
| Source editor | Standard editor with linting and formatting |
| Console | **Python Interactive** window or terminal |
| Plots pane | Notebook output / **Plots** view |
| Git pane | **Source Control** view |
| R Markdown | Quarto extension |
| `here()` project root | Open the project folder as the workspace root |

### Recommended extensions
- **Python** (Microsoft)
- **Jupyter** (Microsoft)
- **Quarto**
- **GitLens** (optional)
- **Ruff** (formatting and linting)
- **Rainbow CSV** (optional, for quick CSV inspection)

### Recommended settings
```json
{
  "python.analysis.typeCheckingMode": "basic",
  "editor.formatOnSave": true,
  "notebook.output.textLineLimit": 30
}
```

### Positron
If you want an IDE built by the same company as RStudio, **Positron** supports both R and Python and is worth trying. It is not required for this tutorial.

---

## 3. Notebook mechanics you need to know

### Markdown
```markdown
# Title
**Bold**, *italic*, `inline code`

- Bullet list
- Another item

| Column A | Column B |
| --- | --- |
| 1 | 2 |

$$E = mc^2$$
```

### Shell and magic commands
Lines beginning with `!` run shell commands. Lines beginning with `%` are IPython "magics."

```ipython
# Shell command
!python --version

# Install a package into the current kernel
%pip install polars

# Show where the kernel is running
%pwd

# List files
%ls

# Time a single statement
%timeit sum(range(1_000_000))

# Time an entire cell
%%time
total = sum(i * i for i in range(1_000_000))

# Open the interactive debugger after an exception
%debug
```

Use `%pip`, not `!pip`, when installing from a notebook. `%pip` installs into the kernel's environment; `!pip` may target a different Python.

### Displaying objects
The last expression in a cell is displayed automatically. Use `display()` when you need to show several objects in one cell.

```python
from IPython.display import display

display({"status": "ok"})
print("This also prints")
```

### Capturing output
```ipython
%%capture captured
print("This is hidden from the cell output")

# captured.stdout contains the text
```

---

## 4. Keyboard shortcuts (the analyst's speedrun)
Notebooks have two modes:

- **Command mode** (blue border): press `Esc`.
- **Edit mode** (green border): press `Enter`.

| Shortcut | Action |
| --- | --- |
| `Shift + Enter` | Run cell, move to next |
| `Ctrl + Enter` | Run cell in place |
| `Alt + Enter` | Run cell, insert below |
| `A` | Insert cell **a**bove |
| `B` | Insert cell **b**elow |
| `D, D` | **D**elete cell |
| `M` | Change to **M**arkdown |
| `Y` | Change to code |
| `Z` | Undo cell operation |
| `Shift + M` | Merge selected cells |
| `Ctrl + /` | Toggle comment |

---

## 5. Notebook hygiene for reproducible analysis
Notebooks are excellent for exploration, but they are poor production artifacts if abused.

1. **Restart and run all** before sharing.
2. **Keep setup at the top:** imports, constants, file paths, random seeds.
3. **Do not rely on execution order.** A cell should not depend on a cell three screens above that you ran yesterday.
4. **Move reusable logic into `.py` modules.** Notebooks should orchestrate, not contain every helper.
5. **Pin versions** in `pyproject.toml` / `requirements.txt`.
6. **Do not commit secrets** or large data files. Use environment variables or a secret store.
7. **Use `pathlib` and project-relative paths** instead of absolute paths such as `/Users/you/...`.
8. **Export important results** (Parquet, CSV, figures) so the analysis is inspectable without rerunning everything.

```python
from pathlib import Path
import random

import numpy as np

PROJECT_ROOT = Path.cwd()          # adjust if the notebook lives in a subfolder
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

print(PROJECT_ROOT)
```

---

## 6. Fabric notebooks: Jupyter with enterprise plumbing
A Fabric notebook looks like a Jupyter notebook, but the execution model is different.

| Feature | Local Jupyter | Fabric notebook |
| --- | --- | --- |
| Compute | Your laptop | Spark pool attached to the workspace |
| Default engine | Local Python | Spark + Python, with `%%sql`, `%%pyspark`, `%%spark`, `%%configure` |
| Lakehouse files | Local paths | `Files/...` relative paths or `abfss://...` OneLake paths |
| Package install | `uv` / `pip` | `%pip install` (session) or a Fabric Environment |
| Secrets | `.env` / OS keychain | `notebookutils.credentials.getSecret(...)` |
| Scheduling | cron / Task Scheduler | Fabric Data Pipelines, notebook schedules |
| Version control | Git | Fabric Git integration (GitHub / Azure DevOps) |

### First cells in a Fabric notebook
```python
# Check the runtime and Spark version
import sys
print(sys.version)

try:
    print(spark.version)
except NameError:
    print("Spark is only available inside a Fabric notebook.")
```

```pyspark
# Cell magic for PySpark
%%pyspark
df = spark.read.format("delta").load("Tables/silver_sales")
df.show(5)
```

```sql
-- Cell magic for SQL
%%sql
SELECT COUNT(*) AS row_count
FROM silver_sales
```

### Packages in Fabric
```ipython
# Current session only; may require a kernel restart
%pip install deltalake
```

For anything scheduled, create a **Fabric Environment**, attach it to the notebook, and pin versions. A notebook cell that installs packages is a development convenience, not a deployment strategy.

### Reading a Lakehouse table
```python
# Inside a Fabric notebook attached to a lakehouse
# Files/ holds raw files; Tables/ holds managed Delta tables.
try:
    raw = spark.read.csv("Files/raw/sales.csv", header=True, inferSchema=True)
    raw.write.format("delta").mode("overwrite").saveAsTable("bronze_sales")

    silver = spark.table("bronze_sales")
    silver.show(5)
except NameError:
    print("Spark is only available inside a Fabric notebook.")
```

The Fabric-specific data workflow is covered in depth in Lesson 24.

---

## 7. Debugging in notebooks
| Problem | What to do |
| --- | --- |
| `NameError` after a restart | You skipped an earlier cell. Run all cells from the top. |
| A result changes between runs | Hidden state or a random process. Restart and seed everything. |
| Package import fails | Check the kernel (`%pip list`), then the environment. |
| Plots do not appear | Use `%matplotlib inline` (usually default) or call `plt.show()`. |
| Kernel dies | Out-of-memory. Reduce data, use chunking/lazy evaluation, or move to Spark. |

Use `%debug` after an exception to inspect the stack, and `%xmode Verbose` for longer tracebacks.

---

## 🏆 Challenge Exercise: My First Notebook
1. Open JupyterLab or create a notebook in VS Code.
2. Create a Markdown cell with a title and a short description of a research question.
3. Create a code cell defining `data = [1, 2, 3, 4, 5]`.
4. In another cell, use `%timeit` to measure `sum(data)`.
5. Add a cell that computes the mean without importing a library, and another that uses `statistics.mean`.
6. **Restart and run all cells.** Confirm that the notebook still works from a clean kernel.
7. **Fabric bonus:** open a Fabric notebook, attach a lakehouse, and list the files in `Files/` using `notebookutils.fs.ls("Files")`.

---

<!-- footer-nav:start -->
[⬅️ Previous: Python language overview](01_introduction.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: pandas fundamentals ➡️](../02_dataframes/00_pandas.md)
<!-- footer-nav:end -->
