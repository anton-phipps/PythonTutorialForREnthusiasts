# Lesson 23: Reproducible Reporting with Quarto

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 8: Sharing and Microsoft Fabric](../README.md#part-8-sharing-and-microsoft-fabric) › **Lesson 23 of 26**

[⬅️ Previous: Advanced Git](../09_version_control/04_advanced_git.md) · [Next: Microsoft Fabric for data engineering ➡️](02_fabric.md)

---
<!-- nav:end -->

## Overview
**Quarto** is the successor to R Markdown: a publishing system for reproducible documents, websites, books, presentations, and dashboards. It is language-agnostic and runs Python, R, Julia, and Observable code in the same document.

For an R user, the good news is that the mental model is unchanged: prose plus executable chunks, rendered to a single output. The syntax has been cleaned up and modernized.

> **Fabric note:** Fabric notebooks are for computation; Quarto is for **publishing** the result. You can render a Quarto report in a Fabric notebook or pipeline and write the HTML/PDF to `Files/` for distribution.

---

## 1. Install
Quarto has two parts:

1. The **Quarto CLI** (the renderer).
2. A Python package (`quarto`) only if you want to use it from Python or CI helpers.

```bash
# macOS
brew install --cask quarto

# Check
quarto --version
```

Also install an execution engine. For Python, Jupyter is enough:

```bash
python -m pip install jupyter
```

---

## 2. Anatomy of a `.qmd` file
A Quarto document has a YAML header, prose, and executable chunks.

````markdown
---
title: "Quarterly Analysis Report"
author: "Research Analyst"
date: "2026-01-15"
format:
  html:
    toc: true
    code-fold: true
    embed-resources: true
execute:
  echo: true
  warning: false
---

## Data summary

We use the built-in `penguins` dataset.

```{python}
import pandas as pd
import seaborn as sns

df = sns.load_dataset("penguins")
df.describe()
```

## Visualization

```{python}
#| label: fig-penguins
#| fig-cap: "Body mass vs. flipper length by species"

import matplotlib.pyplot as plt
import seaborn as sns

sns.scatterplot(
    data=df,
    x="flipper_length_mm",
    y="body_mass_g",
    hue="species",
)
plt.tight_layout()
```
````

Key points:

- The file extension is `.qmd`.
- Chunks are fenced with ` ```{python} ` and closed with ` ``` `.
- Options use the **hashpipe** syntax inside the chunk: `#| echo: false`.
- The YAML `format:` block controls output.

---

## 3. Rendering
```bash
# Render next to the source
quarto render report.qmd

# Choose a format
quarto render report.qmd --to html
quarto render report.qmd --to pdf     # requires a TeX distribution
quarto render report.qmd --to docx

# Live preview with automatic re-render
quarto preview report.qmd
```

Output goes to `report.html`, `report.pdf`, etc., or to a configured `output-dir`.

### Common formats
| Format | YAML | Use |
| --- | --- | --- |
| HTML | `format: html` | Web, email, sharing |
| PDF | `format: pdf` | Papers, print |
| Word | `format: docx` | Track-changes review |
| RevealJS | `format: revealjs` | Slides |
| Typst | `format: typst` | Modern PDF without LaTeX |
| Dashboard | `format: dashboard` | Lightweight interactive layout |
| Website | `project: type: website` | Documentation site |

---

## 4. Chunk options
Options can go in the YAML `execute:` block (document-wide) or per chunk with `#|`.

| Option | Meaning |
| --- | --- |
| `echo` | Show the code |
| `output` | Show the output |
| `eval` | Run the code |
| `warning` / `message` | Show Python warnings/messages |
| `include` | Include the chunk at all |
| `fig-cap` | Figure caption |
| `fig-width`, `fig-height` | Figure size in inches |
| `label` | Cross-reference ID |
| `cache` | Reuse results if inputs did not change |

```python
#| label: tbl-summary
#| tbl-cap: "Summary statistics"
#| echo: false

import pandas as pd

df = pd.DataFrame({"value": [10, 20, 30]})
df.describe()
```

Cross-reference figures and tables with `@fig-penguins` and `@tbl-summary`.

---

## 5. Caching and freezing
Rendering is slow when a notebook trains a model. Quarto has two mechanisms.

### Chunk cache
```yaml
execute:
  cache: true
```
The cache key includes the code and the variables it depends on. Delete `_freeze/` or the cache directory when in doubt.

### Freeze
```yaml
execute:
  freeze: auto
```
`freeze: auto` re-executes only when the source changes; otherwise it reuses stored output. This is how you publish a site without re-running every analysis on every build.

> **Reproducibility note:** caching is convenient, not proof. For a final report, do a clean render from a fresh environment before publishing.

---

## 6. Parameters
Parameterized reports are the Quarto equivalent of an R Markdown parameterized report.

```yaml
---
title: "Regional Report"
params:
  region: "North"
  year: 2025
format: html
---
```

```python
#| echo: false
try:
    region = params["region"]
    year = params["year"]
except NameError:
    # Local fallback; Quarto injects `params` when the document is rendered.
    region, year = "North", 2025

print(f"Region: {region}, Year: {year}")
```

Render with overrides:

```bash
quarto render report.qmd -P region:"South" -P year:2026
```

This is how you produce one report per region from a single source.

---

## 7. Cross-language chunks
A single document can mix engines. A Python chunk can expose a variable to an R chunk through `reticulate`, and vice versa.

````markdown
```{python}
#| label: py-data
import pandas as pd
df = pd.DataFrame({"x": [1, 2, 3], "y": [4, 5, 6]})
```

```{r}
#| label: r-summary
summary(py$df)
```
````

Mixing engines adds setup complexity. Use it when a specific library only exists in one ecosystem; otherwise stay in one language per report.

---

## 8. R Markdown → Quarto map
| Feature | R Markdown | Quarto |
| --- | --- | --- |
| Extension | `.Rmd` | `.qmd` |
| Python chunk | `{python}` via reticulate | `{python}` natively |
| Chunk options | `{python, echo=FALSE}` | `#| echo: false` |
| Render | `rmarkdown::render()` | `quarto render` |
| Output formats | `output: html_document` | `format: html` |
| Websites | `blogdown`/`bookdown` | `project: type: website` |
| Books | `bookdown` | `project: type: book` |
| Slides | `ioslides`/`xaringan` | `format: revealjs` |
| Cross-references | `bookdown` syntax | `@fig-...`, `@tbl-...` |
| Parameters | `params:` | `params:` (same idea) |

---

## 9. Project structure
A report project that stays maintainable:

```text
report/
  _quarto.yml
  index.qmd
  analysis.qmd
  data/
    processed.parquet
  R/
    helpers.R
  python/
    helpers.py
  _freeze/
```

`_quarto.yml`:

```yaml
project:
  type: website
  output-dir: _site

website:
  title: "Research Reports"
  navbar:
    left:
      - href: index.qmd
        text: Home
      - href: analysis.qmd
        text: Analysis

format:
  html:
    theme: cosmo
    toc: true
    code-fold: true
```

Render the whole project with `quarto render`.

---

## 10. Publishing
| Target | How |
| --- | --- |
| GitHub Pages | `quarto publish gh-pages` |
| Netlify | `quarto publish netlify` |
| Posit Connect | `quarto publish connect` |
| Quarto Pub | `quarto publish quarto-pub` |
| Internal server | Render HTML and copy `_site/` |
| Fabric | Render in a notebook, write HTML/PDF to `Files/` |

### Publishing to Fabric `Files/`
```python
from pathlib import Path
import shutil
import subprocess

report_dir = Path.cwd()
report = report_dir / "report.qmd"

if shutil.which("quarto") and report.exists():
    subprocess.run(["quarto", "render", str(report), "--to", "html"], check=True)
else:
    print("Skipping render: quarto CLI or report.qmd is not available locally.")

html = report_dir / "report.html"
# In a Fabric notebook, the Lakehouse is mounted at /lakehouse/default/.
# Locally, write to a project-relative fallback.
lakehouse = Path("/lakehouse/default")
base = lakehouse if lakehouse.exists() else report_dir
target = base / "Files" / "reports" / "report.html"
target.parent.mkdir(parents=True, exist_ok=True)

if html.exists():
    target.write_bytes(html.read_bytes())
    print(target)
else:
    print("No rendered HTML found; nothing copied.")
```

The same idea works in a pipeline: render, then copy the artifact to OneLake.

---

## 11. Reproducibility checklist
- [ ] Pin the Python environment (`requirements.txt`, `uv.lock`, or a Fabric Environment).
- [ ] Record the data snapshot path/hash and the Git commit/tag.
- [ ] Set random seeds in every model.
- [ ] Render once from a clean environment before publishing.
- [ ] Keep chunk outputs out of Git if they are large; render in CI instead.
- [ ] State the reporting time zone and the data refresh date.
- [ ] Archive the rendered artifact with the code tag it came from.

---

## 🏆 Challenge Exercise: The Reproducible Report
1. Install the Quarto CLI and verify `quarto --version`.
2. Create `analysis.qmd` with a title, author, date, and table of contents.
3. Add a Python chunk that loads a local CSV or Parquet file and prints a summary.
4. Add a figure with `#| label: fig-...` and `#| fig-cap: ...`.
5. Hide the code for one chunk but keep its output.
6. Add a `params:` block for `region` and `year`, and print them in the report.
7. Render to HTML and open the result.
8. **Bonus:** convert the document into a two-page website with `_quarto.yml`.
9. **Fabric bonus:** render in a notebook and copy the HTML to `Files/reports/`.

---

<!-- footer-nav:start -->
[⬅️ Previous: Advanced Git](../09_version_control/04_advanced_git.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Microsoft Fabric for data engineering ➡️](02_fabric.md)
<!-- footer-nav:end -->
