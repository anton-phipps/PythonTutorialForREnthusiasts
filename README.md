# Python for Tidy R Users

A research analyst's guide to moving from R and the Tidyverse to Python — with **pandas**, **Polars**, **PyArrow**, and **Microsoft Fabric** treated as first-class tools.

The tutorial assumes you are fluent in R, `dplyr`, `ggplot2`, and RStudio. It does not assume prior Python experience. Each lesson explains the concept, shows the Python syntax, and maps it back to the R habit it replaces.

> **Main navigation:** [Start here](#start-here) · [Learning paths](#learning-paths) · [Lesson index](tutorials/README.md) · [Setup](#setup) · [Fabric notes](#microsoft-fabric-notes) · [Contributing](#contributing)

---

## Start here

| If you want to… | Begin with |
| --- | --- |
| Install Python and set up a reproducible environment | [Lesson 00 — Environment & package management](tutorials/01_foundations/00_environment.md) |
| Replace `dplyr` and `tidyr` this week | [Lesson 03 — pandas](tutorials/02_dataframes/00_pandas.md), then [Lesson 06 — Rosetta Stone](tutorials/02_dataframes/03_rosetta_stone.md) |
| Make publication-quality plots | [Lesson 08 — Static plots](tutorials/03_visualization/01_static_plots.md) |
| Do statistics or machine learning | [Lesson 10 — Statistical modeling](tutorials/04_statistics/01_regression_models.md) |
| Work in Microsoft Fabric | [Lesson 24 — Fabric data engineering](tutorials/10_sharing/02_fabric.md) and [Lesson 25 — Power BI](tutorials/10_sharing/03_powerbi.md) |
| Browse every lesson with descriptions | [Lesson index](tutorials/README.md) |

---

## What makes this guide different

- **Three DataFrame libraries, not one.** pandas for ecosystem compatibility, Polars for speed and lazy pipelines, PyArrow for Parquet/Delta and zero-copy interchange.
- **Correct modern APIs.** pandas copy-on-write and nullable dtypes, Polars expressions and lazy frames, PyArrow datasets and compute, `git switch`/`restore`, `notebookutils` instead of `mssparkutils`.
- **Fabric-aware from the start.** Every relevant lesson explains where the work belongs: local notebook, Fabric Spark, OneLake, Delta, or Power BI.
- **Runnable lessons.** Code blocks are extracted into tests, so the examples stay executable as libraries change.
- **Optional dependencies are guarded.** Plotnine, XGBoost, `deltalake`, Streamlit, Shiny, and Quarto are used when installed and skipped gracefully otherwise.

---

## Learning paths

### Path A — "I need to replace dplyr and ggplot2 this week"
1. [00 Environment](tutorials/01_foundations/00_environment.md)
2. [03 pandas](tutorials/02_dataframes/00_pandas.md)
3. [06 Rosetta Stone](tutorials/02_dataframes/03_rosetta_stone.md)
4. [07 Date & time](tutorials/02_dataframes/04_datetime.md)
5. [08 Static plots](tutorials/03_visualization/01_static_plots.md)

### Path B — "I want the full analyst stack"
Lessons 00–18 in order, then 23 for reporting.

### Path C — "I work in Microsoft Fabric"
1. [00 Environment](tutorials/01_foundations/00_environment.md)
2. [02 Jupyter & Fabric notebooks](tutorials/01_foundations/02_jupyter.md)
3. [03 pandas](tutorials/02_dataframes/00_pandas.md) and [05 PyArrow](tutorials/02_dataframes/02_pyarrow.md)
4. [16 Databases](tutorials/08_advanced_topics/02_databases.md)
5. [24 Fabric data engineering](tutorials/10_sharing/02_fabric.md)
6. [25 Power BI](tutorials/10_sharing/03_powerbi.md)

### Path D — "I need statistics and machine learning"
1. [10 Statistical modeling](tutorials/04_statistics/01_regression_models.md)
2. [11 Bayesian inference](tutorials/06_bayesian/01_pymc_intro.md)
3. [12 Supervised learning](tutorials/07_ml_deep_learning/01_supervised_learning.md)
4. [13 Unsupervised learning](tutorials/07_ml_deep_learning/02_unsupervised_learning.md)
5. [14 PyTorch](tutorials/07_ml_deep_learning/03_pytorch_neural_networks.md)

---

## Table of contents

Prefer a single page with descriptions and learning paths? Use the [Lesson index](tutorials/README.md).

### 1. Foundations
| # | Lesson | R analogue |
| --- | --- | --- |
| 00 | [Environment & package management](tutorials/01_foundations/00_environment.md) | `renv`, `install.packages()` |
| 01 | [Python language overview](tutorials/01_foundations/01_introduction.md) | R vectors, lists, functions |
| 02 | [Jupyter, VS Code & Fabric notebooks](tutorials/01_foundations/02_jupyter.md) | RStudio / R Markdown |

### 2. DataFrames
| # | Lesson | R analogue |
| --- | --- | --- |
| 03 | [pandas fundamentals](tutorials/02_dataframes/00_pandas.md) | `data.frame`, base R |
| 04 | [Polars fundamentals](tutorials/02_dataframes/01_polars.md) | `data.table` / fast `dplyr` |
| 05 | [PyArrow, Parquet & columnar data](tutorials/02_dataframes/02_pyarrow.md) | `arrow`, `feather` |
| 06 | [The Data Wrangling Rosetta Stone](tutorials/02_dataframes/03_rosetta_stone.md) | `dplyr`, `tidyr` |
| 07 | [Date & time manipulation](tutorials/02_dataframes/04_datetime.md) | `lubridate` |

### 3. Visualization
| # | Lesson | R analogue |
| --- | --- | --- |
| 08 | [Static plots: Matplotlib, Seaborn, Plotnine](tutorials/03_visualization/01_static_plots.md) | `ggplot2`, base graphics |
| 09 | [Interactive plots with Plotly](tutorials/03_visualization/02_interactive_plotly.md) | `plotly` for R |

### 4. Statistics & Bayesian modeling
| # | Lesson | R analogue |
| --- | --- | --- |
| 10 | [Statistical modeling: statsmodels & scikit-learn](tutorials/04_statistics/01_regression_models.md) | `lm`, `glm`, `tidymodels` |
| 11 | [Bayesian inference with PyMC](tutorials/06_bayesian/01_pymc_intro.md) | `brms`, `rstan` |

### 5. Machine learning & deep learning
| # | Lesson | R analogue |
| --- | --- | --- |
| 12 | [Supervised learning & pipelines](tutorials/07_ml_deep_learning/01_supervised_learning.md) | `tidymodels`, `caret` |
| 13 | [Unsupervised learning: clustering & PCA](tutorials/07_ml_deep_learning/02_unsupervised_learning.md) | `kmeans`, `prcomp` |
| 14 | [Deep learning with PyTorch](tutorials/07_ml_deep_learning/03_pytorch_neural_networks.md) | `torch` for R |

### 6. Advanced Python
| # | Lesson | R analogue |
| --- | --- | --- |
| 15 | [Advanced Python for analysts](tutorials/08_advanced_topics/01_advanced_features.md) | functions, `purrr`, project structure |
| 16 | [Databases: SQL Server, Fabric SQL](tutorials/08_advanced_topics/02_databases.md) | `DBI`, `odbc` |
| 17 | [Interacting with APIs](tutorials/08_advanced_topics/03_apis.md) | `httr2` |
| 18 | [Local user interfaces](tutorials/08_advanced_topics/04_local_ui.md) | Shiny |

### 7. Version control
| # | Lesson | R analogue |
| --- | --- | --- |
| 19 | [Git fundamentals](tutorials/09_version_control/01_git_basics.md) | RStudio Git pane, `usethis` |
| 20 | [Branching & merging](tutorials/09_version_control/02_branching_merging.md) | branches in RStudio |
| 21 | [Collaboration & code review](tutorials/09_version_control/03_collaboration.md) | PRs, Connect |
| 22 | [Advanced Git](tutorials/09_version_control/04_advanced_git.md) | — |

### 8. Sharing & Microsoft Fabric
| # | Lesson | R analogue |
| --- | --- | --- |
| 23 | [Reproducible reporting with Quarto](tutorials/10_sharing/01_quarto.md) | R Markdown |
| 24 | [Microsoft Fabric for data engineering](tutorials/10_sharing/02_fabric.md) | `sparklyr`, data lake workflows |
| 25 | [Power BI for Python analysts](tutorials/10_sharing/03_powerbi.md) | Shiny / Posit Connect |

[Open the full lesson index with descriptions →](tutorials/README.md)

---

## The stack at a glance

| Task | Recommended default | Also know |
| --- | --- | --- |
| Tabular data (small/medium) | pandas | Polars |
| Fast single-node transforms | Polars | pandas |
| Parquet / Arrow interchange | PyArrow | Polars |
| Large distributed transforms | Spark (Fabric) | Polars on an extract |
| Static plots | Matplotlib + Seaborn | Plotnine (ggplot2 syntax) |
| Interactive plots | Plotly | Power BI native visuals |
| Inference / coefficients | statsmodels | scikit-learn |
| Prediction / pipelines | scikit-learn | XGBoost, PyTorch |
| Bayesian modeling | PyMC + ArviZ | — |
| Deep learning | PyTorch | — |
| SQL databases | SQLAlchemy + pyodbc | ADBC |
| HTTP APIs | Requests | httpx |
| Local apps | Streamlit | Shiny for Python, Dash |
| Reporting | Quarto | Power BI |
| Storage in Fabric | Delta tables in OneLake | Parquet in `Files/` |

### pandas, Polars, and PyArrow: when to use which
- **pandas** — widest library support (statsmodels, scikit-learn, plotting). Use it by default for analysis and modeling glue.
- **Polars** — expression-based, multithreaded, lazy. Use it for larger-than-memory-ish single-node work and fast ETL.
- **PyArrow** — the columnar memory format and file I/O layer. Use it for Parquet, datasets, and moving data between systems without pandas overhead.

They interoperate: `pl.from_pandas`, `df.to_pandas()`, `pa.Table.from_pandas`, `table.to_pandas()`. Convert at boundaries and keep the conversion visible.

---

## Setup

### Option 1: `uv` (recommended)
```bash
git clone <your-fork-url>
cd PythonTutorialForREnthusiasts

uv venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
uv pip install -r requirements-optional.txt   # optional extras
```

### Option 2: `venv` + `pip`
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Option 3: conda
```bash
conda create -n py-tidy python=3.12
conda activate py-tidy
pip install -r requirements.txt
```

### Verify
```bash
python -c "import pandas, polars, pyarrow, numpy; print(pandas.__version__, polars.__version__, pyarrow.__version__)"
```

### Optional tools
| Tool | Why | Install |
| --- | --- | --- |
| `plotnine` | ggplot2-style plots | `uv pip install plotnine` |
| `xgboost` | Strong tabular baseline | `uv pip install xgboost` |
| `deltalake` | Delta Lake without Spark | `uv pip install deltalake` |
| `duckdb` | In-process SQL | `uv pip install duckdb` |
| `streamlit` | Local apps | `uv pip install streamlit` |
| `shiny` | Shiny for Python | `uv pip install shiny` |
| Quarto CLI | Reporting | `brew install --cask quarto` |
| ODBC Driver 18 | SQL Server | Microsoft installer |

Lessons guard optional imports, so missing packages produce a message rather than a crash.

---

## Running the examples and tests

Each lesson is Markdown with fenced Python blocks. The test suite is generated from those blocks so the documentation cannot silently drift.

```bash
# Regenerate tests from the tutorials
python scripts/extract_tests.py

# Run everything
python scripts/run_tests.py

# Or run pytest directly
pytest -q
```

### What the extractor does
- Finds every ` ```python ` block in `tutorials/**/*.md`.
- Skips blocks tagged with `no-test` or containing shell-only content.
- Writes one test file per lesson under `test/`.
- Preserves block order and records each block's source line in a `# Block at source line N` marker.

### What is skipped
Blocks that require a live service (Fabric, SQL Server, GitHub API) are written defensively with `try/except` or skipped by marker. Optional libraries are imported inside `try/except ImportError`.

> The tests are a **smoke test**, not a proof of statistical correctness. They check that the documented code runs on a clean environment.

---

## Microsoft Fabric notes

Fabric is not "just hosted Jupyter." The key facts:

| Topic | What to remember |
| --- | --- |
| Storage | `Files/` = arbitrary files; `Tables/` = managed Delta |
| Delta | `pd.read_parquet` does **not** read Delta; use Spark, `deltalake`, or Polars `read_delta` |
| Utilities | `notebookutils`, not `mssparkutils` |
| Compute | Spark for scale; pandas/Polars on driver-side extracts |
| Power BI | Direct Lake reads Delta in OneLake; avoid importing a second copy |
| Secrets | Key Vault + `notebookutils.credentials.getSecret` |
| Git | Workspace Git integration syncs item definitions, not data |
| Reporting | Gold Delta tables → semantic model → report |

Recommended Fabric workflow:
```text
Files/raw  ->  bronze Delta  ->  silver Delta  ->  gold Delta  ->  semantic model
 (ingest)       (typed)          (clean)          (aggregate)       (Power BI)
```

---

## Repository layout

```text
PythonTutorialForREnthusiasts/
  README.md
  requirements.txt
  requirements-optional.txt
  tutorials/
    README.md          # Lesson index and navigation hub
    01_foundations/
    02_dataframes/
    03_visualization/
    04_statistics/
    06_bayesian/
    07_ml_deep_learning/
    08_advanced_topics/
    09_version_control/
    10_sharing/
  scripts/
    extract_tests.py
    run_tests.py
  test/
```

---

## Conventions used in this guide

- **R first, then Python.** Tables show the R function you know next to the Python equivalent.
- **Explicit formats.** Dates use `format=`, SQL uses bound parameters, APIs use timeouts.
- **UTC for storage, local time for display.**
- **Convert at boundaries.** Keep Polars/PyArrow until the plotting or modeling library requires pandas/NumPy.
- **Guard optional and remote code.** Examples should run offline and without a Fabric workspace.
- **Small, reproducible examples.** Synthetic data is preferred over network downloads.

---

## Contributing

1. Create a branch: `git switch -c docs/your-change`.
2. Edit the lesson and run `python scripts/extract_tests.py`.
3. Run `python scripts/run_tests.py`.
4. Open a pull request with a short description of what changed and why.

If you add or reorder a lesson, update the table of contents, `tutorials/README.md`, the lesson title number, and the Previous/Next links in the neighbouring lessons. Each lesson also has a matching `<!-- nav:start -->` block at the top and a `<!-- footer-nav:start -->` block at the bottom.

---

## License

See the repository for license information.
