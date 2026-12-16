"""Auto-generated from tutorials/03_visualization/01_static_plots.md. Do not edit by hand."""

# Source: tutorials/03_visualization/01_static_plots.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 27
    (27, 'from pathlib import Path\nimport tempfile\n\nimport numpy as np\nimport pandas as pd\n\ntmp = Path(tempfile.mkdtemp())\n\ncars = pd.DataFrame({\n    "model": ["mazda", "honda", "ford", "toyota", "bmw", "audi", "kia", "volvo"],\n    "cyl": [4, 4, 8, 4, 6, 6, 4, 5],\n    "hp": [110, 95, 245, 62, 180, 205, 60, 130],\n    "wt": [2.62, 2.14, 3.44, 3.15, 3.57, 3.85, 2.32, 3.01],\n    "mpg": [21.0, 22.0, 14.0, 24.0, 18.0, 17.0, 26.0, 19.0],\n    "origin": ["Japan", "Japan", "USA", "Japan", "Germany", "Germany", "Korea", "Sweden"],\n})\n\ncars.head()'),
    # Block at source line 51
    (51, 'import matplotlib\nmatplotlib.use("Agg")   # no GUI; saves files instead of opening windows\nimport matplotlib.pyplot as plt'),
    # Block at source line 66
    (66, 'fig, ax = plt.subplots(figsize=(7, 4))\n\nax.plot(cars["hp"], cars["mpg"], marker="o", linestyle="--", color="steelblue", label="Cars")\nax.set_title("Horsepower vs. Fuel Economy")\nax.set_xlabel("Horsepower")\nax.set_ylabel("Miles per gallon")\nax.legend()\nax.grid(alpha=0.3)\n\nfig.tight_layout()\nfig.savefig(tmp / "matplotlib_line.png", dpi=150, bbox_inches="tight")\nplt.close(fig)\n\nprint("saved", tmp / "matplotlib_line.png")'),
    # Block at source line 84
    (84, 'fig, axes = plt.subplots(1, 2, figsize=(10, 4))\n\naxes[0].hist(cars["hp"], bins=6, color="slateblue", edgecolor="white")\naxes[0].set_title("Distribution of horsepower")\naxes[0].set_xlabel("hp")\n\naxes[1].boxplot(cars["mpg"], vert=True)\naxes[1].set_title("Fuel economy")\naxes[1].set_ylabel("mpg")\n\nfig.tight_layout()\nfig.savefig(tmp / "matplotlib_distributions.png", dpi=150, bbox_inches="tight")\nplt.close(fig)'),
    # Block at source line 101
    (101, 'fig, ax = plt.subplots(figsize=(7, 4))\n\nfor origin, group in cars.groupby("origin"):\n    ax.scatter(group["hp"], group["mpg"], label=origin, s=60, alpha=0.8)\n\nax.set_xlabel("Horsepower")\nax.set_ylabel("Miles per gallon")\nax.set_title("Fuel economy by origin")\nax.legend(title="Origin")\nfig.tight_layout()\nfig.savefig(tmp / "matplotlib_groups.png", dpi=150, bbox_inches="tight")\nplt.close(fig)'),
    # Block at source line 124
    (124, 'import seaborn as sns\n\nsns.set_theme(style="whitegrid", context="notebook")\n\nfig, ax = plt.subplots(figsize=(7, 4))\nsns.scatterplot(\n    data=cars,\n    x="hp",\n    y="mpg",\n    hue="origin",\n    size="wt",\n    sizes=(40, 160),\n    alpha=0.85,\n    ax=ax,\n)\nax.set_title("Horsepower vs. fuel economy")\nfig.tight_layout()\nfig.savefig(tmp / "seaborn_scatter.png", dpi=150, bbox_inches="tight")\nplt.close(fig)'),
    # Block at source line 147
    (147, '# Histogram with a kernel density estimate\nfig, ax = plt.subplots(figsize=(7, 4))\nsns.histplot(data=cars, x="hp", hue="origin", kde=True, ax=ax)\nax.set_title("Horsepower distribution by origin")\nfig.tight_layout()\nfig.savefig(tmp / "seaborn_hist.png", dpi=150, bbox_inches="tight")\nplt.close(fig)'),
    # Block at source line 160
    (160, 'g = sns.relplot(\n    data=cars,\n    x="hp",\n    y="mpg",\n    hue="cyl",\n    col="origin",\n    kind="scatter",\n    height=3,\n    aspect=1.1,\n)\ng.set_axis_labels("Horsepower", "Miles per gallon")\ng.savefig(tmp / "seaborn_facets.png", dpi=150, bbox_inches="tight")\nplt.close("all")'),
    # Block at source line 177
    (177, 'fig, ax = plt.subplots(figsize=(7, 4))\nsns.regplot(data=cars, x="hp", y="mpg", ci=95, scatter_kws={"s": 50}, ax=ax)\nax.set_title("Linear fit with confidence interval")\nfig.tight_layout()\nfig.savefig(tmp / "seaborn_regplot.png", dpi=150, bbox_inches="tight")\nplt.close(fig)'),
    # Block at source line 193
    (193, 'try:\n    from plotnine import (\n        ggplot, aes, geom_point, geom_smooth, facet_wrap,\n        theme_minimal, labs, scale_color_brewer,\n    )\n\n    HAS_PLOTNINE = True\n    print("plotnine is available")\nexcept ImportError:\n    HAS_PLOTNINE = False\n    print("plotnine is optional; install it with \'uv add plotnine\'.")'),
    # Block at source line 208
    (208, 'if HAS_PLOTNINE:\n    plot = (\n        ggplot(cars, aes(x="hp", y="mpg", color="origin"))\n        + geom_point(size=3, alpha=0.8)\n        + geom_smooth(method="lm", se=False)\n        + facet_wrap("~origin")\n        + scale_color_brewer(type="qual", palette="Set2")\n        + theme_minimal()\n        + labs(\n            title="Horsepower vs. fuel economy",\n            x="Horsepower",\n            y="Miles per gallon",\n            color="Origin",\n        )\n    )\n    print(plot)'),
    # Block at source line 228
    (228, 'if HAS_PLOTNINE:\n    plot.save(tmp / "plotnine_scatter.png", dpi=150, verbose=False)\n    print("saved", tmp / "plotnine_scatter.png")'),
    # Block at source line 258
    (258, 'import polars as pl\nimport pyarrow as pa\n\ncars_pl = pl.from_pandas(cars)\ncars_arrow = pa.Table.from_pandas(cars, preserve_index=False)\n\n# Matplotlib accepts NumPy arrays or sequences\nfig, ax = plt.subplots(figsize=(6, 4))\nax.scatter(cars_pl["hp"].to_numpy(), cars_pl["mpg"].to_numpy(), color="darkorange")\nax.set_title("Matplotlib from Polars")\nfig.tight_layout()\nfig.savefig(tmp / "matplotlib_from_polars.png", dpi=150, bbox_inches="tight")\nplt.close(fig)\n\n# Seaborn/Plotnine: convert at the boundary\ncars_from_polars = cars_pl.to_pandas()\ncars_from_arrow = cars_arrow.to_pandas()\n\nfig, ax = plt.subplots(figsize=(6, 4))\nsns.scatterplot(data=cars_from_arrow, x="hp", y="mpg", hue="origin", ax=ax)\nax.set_title("Seaborn from PyArrow")\nfig.tight_layout()\nfig.savefig(tmp / "seaborn_from_arrow.png", dpi=150, bbox_inches="tight")\nplt.close(fig)'),
    # Block at source line 291
    (291, 'fig, ax = plt.subplots(figsize=(8, 5))   # inches\nax.plot([1, 2, 3], [2, 4, 3])\nax.set_title("Export example")\n\n# Raster: web and reports\nfig.savefig(tmp / "plot_150.png", dpi=150, bbox_inches="tight", facecolor="white")\n\n# Vector: papers and slides (no resolution loss)\nfig.savefig(tmp / "plot_vector.pdf", bbox_inches="tight", facecolor="white")\nfig.savefig(tmp / "plot_vector.svg", bbox_inches="tight", facecolor="white")\nplt.close(fig)'),
    # Block at source line 313
    (313, 'plt.rcParams.update({\n    "font.size": 11,\n    "axes.titlesize": 14,\n    "axes.labelsize": 12,\n    "figure.facecolor": "white",\n    "savefig.facecolor": "white",\n})'),
    # Block at source line 355
    (355, '# Save a figure for downstream use in Fabric\noutput = tmp / "fabric_ready_plot.png"\nfig, ax = plt.subplots(figsize=(7, 4))\nax.bar(cars["model"], cars["hp"], color="steelblue")\nax.set_ylabel("Horsepower")\nax.set_title("Horsepower by model")\nfig.tight_layout()\nfig.savefig(output, dpi=200, bbox_inches="tight")\nplt.close(fig)\nprint(output)'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
