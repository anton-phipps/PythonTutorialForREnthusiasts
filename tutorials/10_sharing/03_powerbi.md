# Lesson 25: Power BI for Python Analysts

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 8: Sharing and Microsoft Fabric](../README.md#part-8-sharing-and-microsoft-fabric) › **Lesson 25 of 26**

[⬅️ Previous: Microsoft Fabric for data engineering](02_fabric.md) · [Next: Lesson index ➡️](../README.md)

---
<!-- nav:end -->

## Overview
**Power BI** is the presentation and distribution layer of the Microsoft stack. Python's job is to prepare data, fit models, and produce artifacts; Power BI's job is to serve governed, interactive reports to people who will never open a notebook.

The most important design decision is **where Python runs**:

| Pattern | Python runs | Result |
| --- | --- | --- |
| Precompute in a Fabric notebook/pipeline | Fabric Spark or driver | Gold Delta table read by Power BI |
| Power Query Python script | Power BI Desktop / gateway | A transformed table in the model |
| Python visual | Power BI renderer | A static image inside a report |
| External tool / XMLA | Your Python process | Model metadata or DAX queries |

For production, the first pattern is the most reliable. The others are useful but have constraints.

> **Fabric note:** a Power BI **semantic model** (formerly dataset) sits on top of data. **Direct Lake** reads Delta tables in OneLake directly, without importing a copy. It is the preferred mode for large Fabric-native tables, subject to capacity and modeling constraints.

---

## 1. The layered architecture
```text
Source systems
     |
     v
Fabric notebooks/pipelines  (Python: clean, validate, model)
     |
     v
Gold Delta tables in OneLake
     |
     v
Power BI semantic model (Direct Lake / Import / DirectQuery)
     |
     v
Reports, dashboards, apps
```

The Python analyst owns the upper-middle: **gold tables and model-ready outputs**. The semantic model owner controls measures, relationships, and security.

**Rule:** do not run pandas in the semantic model. Compute once in the pipeline; serve the result.

---

## 2. Pattern 1: precompute in Fabric (recommended)
### Step 1: produce a gold table
```python
import pandas as pd

county = pd.DataFrame({
    "county": ["A", "B", "C"],
    "year": [2024, 2024, 2024],
    "population": [10_000, 25_000, 7_500],
})

gold = (
    county.groupby("year", as_index=False)["population"]
    .sum()
    .rename(columns={"population": "total_population"})
)
print(gold)
```

In Fabric, write `gold` to `Tables/gold_population_by_year` as Delta (see Lesson 24). Then:

1. Open the Lakehouse in Power BI.
2. Create a semantic model on the gold table.
3. Use **Direct Lake** where supported.
4. Build measures in DAX; keep the table narrow and typed.

### Why this pattern wins
| Advantage | Detail |
| --- | --- |
| Performance | Power BI reads Delta directly; no Python at refresh time |
| Governance | One curated table, one set of definitions |
| Reproducibility | The pipeline is versioned; the report is a view |
| Security | Row-level security can be enforced in the model |
| Cost | Heavy compute happens once, not per visual |

### Refresh orchestration
```text
Pipeline: notebook (write gold) -> refresh semantic model -> notify
```

Use the pipeline's semantic model refresh activity rather than refreshing manually.

---

## 3. Pattern 2: Power Query Python scripts
Power BI Desktop lets you add a **Python script** step in Power Query:

1. **Get data** → **Python script**.
2. The script must assign a pandas DataFrame to a variable named `dataset`.
3. Power BI converts `dataset` into a table.

```python
# Power Query Python example
import pandas as pd

dataset = pd.DataFrame({
    "id": [1, 2, 3],
    "value": [10.5, 20.3, 15.8],
    "group": ["A", "B", "A"],
})

dataset["value_z"] = (
    dataset["value"] - dataset["value"].mean()
) / dataset["value"].std(ddof=0)
```

### Constraints you must know
| Constraint | Implication |
| --- | --- |
| Only pandas is guaranteed | Do not rely on Polars/PyArrow being installed |
| Runs at refresh time | Slow scripts slow the refresh |
| No interactive prompts | The script must be non-interactive |
| Gateway support is limited | Python in scheduled refresh generally needs a gateway configured for it; check current Microsoft support |
| Row limit | Very large results are impractical; pre-aggregate |
| Security | The script runs with the credentials of the refresh identity |

Use Power Query Python for **small, targeted transformations** (regex, fuzzy matching, a specialized library), not as the main ETL engine.

### Power Query M vs. Python
| Task | M | Python |
| --- | --- | --- |
| Simple filter/rename/join | Excellent | Overkill |
| Regex extraction | Possible but awkward | Natural |
| Statistical transformation | Hard | Natural |
| Fuzzy matching | Limited | Better with a library |
| Large data | Foldable to source | Pulls into memory |

---

## 4. Pattern 3: Python visuals
A **Python visual** renders an image inside a report using Matplotlib/Seaborn. It is useful for chart types Power BI does not provide.

### Minimal example
In the Python visual editor:

```python
import matplotlib.pyplot as plt
import pandas as pd

# 'dataset' is provided by Power BI; do not assign it.
df = dataset.groupby("group", as_index=False)["value"].mean()

fig, ax = plt.subplots(figsize=(4, 3))
ax.bar(df["group"], df["value"], color="steelblue")
ax.set_ylabel("Mean value")
ax.set_title("Mean value by group")
plt.tight_layout()
plt.show()
```

### Constraints
| Constraint | Detail |
| --- | --- |
| Static output | It is an image; Plotly interactivity is lost |
| Row limit | Python visuals cap the rows passed in (currently 150,000); pre-aggregate |
| No data exfiltration | The visual runs in a sandbox; no network calls |
| Performance | Each visual runs per render; keep it cheap |
| Accessibility | An image cannot be read by a screen reader the way a native visual can |

**Recommendation:** use native visuals for standard charts. Use a Python visual only when the chart type genuinely requires it, and always provide a text summary or tooltip.

---

## 5. Pattern 4: Semantic Link (`sempy`)
**Semantic Link** lets Python read Power BI semantic models: list models, read tables, evaluate DAX, and run model operations.

```python
try:
    import sempy.fabric as fabric

    datasets = fabric.list_datasets()
    print(datasets[["Dataset Name", "Workspace Name"]])
except ImportError:
    print("sempy is optional; install it with 'pip install semantic-link'.")
except Exception as exc:
    print(f"Semantic Link requires a Fabric workspace: {exc}")
```

### Evaluate a DAX measure
```python
try:
    import sempy.fabric as fabric

    result = fabric.evaluate_dax(
        dataset="Sales Model",
        dax_string="""
        EVALUATE
        SUMMARIZECOLUMNS(
            'Date'[Year],
            "Revenue", [Total Revenue]
        )
        """,
    )
    print(result)
except Exception as exc:
    print(f"DAX evaluation skipped: {exc}")
```

This is how Python can reuse the **official** business logic instead of reimplementing it.

### When to use Semantic Link
| Use | Why |
| --- | --- |
| Validate a model from a notebook | Compare DAX results with a source query |
| Build a report-quality extract | Use governed measures |
| Detect model issues | List unused columns, check relationships |
| Automate model operations | Refresh, export, document |

Do not use it to bypass model security. It runs with the caller's identity and permissions.

---

## 6. DAX for people who know R
You do not need to become a DAX expert, but you need to read it.

| R / dplyr | DAX |
| --- | --- |
| `summarise(total = sum(x))` | `Total = SUM('Table'[x])` |
| `filter()` | `CALCULATE(..., 'Table'[col] = "A")` |
| `n_distinct()` | `DISTINCTCOUNT('Table'[id])` |
| `lag()` | `PREVIOUSYEAR`, `DATEADD` |
| `if_else()` | `IF()` |
| Ratio measure | `DIVIDE([Numerator], [Denominator])` |

```dax
Total Population := SUM('gold_population_by_year'[total_population])

Population YoY % :=
VAR CurrentYear = [Total Population]
VAR PriorYear =
    CALCULATE(
        [Total Population],
        DATEADD('Date'[Date], -1, YEAR)
    )
RETURN
    DIVIDE(CurrentYear - PriorYear, PriorYear)
```

### Modeling rules that prevent pain
- Use a dedicated **Date table** marked as a date table.
- Create **relationships** on keys, not on text descriptions.
- Keep measures in one table or a dedicated measures table.
- Prefer **star schemas**: fact tables + conformed dimensions.
- Avoid bidirectional relationships unless you can explain why.
- Name columns for business users, not for the source system.

---

## 7. Direct Lake vs. Import vs. DirectQuery
| Mode | How it reads | Best for | Watch out |
| --- | --- | --- | --- |
| **Import** | Copies data into the model | Small/medium models, fastest interaction | Refresh cost and model size |
| **DirectQuery** | Queries the source per visual | Very large or near-real-time data | Source performance and query limits |
| **Direct Lake** | Reads Delta/Parquet in OneLake | Fabric Lakehouse/Warehouse data | Requires Fabric capacity and supported Delta layout |

### Direct Lake prerequisites (conceptual)
- Data in OneLake, in Delta format.
- A Fabric capacity and a supported semantic model.
- Tables that have not been invalidated by unsupported schema changes.

Direct Lake is not "no modeling": you still need relationships, measures, and a date table. It simply avoids importing a second copy of the data.

### Choosing a mode
```text
Is the data in Fabric/OneLake as Delta?
  yes -> Is Direct Lake supported and the capacity sized for it?
           yes -> Direct Lake
           no  -> Import (if it fits) or DirectQuery
  no  -> Is the source fast and always available?
           yes -> DirectQuery
           no  -> Import
```

---

## 8. Publishing Python outputs safely
| Output | How to publish |
| --- | --- |
| Aggregated table | Gold Delta table → semantic model |
| Model predictions | Prediction table → semantic model |
| Static figure | Python visual or an image in `Files/` |
| Interactive HTML | SharePoint/web app; not a native report visual |
| Notebook report | Quarto HTML/PDF in `Files/` (Lesson 23) |

### Do not
- Embed credentials in a Python visual or Power Query script.
- Pull raw personal data into a report visual.
- Recompute a heavy model on every refresh.
- Assume a Python visual is interactive.

### Do
- Write predictions and aggregates to Delta.
- Log the model version and run date in the gold table.
- Validate row counts and key uniqueness before refresh.
- Document the refresh schedule and owner.

---

## 9. R → Power BI map
| Need | R ecosystem | Power BI / Fabric |
| --- | --- | --- |
| Interactive report | Shiny | Power BI report |
| Publish to a portal | Posit Connect | Power BI service / Fabric app |
| Scheduled refresh | cron, Connect | Fabric pipeline |
| Reuse business logic | R package functions | DAX measures / Semantic Link |
| Model metadata | `DMV` queries | XMLA / Semantic Link |
| Custom visual | `htmlwidgets` | Python visual (static) or custom visual |

---

## 🏆 Challenge Exercise: From Model to Report
1. Take the gold table you built in Lesson 24 (`total population by year`).
2. Add a second table: population by county and year.
3. In Fabric, create a semantic model with a relationship between the tables (or a shared date dimension).
4. Write DAX measures for total population and year-over-year change.
5. Design a one-page report: a card, a line chart, and a bar chart by county.
6. Add a **Python visual** that shows a distribution or a custom chart, and pre-aggregate to fewer than 10,000 rows.
7. Publish to a workspace and schedule a refresh through the pipeline.
8. **Bonus:** use `sempy.fabric.evaluate_dax()` in a notebook to validate one measure against the source table.
9. **Discussion:** which parts belong in Python, which in DAX, and why?

---

<!-- footer-nav:start -->
[⬅️ Previous: Microsoft Fabric for data engineering](02_fabric.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Lesson index ➡️](../README.md)
<!-- footer-nav:end -->
