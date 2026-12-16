# Lesson 09: Interactive Visualization with Plotly

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 3: Visualization](../README.md#part-3-visualization) › **Lesson 09 of 26**

[⬅️ Previous: Static plots](01_static_plots.md) · [Next: Statistical modeling ➡️](../04_statistics/01_regression_models.md)

---
<!-- nav:end -->

## Overview
**Plotly** is the standard for interactive charts in both R and Python. The Python API has two layers:

- **Plotly Express (`px`)** — high-level, one function per chart type.
- **Graph Objects (`go`)** — low-level, full control over traces and layout.

Plotly charts are HTML/JavaScript objects. They are ideal for notebooks, web apps, and exploratory dashboards. They are **not** a good fit for static Power BI Python visuals, which expect an image.

> **Fabric note:** Plotly works in Fabric notebooks and Streamlit apps. For Power BI, use Plotly to explore, then recreate the final view with native visuals or a static Matplotlib/Seaborn image.

---

## 1. Setup and built-in data
Plotly ships several datasets, so these examples work offline.

```python
from pathlib import Path
import tempfile

import plotly.express as px
import plotly.graph_objects as go

tmp = Path(tempfile.mkdtemp())

gapminder = px.data.gapminder()
print(gapminder.shape)
gapminder.head()
```

---

## 2. Plotly Express: the fast path
```python
fig = px.scatter(
    gapminder,
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="continent",
    hover_name="country",
    log_x=True,
    size_max=60,
    title="GDP per capita vs. life expectancy (2007)",
)
fig
```

In a notebook, the figure displays automatically. In a script, call `fig.show()`. To save it:

```python
html_path = tmp / "gapminder.html"
fig.write_html(str(html_path))
print(html_path)
```

### Common Plotly Express charts
```python
# Line chart over time
line = px.line(
    gapminder.query("country == 'United States'"),
    x="year",
    y="lifeExp",
    title="US life expectancy over time",
)
line
```

```python
# Bar chart
latest = gapminder.query("year == 2007").nlargest(10, "pop")
bar = px.bar(
    latest,
    x="country",
    y="pop",
    color="continent",
    title="Ten most populous countries in 2007",
)
bar
```

```python
# Histogram
hist = px.histogram(
    gapminder.query("year == 2007"),
    x="lifeExp",
    color="continent",
    nbins=30,
    title="Life expectancy distribution (2007)",
)
hist
```

```python
# Box plot
box = px.box(
    gapminder.query("year == 2007"),
    x="continent",
    y="lifeExp",
    color="continent",
    title="Life expectancy by continent (2007)",
)
box
```

---

## 3. Facets and animation
### Faceting
```python
faceted = px.scatter(
    gapminder.query("year == 2007"),
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="continent",
    facet_col="continent",
    log_x=True,
    title="Life expectancy vs. GDP by continent (2007)",
)
faceted
```

### Animation
Animation is one of Plotly's signature features. Keep the frame count reasonable; animating 12,000 points is slow.

```python
animated = px.scatter(
    gapminder.query("continent == 'Asia'"),
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="country",
    hover_name="country",
    animation_frame="year",
    animation_group="country",
    log_x=True,
    size_max=45,
    range_x=[100, 100_000],
    range_y=[20, 90],
    title="Asia: life expectancy vs. GDP over time",
)
animated
```

---

## 4. Customizing the layout
Plotly separates **data** (traces) from **layout**.

```python
styled = px.scatter(
    gapminder.query("year == 2007"),
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="continent",
    hover_name="country",
    log_x=True,
)

styled.update_layout(
    title={"text": "Customized Plotly Figure", "x": 0.5},
    xaxis_title="GDP per capita (USD, log scale)",
    yaxis_title="Life expectancy (years)",
    template="plotly_white",
    legend_title_text="Continent",
    font={"family": "Helvetica, Arial, sans-serif", "size": 12},
    margin={"l": 60, "r": 30, "t": 70, "b": 60},
)

styled.update_traces(marker={"line": {"width": 1, "color": "white"}})
styled
```

Useful templates: `"plotly"`, `"plotly_white"`, `"plotly_dark"`, `"ggplot2"`, `"seaborn"`, `"simple_white"`, `"none"`.

### Color scales
```python
colored = px.scatter(
    gapminder.query("year == 2007"),
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="lifeExp",
    color_continuous_scale="Viridis",
    hover_name="country",
    log_x=True,
    title="Continuous color scale",
)
colored
```

### Axis ranges and log scales
```python
styled.update_xaxes(type="log", range=[2, 5])
styled.update_yaxes(range=[20, 90])
styled
```

---

## 5. Graph Objects: full control
Use `go.Figure` when you need multiple traces, secondary axes, annotations, or shapes.

```python
year_2007 = gapminder.query("year == 2007")

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=year_2007["gdpPercap"],
        y=year_2007["lifeExp"],
        mode="markers",
        marker={
            "size": year_2007["pop"] / 1_000_000,
            "color": year_2007["continent"].astype("category").cat.codes,
            "colorscale": "Turbo",
            "showscale": False,
            "opacity": 0.75,
        },
        text=year_2007["country"],
        hovertemplate="<b>%{text}</b><br>GDP: %{x:,.0f}<br>Life expectancy: %{y:.1f}<extra></extra>",
    )
)

fig.update_layout(
    title="Graph Objects: full control",
    xaxis={"title": "GDP per capita", "type": "log"},
    yaxis={"title": "Life expectancy"},
    template="plotly_white",
)

fig
```

### Adding a reference line and annotation
```python
fig.add_hline(y=70, line_dash="dash", line_color="gray", annotation_text="70 years")
fig.add_vrect(x0=1_000, x1=10_000, fillcolor="lightgreen", opacity=0.1, line_width=0)
fig
```

### Subplots
```python
from plotly.subplots import make_subplots

sub = make_subplots(rows=1, cols=2, subplot_titles=("Life expectancy", "GDP per capita"))

for continent in ["Asia", "Europe"]:
    subset = year_2007.query("continent == @continent")
    sub.add_trace(
        go.Box(y=subset["lifeExp"], name=continent, legendgroup=continent),
        row=1,
        col=1,
    )
    sub.add_trace(
        go.Box(y=subset["gdpPercap"], name=continent, legendgroup=continent, showlegend=False),
        row=1,
        col=2,
    )

sub.update_layout(title="Two views of the same groups", template="plotly_white")
sub
```

---

## 6. Hover, selection, and click events
Plotly figures are JavaScript objects, so interactivity goes beyond hover text.

```python
interactive = px.scatter(
    year_2007,
    x="gdpPercap",
    y="lifeExp",
    color="continent",
    hover_name="country",
    hover_data={"pop": ":,.0f", "gdpPercap": ":,.0f", "lifeExp": ":.1f"},
    log_x=True,
)
interactive.update_layout(dragmode="select", clickmode="event+select")
interactive
```

In Dash or Streamlit, you can read selection and click events in Python callbacks. In a static HTML export, the chart remains interactive in the browser but does not call back into Python.

---

## 7. Exporting
### HTML (recommended)
```python
html_path = tmp / "interactive_plot.html"
fig.write_html(str(html_path), include_plotlyjs="cdn")
print(f"Wrote {html_path}")
```

Use `include_plotlyjs="cdn"` for small files that load Plotly from a CDN. Use `include_plotlyjs=True` for a self-contained file that works offline.

### Static images
Static export requires the `kaleido` package.

```python
try:
    png_path = tmp / "plotly_plot.png"
    fig.write_image(str(png_path), width=1000, height=600, scale=2)
    print(f"Wrote {png_path}")
except Exception as exc:
    print(f"Static export needs kaleido: {exc}")
```

### Embedding in a web page
```html
<div id="chart"></div>
<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
<script>
  Plotly.newPlot("chart", [{x: [1, 2, 3], y: [1, 4, 9]}]);
</script>
```

---

## 8. Plotly with Polars and PyArrow
Plotly Express expects pandas-like data. Convert at the boundary.

```python
import polars as pl
import pyarrow as pa

gapminder_pl = pl.from_pandas(gapminder)

# Polars -> pandas for Plotly Express
gapminder_from_pl = gapminder_pl.filter(pl.col("year") == 2007).to_pandas()

px.scatter(
    gapminder_from_pl,
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="continent",
    hover_name="country",
    log_x=True,
    title="Plotly from Polars",
)
```

PyArrow works the same way:

```python
arrow_table = pa.Table.from_pandas(year_2007, preserve_index=False)
px.scatter(
    arrow_table.to_pandas(),
    x="gdpPercap",
    y="lifeExp",
    color="continent",
    log_x=True,
    title="Plotly from PyArrow",
)
```

---

## 9. Plotly in Fabric and Power BI
| Task | Recommendation |
| --- | --- |
| Explore in a Fabric notebook | Plotly works; display the figure or export HTML to `Files/` |
| Share an interactive chart | Export HTML and host it (SharePoint, web app, static site) |
| Power BI report | Use native Power BI visuals or a static Python visual |
| Power BI Python visual | Return Matplotlib/Seaborn; Plotly interactivity is not preserved |
| Streamlit app | `st.plotly_chart(fig, use_container_width=True)` |
| Large data | Aggregate in Spark/Polars before plotting; the browser must render every point |

**Why Plotly is awkward in Power BI:** a Power BI Python visual renders an image-like output inside the report. The JavaScript interactivity of a Plotly figure is lost. Use Plotly for exploration and native visuals for the final governed report.

---

## 🏆 Challenge Exercise: The Animated Exploration
Using the `gapminder` data:
1. Create an interactive scatter plot of `gdpPercap` vs. `lifeExp`.
2. Encode `pop` as bubble size and `continent` as color.
3. Add `hover_name="country"` and a descriptive title.
4. Add an animation with `animation_frame="year"` and `animation_group="country"`.
5. Constrain the axes so the animation does not jump: set `range_x` and `range_y`.
6. Export the result to a self-contained HTML file.
7. **Bonus:** Recreate the chart with `go.Figure`, add a horizontal reference line at 70 years, and annotate one country of your choice.
8. **Fabric bonus:** save the HTML to OneLake `Files/` and open it from the Fabric portal.

---

<!-- footer-nav:start -->
[⬅️ Previous: Static plots](01_static_plots.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Statistical modeling ➡️](../04_statistics/01_regression_models.md)
<!-- footer-nav:end -->
