# Lesson 08: Static Visualization — Matplotlib, Seaborn & Plotnine

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 3: Visualization](../README.md#part-3-visualization) › **Lesson 08 of 26**

[⬅️ Previous: Date & time manipulation](../02_dataframes/04_datetime.md) · [Next: Interactive Plotly ➡️](02_interactive_plotly.md)

---
<!-- nav:end -->

## Overview
R users usually arrive with **ggplot2** as their mental model. Python has three main static-plotting layers:

| Layer | R analogue | Strength | Weakness |
| --- | --- | --- | --- |
| **Matplotlib** | base R graphics | Total control, publication output | Verbose; you manage layout manually |
| **Seaborn** | `ggplot2` + statistical helpers | Beautiful defaults, statistical plots | Less flexible than raw Matplotlib |
| **Plotnine** | `ggplot2` (literal port) | Same grammar and syntax as ggplot2 | Smaller ecosystem; pandas-only |

For interactive charts, see Lesson 09 (Plotly).

> **Fabric/Power BI note:** static images are the safest way to bring Python visuals into Power BI. Interactive Plotly charts generally do not preserve interactivity inside a Power BI Python visual.

---

## 1. Setup
```python
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

tmp = Path(tempfile.mkdtemp())

cars = pd.DataFrame({
    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],
    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],
    "hp": [110, 95, 245, 62, 180, 205, 60, 130],
    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],
    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, 19.0],
    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],
})

cars.head()
```

### Headless environments
Notebooks and servers often have no display. Set the backend **before** importing `pyplot`:

```python
import matplotlib
matplotlib.use("Agg")   # no GUI; saves files instead of opening windows
import matplotlib.pyplot as plt
```

---

## 2. Matplotlib: the foundation
Matplotlib has two APIs:

- **pyplot** (`plt.plot(...)`) — convenient, stateful, fine for quick work.
- **object-oriented** (`fig, ax = plt.subplots()`) — explicit and preferred for anything reusable.

### Basic line and scatter
```python
fig, ax = plt.subplots(figsize=(7, 4))

ax.plot(cars["hp"], cars["mpg"], marker="o", linestyle="--", color="steelblue", label="Cars")
ax.set_title("Horsepower vs. Fuel Economy")
ax.set_xlabel("Horsepower")
ax.set_ylabel("Miles per gallon")
ax.legend()
ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig(tmp / "matplotlib_line.png", dpi=150, bbox_inches="tight")
plt.close(fig)

print("saved", tmp / "matplotlib_line.png")
```

### Histogram and boxplot
```python
fig, axes = plt.subplots(1, 2, figsize=(10, 4))

axes[0].hist(cars["hp"], bins=6, color="slateblue", edgecolor="white")
axes[0].set_title("Distribution of horsepower")
axes[0].set_xlabel("hp")

axes[1].boxplot(cars["mpg"], vert=True)
axes[1].set_title("Fuel economy")
axes[1].set_ylabel("mpg")

fig.tight_layout()
fig.savefig(tmp / "matplotlib_distributions.png", dpi=150, bbox_inches="tight")
plt.close(fig)
```

### Color by group
```python
fig, ax = plt.subplots(figsize=(7, 4))

for origin, group in cars.groupby("origin"):
    ax.scatter(group["hp"], group["mpg"], label=origin, s=60, alpha=0.8)

ax.set_xlabel("Horsepower")
ax.set_ylabel("Miles per gallon")
ax.set_title("Fuel economy by origin")
ax.legend(title="Origin")
fig.tight_layout()
fig.savefig(tmp / "matplotlib_groups.png", dpi=150, bbox_inches="tight")
plt.close(fig)
```

### Matplotlib in one sentence
You draw **artists** (lines, points, patches) onto **axes**, which live in a **figure**. Almost every customization follows from that model.

---

## 3. Seaborn: statistical plots with sane defaults
Seaborn works best with **long-form** DataFrames (one row per observation). It is built on Matplotlib, so you can mix the two.

```python
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")

fig, ax = plt.subplots(figsize=(7, 4))
sns.scatterplot(
    data=cars,
    x="hp",
    y="mpg",
    hue="origin",
    size="wt",
    sizes=(40, 160),
    alpha=0.85,
    ax=ax,
)
ax.set_title("Horsepower vs. fuel economy")
fig.tight_layout()
fig.savefig(tmp / "seaborn_scatter.png", dpi=150, bbox_inches="tight")
plt.close(fig)
```

### Distribution and relationship plots
```python
# Histogram with a kernel density estimate
fig, ax = plt.subplots(figsize=(7, 4))
sns.histplot(data=cars, x="hp", hue="origin", kde=True, ax=ax)
ax.set_title("Horsepower distribution by origin")
fig.tight_layout()
fig.savefig(tmp / "seaborn_hist.png", dpi=150, bbox_inches="tight")
plt.close(fig)
```

### Figure-level functions
Some Seaborn functions create their own figure (`relplot`, `displot`, `catplot`, `lmplot`). They return a `FacetGrid`/`JointGrid` with a `.savefig()` method.

```python
g = sns.relplot(
    data=cars,
    x="hp",
    y="mpg",
    hue="cyl",
    col="origin",
    kind="scatter",
    height=3,
    aspect=1.1,
)
g.set_axis_labels("Horsepower", "Miles per gallon")
g.savefig(tmp / "seaborn_facets.png", dpi=150, bbox_inches="tight")
plt.close("all")
```

### Regression plots
```python
fig, ax = plt.subplots(figsize=(7, 4))
sns.regplot(data=cars, x="hp", y="mpg", ci=95, scatter_kws={"s": 50}, ax=ax)
ax.set_title("Linear fit with confidence interval")
fig.tight_layout()
fig.savefig(tmp / "seaborn_regplot.png", dpi=150, bbox_inches="tight")
plt.close(fig)
```

**Tip:** `sns.set_theme(style=..., palette=..., context=...)` controls the look globally. Use a context manager (`with sns.axes_style("white"):`) when you need a one-off style.

---

## 4. Plotnine: ggplot2 in Python
Plotnine is a near-literal port of ggplot2. If you know `ggplot2`, you already know 80% of it.

```python
try:
    from plotnine import (
        ggplot, aes, geom_point, geom_smooth, facet_wrap,
        theme_minimal, labs, scale_color_brewer,
    )

    HAS_PLOTNINE = True
    print("plotnine is available")
except ImportError:
    HAS_PLOTNINE = False
    print("plotnine is optional; install it with 'uv add plotnine'.")
```

### The grammar
```python
if HAS_PLOTNINE:
    plot = (
        ggplot(cars, aes(x="hp", y="mpg", color="origin"))
        + geom_point(size=3, alpha=0.8)
        + geom_smooth(method="lm", se=False)
        + facet_wrap("~origin")
        + scale_color_brewer(type="qual", palette="Set2")
        + theme_minimal()
        + labs(
            title="Horsepower vs. fuel economy",
            x="Horsepower",
            y="Miles per gallon",
            color="Origin",
        )
    )
    print(plot)
```

### Saving
```python
if HAS_PLOTNINE:
    plot.save(tmp / "plotnine_scatter.png", dpi=150, verbose=False)
    print("saved", tmp / "plotnine_scatter.png")
```

### ggplot2 → plotnine map
| ggplot2 | plotnine |
| --- | --- |
| `ggplot(df, aes(...))` | `ggplot(df, aes(...))` |
| `geom_point()` | `geom_point()` |
| `geom_smooth(method = "lm")` | `geom_smooth(method="lm")` |
| `facet_wrap(~ cyl)` | `facet_wrap("~cyl")` |
| `theme_minimal()` | `theme_minimal()` |
| `labs(title = ...)` | `labs(title=...)` |
| `scale_color_brewer()` | `scale_color_brewer()` |
| `coord_flip()` | `coord_flip()` |
| `ggsave()` | `plot.save()` |

### Plotnine gotchas
- It expects **pandas** DataFrames; convert Polars/Arrow first.
- The plot is an object; wrap multi-line expressions in parentheses.
- `geom_smooth(method="lm")` requires `statsmodels`.
- The ecosystem is smaller than ggplot2's extension ecosystem. For specialized geoms, check `plotnine` and `mizani` first.

---

## 5. Plotting Polars and PyArrow data
Matplotlib ultimately wants arrays. Seaborn and Plotnine want pandas. Convert deliberately and keep the conversion at the plotting boundary.

```python
import polars as pl
import pyarrow as pa

cars_pl = pl.from_pandas(cars)
cars_arrow = pa.Table.from_pandas(cars, preserve_index=False)

# Matplotlib accepts NumPy arrays or sequences
fig, ax = plt.subplots(figsize=(6, 4))
ax.scatter(cars_pl["hp"].to_numpy(), cars_pl["mpg"].to_numpy(), color="darkorange")
ax.set_title("Matplotlib from Polars")
fig.tight_layout()
fig.savefig(tmp / "matplotlib_from_polars.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# Seaborn/Plotnine: convert at the boundary
cars_from_polars = cars_pl.to_pandas()
cars_from_arrow = cars_arrow.to_pandas()

fig, ax = plt.subplots(figsize=(6, 4))
sns.scatterplot(data=cars_from_arrow, x="hp", y="mpg", hue="origin", ax=ax)
ax.set_title("Seaborn from PyArrow")
fig.tight_layout()
fig.savefig(tmp / "seaborn_from_arrow.png", dpi=150, bbox_inches="tight")
plt.close(fig)
```

**Performance note:** converting a huge table to pandas just to make a plot is wasteful. Aggregate/filter first (in Polars/PyArrow/Spark), then convert the small result.

---

## 6. Publication-quality output
### Resolution and size
```python
fig, ax = plt.subplots(figsize=(8, 5))   # inches
ax.plot([1, 2, 3], [2, 4, 3])
ax.set_title("Export example")

# Raster: web and reports
fig.savefig(tmp / "plot_150.png", dpi=150, bbox_inches="tight", facecolor="white")

# Vector: papers and slides (no resolution loss)
fig.savefig(tmp / "plot_vector.pdf", bbox_inches="tight", facecolor="white")
fig.savefig(tmp / "plot_vector.svg", bbox_inches="tight", facecolor="white")
plt.close(fig)
```

### Fonts
| Context | Recommended size |
| --- | --- |
| Slide deck | 16–20 pt |
| Report body | 10–12 pt |
| Journal figure | 8–10 pt |
| Dashboard | 12–14 pt |

```python
plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})
```

### Accessibility
- Do not rely on red/green alone; combine color with shape or labels.
- Use colorblind-safe palettes (`"colorblind"` in Seaborn, `scale_color_brewer(palette="Dark2")` in Plotnine).
- Keep gridlines subtle.
- Label axes with units.
- Put the takeaway in the title, not just the variable names.

---

## 7. Which library should I use?
| Need | Use |
| --- | --- |
| A quick exploratory plot | Seaborn |
| A highly customized figure | Matplotlib |
| A ggplot2-style grammar | Plotnine |
| An interactive chart | Plotly (Lesson 09) |
| A Power BI Python visual | Matplotlib/Seaborn → static image |
| A dashboard | Power BI native visuals or Streamlit (Lesson 18) |

You will often combine them: use Plotnine for the grammar, Matplotlib for fine-tuning the rendered figure, or Seaborn for a fast statistical view and Matplotlib for annotations.

---

## 8. Static plots in Microsoft Fabric and Power BI
| Task | Recommendation |
| --- | --- |
| Python visual in Power BI | Return a Matplotlib/Seaborn figure; keep it small and deterministic |
| Notebook exploration | Use `matplotlib.use("Agg")` and save to `Files/` |
| Scheduled report image | Write PNG/SVG to OneLake `Files/`, then display in Power BI/SharePoint |
| Interactive Plotly | Embed in HTML for the web; do not expect interactivity in a Power BI Python visual |
| Large data | Aggregate in Spark/Polars first, then plot the summary |

```python
# Save a figure for downstream use in Fabric
output = tmp / "fabric_ready_plot.png"
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(cars["model"], cars["hp"], color="steelblue")
ax.set_ylabel("Horsepower")
ax.set_title("Horsepower by model")
fig.tight_layout()
fig.savefig(output, dpi=200, bbox_inches="tight")
plt.close(fig)
print(output)
```

---

## 🏆 Challenge Exercise: The Multi-Plot Comparison
Using the `cars` data:
1. Create a **Matplotlib** figure with two subplots: a histogram of `hp` and a boxplot of `mpg`.
2. Create a **Seaborn** scatter plot of `hp` vs. `mpg`, colored by `origin` and sized by `wt`.
3. Create a **Plotnine** plot of `hp` vs. `mpg`, faceted by `origin`, with a linear smooth.
4. Save all three as PNG files at 150 DPI.
5. **Bonus:** Recreate the Seaborn plot from a Polars DataFrame and a PyArrow table. Which conversion was cheapest?
6. **Discussion:** Which library would you choose for a Power BI Python visual, and why?

---

<!-- footer-nav:start -->
[⬅️ Previous: Date & time manipulation](../02_dataframes/04_datetime.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Interactive Plotly ➡️](02_interactive_plotly.md)
<!-- footer-nav:end -->
