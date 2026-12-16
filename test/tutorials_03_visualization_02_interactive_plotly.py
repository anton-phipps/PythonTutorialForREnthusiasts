"""Auto-generated from tutorials/03_visualization/02_interactive_plotly.md. Do not edit by hand."""

# Source: tutorials/03_visualization/02_interactive_plotly.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 26
    (26, 'from pathlib import Path\nimport tempfile\n\nimport plotly.express as px\nimport plotly.graph_objects as go\n\ntmp = Path(tempfile.mkdtemp())\n\ngapminder = px.data.gapminder()\nprint(gapminder.shape)\ngapminder.head()'),
    # Block at source line 43
    (43, 'fig = px.scatter(\n    gapminder,\n    x="gdpPercap",\n    y="lifeExp",\n    size="pop",\n    color="continent",\n    hover_name="country",\n    log_x=True,\n    size_max=60,\n    title="GDP per capita vs. life expectancy (2007)",\n)\nfig'),
    # Block at source line 60
    (60, 'html_path = tmp / "gapminder.html"\nfig.write_html(str(html_path))\nprint(html_path)'),
    # Block at source line 67
    (67, '# Line chart over time\nline = px.line(\n    gapminder.query("country == \'United States\'"),\n    x="year",\n    y="lifeExp",\n    title="US life expectancy over time",\n)\nline'),
    # Block at source line 78
    (78, '# Bar chart\nlatest = gapminder.query("year == 2007").nlargest(10, "pop")\nbar = px.bar(\n    latest,\n    x="country",\n    y="pop",\n    color="continent",\n    title="Ten most populous countries in 2007",\n)\nbar'),
    # Block at source line 91
    (91, '# Histogram\nhist = px.histogram(\n    gapminder.query("year == 2007"),\n    x="lifeExp",\n    color="continent",\n    nbins=30,\n    title="Life expectancy distribution (2007)",\n)\nhist'),
    # Block at source line 103
    (103, '# Box plot\nbox = px.box(\n    gapminder.query("year == 2007"),\n    x="continent",\n    y="lifeExp",\n    color="continent",\n    title="Life expectancy by continent (2007)",\n)\nbox'),
    # Block at source line 119
    (119, 'faceted = px.scatter(\n    gapminder.query("year == 2007"),\n    x="gdpPercap",\n    y="lifeExp",\n    size="pop",\n    color="continent",\n    facet_col="continent",\n    log_x=True,\n    title="Life expectancy vs. GDP by continent (2007)",\n)\nfaceted'),
    # Block at source line 136
    (136, 'animated = px.scatter(\n    gapminder.query("continent == \'Asia\'"),\n    x="gdpPercap",\n    y="lifeExp",\n    size="pop",\n    color="country",\n    hover_name="country",\n    animation_frame="year",\n    animation_group="country",\n    log_x=True,\n    size_max=45,\n    range_x=[100, 100_000],\n    range_y=[20, 90],\n    title="Asia: life expectancy vs. GDP over time",\n)\nanimated'),
    # Block at source line 160
    (160, 'styled = px.scatter(\n    gapminder.query("year == 2007"),\n    x="gdpPercap",\n    y="lifeExp",\n    size="pop",\n    color="continent",\n    hover_name="country",\n    log_x=True,\n)\n\nstyled.update_layout(\n    title={"text": "Customized Plotly Figure", "x": 0.5},\n    xaxis_title="GDP per capita (USD, log scale)",\n    yaxis_title="Life expectancy (years)",\n    template="plotly_white",\n    legend_title_text="Continent",\n    font={"family": "Helvetica, Arial, sans-serif", "size": 12},\n    margin={"l": 60, "r": 30, "t": 70, "b": 60},\n)\n\nstyled.update_traces(marker={"line": {"width": 1, "color": "white"}})\nstyled'),
    # Block at source line 188
    (188, 'colored = px.scatter(\n    gapminder.query("year == 2007"),\n    x="gdpPercap",\n    y="lifeExp",\n    size="pop",\n    color="lifeExp",\n    color_continuous_scale="Viridis",\n    hover_name="country",\n    log_x=True,\n    title="Continuous color scale",\n)\ncolored'),
    # Block at source line 204
    (204, 'styled.update_xaxes(type="log", range=[2, 5])\nstyled.update_yaxes(range=[20, 90])\nstyled'),
    # Block at source line 215
    (215, 'year_2007 = gapminder.query("year == 2007")\n\nfig = go.Figure()\n\nfig.add_trace(\n    go.Scatter(\n        x=year_2007["gdpPercap"],\n        y=year_2007["lifeExp"],\n        mode="markers",\n        marker={\n            "size": year_2007["pop"] / 1_000_000,\n            "color": year_2007["continent"].astype("category").cat.codes,\n            "colorscale": "Turbo",\n            "showscale": False,\n            "opacity": 0.75,\n        },\n        text=year_2007["country"],\n        hovertemplate="<b>%{text}</b><br>GDP: %{x:,.0f}<br>Life expectancy: %{y:.1f}<extra></extra>",\n    )\n)\n\nfig.update_layout(\n    title="Graph Objects: full control",\n    xaxis={"title": "GDP per capita", "type": "log"},\n    yaxis={"title": "Life expectancy"},\n    template="plotly_white",\n)\n\nfig'),
    # Block at source line 248
    (248, 'fig.add_hline(y=70, line_dash="dash", line_color="gray", annotation_text="70 years")\nfig.add_vrect(x0=1_000, x1=10_000, fillcolor="lightgreen", opacity=0.1, line_width=0)\nfig'),
    # Block at source line 255
    (255, 'from plotly.subplots import make_subplots\n\nsub = make_subplots(rows=1, cols=2, subplot_titles=("Life expectancy", "GDP per capita"))\n\nfor continent in ["Asia", "Europe"]:\n    subset = year_2007.query("continent == @continent")\n    sub.add_trace(\n        go.Box(y=subset["lifeExp"], name=continent, legendgroup=continent),\n        row=1,\n        col=1,\n    )\n    sub.add_trace(\n        go.Box(y=subset["gdpPercap"], name=continent, legendgroup=continent, showlegend=False),\n        row=1,\n        col=2,\n    )\n\nsub.update_layout(title="Two views of the same groups", template="plotly_white")\nsub'),
    # Block at source line 282
    (282, 'interactive = px.scatter(\n    year_2007,\n    x="gdpPercap",\n    y="lifeExp",\n    color="continent",\n    hover_name="country",\n    hover_data={"pop": ":,.0f", "gdpPercap": ":,.0f", "lifeExp": ":.1f"},\n    log_x=True,\n)\ninteractive.update_layout(dragmode="select", clickmode="event+select")\ninteractive'),
    # Block at source line 302
    (302, 'html_path = tmp / "interactive_plot.html"\nfig.write_html(str(html_path), include_plotlyjs="cdn")\nprint(f"Wrote {html_path}")'),
    # Block at source line 313
    (313, 'try:\n    png_path = tmp / "plotly_plot.png"\n    fig.write_image(str(png_path), width=1000, height=600, scale=2)\n    print(f"Wrote {png_path}")\nexcept Exception as exc:\n    print(f"Static export needs kaleido: {exc}")'),
    # Block at source line 336
    (336, 'import polars as pl\nimport pyarrow as pa\n\ngapminder_pl = pl.from_pandas(gapminder)\n\n# Polars -> pandas for Plotly Express\ngapminder_from_pl = gapminder_pl.filter(pl.col("year") == 2007).to_pandas()\n\npx.scatter(\n    gapminder_from_pl,\n    x="gdpPercap",\n    y="lifeExp",\n    size="pop",\n    color="continent",\n    hover_name="country",\n    log_x=True,\n    title="Plotly from Polars",\n)'),
    # Block at source line 359
    (359, 'arrow_table = pa.Table.from_pandas(year_2007, preserve_index=False)\npx.scatter(\n    arrow_table.to_pandas(),\n    x="gdpPercap",\n    y="lifeExp",\n    color="continent",\n    log_x=True,\n    title="Plotly from PyArrow",\n)'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
