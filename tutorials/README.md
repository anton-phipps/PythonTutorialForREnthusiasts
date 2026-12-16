# Lesson Index

This is the main navigation hub for **Python for Tidy R Users**. Lessons are numbered and designed to be read in order, but every lesson also has **Previous** and **Next** links at the top and bottom so you can move around freely.

[🏠 Main README](../README.md) · [🚀 Start with Lesson 00](01_foundations/00_environment.md) · [🧭 Learning paths](../README.md#learning-paths)

---

## Start here

| If you want to… | Begin with |
| --- | --- |
| Install Python and set up a reproducible environment | [Lesson 00 — Environment & package management](01_foundations/00_environment.md) |
| Learn Python syntax from an R starting point | [Lesson 01 — Python language overview](01_foundations/01_introduction.md) |
| Use notebooks in VS Code or Fabric | [Lesson 02 — Jupyter, VS Code & Fabric notebooks](01_foundations/02_jupyter.md) |
| Replace `dplyr` and `tidyr` this week | [Lesson 03 — pandas](02_dataframes/00_pandas.md), then [Lesson 06 — Rosetta Stone](02_dataframes/03_rosetta_stone.md) |
| Work with Parquet, Arrow, or Delta | [Lesson 05 — PyArrow & Parquet](02_dataframes/02_pyarrow.md) |
| Make publication-quality plots | [Lesson 08 — Static plots](03_visualization/01_static_plots.md) |
| Do statistics or machine learning | [Lesson 10 — Statistical modeling](04_statistics/01_regression_models.md) |
| Work in Microsoft Fabric | [Lesson 24 — Fabric data engineering](10_sharing/02_fabric.md), then [Lesson 25 — Power BI](10_sharing/03_powerbi.md) |

---

## Part 1: Foundations

| # | Lesson | What it covers | R analogue |
| --- | --- | --- | --- |
| 00 | [Environment & package management](01_foundations/00_environment.md) | `uv`, virtual environments, reproducible installs, Fabric Environments | `renv`, `install.packages()` |
| 01 | [Python language overview](01_foundations/01_introduction.md) | Syntax, types, control flow, functions, imports, comprehensions | R vectors, lists, functions |
| 02 | [Jupyter, VS Code & Fabric notebooks](01_foundations/02_jupyter.md) | Kernels, cells, magics, notebook workflow, Fabric notebooks | RStudio, R Markdown |

## Part 2: DataFrames

| # | Lesson | What it covers | R analogue |
| --- | --- | --- | --- |
| 03 | [pandas fundamentals](02_dataframes/00_pandas.md) | DataFrame/Series, indexing, method chaining, nullable and Arrow dtypes, copy-on-write | `data.frame`, base R |
| 04 | [Polars fundamentals](02_dataframes/01_polars.md) | Expressions, lazy frames, `group_by`, joins, Delta I/O | `data.table`, fast `dplyr` |
| 05 | [PyArrow, Parquet & columnar data](02_dataframes/02_pyarrow.md) | `pa.Table`, schemas, Parquet, datasets, IPC/Feather | `arrow`, `feather` |
| 06 | [The Data Wrangling Rosetta Stone](02_dataframes/03_rosetta_stone.md) | Side-by-side `dplyr`/`tidyr` → pandas, Polars, and PyArrow | `dplyr`, `tidyr` |
| 07 | [Date & time manipulation](02_dataframes/04_datetime.md) | Parsing, time zones, durations, flooring, formatting | `lubridate` |

## Part 3: Visualization

| # | Lesson | What it covers | R analogue |
| --- | --- | --- | --- |
| 08 | [Static plots: Matplotlib, Seaborn, Plotnine](03_visualization/01_static_plots.md) | Figures, axes, facets, themes, colour scales, saving | `ggplot2`, base graphics |
| 09 | [Interactive plots with Plotly](03_visualization/02_interactive_plotly.md) | Plotly Express, graph objects, hover, facets, HTML export | `plotly` for R |

## Part 4: Statistics and Bayesian Modeling

| # | Lesson | What it covers | R analogue |
| --- | --- | --- | --- |
| 10 | [Statistical modeling: statsmodels & scikit-learn](04_statistics/01_regression_models.md) | Formulas, OLS/logit, robust SEs, diagnostics, scikit-learn estimators | `lm`, `glm`, `tidymodels` |
| 11 | [Bayesian inference with PyMC](06_bayesian/01_pymc_intro.md) | Priors, MCMC, posterior checks, LOO comparison, hierarchical models | `brms`, `rstan` |

## Part 5: Machine Learning and Deep Learning

| # | Lesson | What it covers | R analogue |
| --- | --- | --- | --- |
| 12 | [Supervised learning & pipelines](07_ml_deep_learning/01_supervised_learning.md) | Train/test splits, preprocessing, pipelines, cross-validation, metrics, XGBoost | `tidymodels`, `caret` |
| 13 | [Unsupervised learning: clustering & PCA](07_ml_deep_learning/02_unsupervised_learning.md) | Scaling, k-means, hierarchical clustering, PCA, UMAP | `kmeans`, `prcomp` |
| 14 | [Deep learning with PyTorch](07_ml_deep_learning/03_pytorch_neural_networks.md) | Tensors, autograd, `nn.Module`, training loops, GPU/CPU portability | `torch` for R |

## Part 6: Advanced Python

| # | Lesson | What it covers | R analogue |
| --- | --- | --- | --- |
| 15 | [Advanced Python for analysts](08_advanced_topics/01_advanced_features.md) | Typing, dataclasses, decorators, generators, logging, packaging, `pytest` | Functions, `purrr`, project structure |
| 16 | [Databases & SQL endpoints](08_advanced_topics/02_databases.md) | SQLAlchemy, pyodbc, ADBC, parameterized queries, Fabric SQL | `DBI`, `odbc` |
| 17 | [Interacting with APIs](08_advanced_topics/03_apis.md) | Requests, authentication, pagination, retries, rate limits, Fabric API | `httr2` |
| 18 | [Local user interfaces](08_advanced_topics/04_local_ui.md) | Streamlit, Shiny for Python, Gradio, state, caching, layout | Shiny |

## Part 7: Version Control

| # | Lesson | What it covers | R analogue |
| --- | --- | --- | --- |
| 19 | [Git fundamentals](09_version_control/01_git_basics.md) | Repositories, staging, commits, diffs, `.gitignore`, undoing changes | RStudio Git pane, `usethis` |
| 20 | [Branching & merging](09_version_control/02_branching_merging.md) | Branches, merges, conflicts, rebase versus merge | Branches in RStudio |
| 21 | [Collaboration & code review](09_version_control/03_collaboration.md) | Remotes, pull requests, reviews, issues, commit conventions | PRs, Posit Connect |
| 22 | [Advanced Git](09_version_control/04_advanced_git.md) | Reflog, cherry-pick, bisect, worktrees, tags, hooks | — |

## Part 8: Sharing and Microsoft Fabric

| # | Lesson | What it covers | R analogue |
| --- | --- | --- | --- |
| 23 | [Reproducible reporting with Quarto](10_sharing/01_quarto.md) | `.qmd`, parameters, caching, cross-references, publishing | R Markdown |
| 24 | [Microsoft Fabric for data engineering](10_sharing/02_fabric.md) | Lakehouse, OneLake, Delta, `notebookutils`, medallion layers, pipelines | `sparklyr`, data lake workflows |
| 25 | [Power BI for Python analysts](10_sharing/03_powerbi.md) | Direct Lake, semantic models, Python visuals, `sempy`, deployment | Shiny / Posit Connect |

---

## Learning paths

The main README has four curated routes:

- [Path A — replace `dplyr` and `ggplot2` this week](../README.md#path-a--i-need-to-replace-dplyr-and-ggplot2-this-week)
- [Path B — the full analyst stack](../README.md#path-b--i-want-the-full-analyst-stack)
- [Path C — Microsoft Fabric](../README.md#path-c--i-work-in-microsoft-fabric)
- [Path D — statistics and machine learning](../README.md#path-d--i-need-statistics-and-machine-learning)

---

## Navigation conventions

- **Home** goes to the repository README.
- **Lesson index** returns to this page.
- The **part** link in each lesson breadcrumb jumps to the matching section above.
- **Previous** and **Next** follow the numbered lesson order, not the learning paths.
- The same controls appear at the bottom of every lesson, so you never have to scroll back up.

---

[🏠 Back to the main README](../README.md) · [🚀 Start with Lesson 00](01_foundations/00_environment.md)
