# Lesson 18: Building Local User Interfaces

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 6: Advanced Python](../README.md#part-6-advanced-python) › **Lesson 18 of 26**

[⬅️ Previous: Interacting with APIs](03_apis.md) · [Next: Git fundamentals ➡️](../09_version_control/01_git_basics.md)

---
<!-- nav:end -->

## Overview
In R you have **Shiny**. In Python you have several options:

| Tool | R analogue | Best for |
| --- | --- | --- |
| **Streamlit** | A simple Shiny app / flexdashboard | Fast internal dashboards and prototypes |
| **Shiny for Python** | Shiny | Reactive apps with fine-grained updates |
| **Gradio** | No direct analogue | ML demos, model input/output |
| **Dash** | Shiny + Plotly | Production analytical apps with Plotly |
| **Tkinter / PySide** | Desktop GUI | Local desktop utilities |

This lesson focuses on Streamlit and Shiny for Python, because they cover most analyst use cases.

> **Fabric note:** a local Streamlit app is for exploration and internal tooling. For governed, shareable reporting, publish a Power BI report or use a Fabric app. Do not assume Streamlit is hosted by Fabric.

---

## 1. Streamlit: the speed demon
Streamlit turns a Python script into a web app. Its mental model is simple: **the script reruns from top to bottom whenever a widget changes**.

### A minimal app
```python
# no-test: application template; run with 'streamlit run app.py'
# app.py
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Research Dashboard", layout="wide")
st.title("My Research Dashboard")

n_points = st.slider("Number of points", min_value=10, max_value=1_000, value=100)
data = pd.DataFrame({
    "x": np.random.randn(n_points),
    "y": np.random.randn(n_points),
})

st.write(f"Generated {n_points} points.")
st.dataframe(data.head(20))
st.scatter_chart(data, x="x", y="y")
```

Run it with:

```bash
streamlit run app.py
```

Streamlit opens a browser window. The script runs on every interaction, so keep expensive work out of the top level.

### Widgets
```python
# no-test: application template; run with 'streamlit run app_widgets.py'
# app_widgets.py
import pandas as pd
import streamlit as st

st.title("Widgets")

name = st.text_input("Your name", "Analyst")
age = st.number_input("Age", min_value=0, max_value=120, value=30)
department = st.selectbox("Department", ["Research", "Finance", "Operations"])
remote = st.checkbox("Remote", value=True)
start_date = st.date_input("Start date")

st.write({
    "name": name,
    "age": age,
    "department": department,
    "remote": remote,
    "start_date": start_date,
})
```

### File upload and filtering
```python
# no-test: application template; run with 'streamlit run app_upload.py'
# app_upload.py
import pandas as pd
import streamlit as st

st.title("CSV Explorer")

uploaded = st.file_uploader("Upload a CSV", type=["csv"])
if uploaded is not None:
    df = pd.read_csv(uploaded)
    st.write("Preview", df.head())

    column = st.selectbox("Choose a column", df.columns)
    st.bar_chart(df[column].value_counts().head(20))
else:
    st.info("Upload a CSV to begin.")
```

### Caching
Streamlit reruns the whole script. Use `st.cache_data` for data loading and `st.cache_resource` for expensive objects (database connections, models).

```python
# no-test: application template; run with 'streamlit run app_cached.py'
# app_cached.py
import pandas as pd
import streamlit as st

@st.cache_data(show_spinner=False)
def load_data(path: str) -> pd.DataFrame:
    return pd.read_parquet(path)

@st.cache_resource
def get_connection():
    # Example: return a database engine
    return None

st.title("Cached loading")
# df = load_data("Files/sales.parquet")
# st.dataframe(df.head())
```

Cache invalidation matters. If the underlying file changes, clear the cache or include a version/hash in the cache key.

### Session state
`st.session_state` persists values across reruns.

```python
# no-test: application template; run with 'streamlit run app_state.py'
# app_state.py
import streamlit as st

st.title("Counter")

if "count" not in st.session_state:
    st.session_state.count = 0

if st.button("Increment"):
    st.session_state.count += 1

st.write("Count:", st.session_state.count)
```

### Layout
```python
# no-test: application template; run with 'streamlit run app_layout.py'
# app_layout.py
import streamlit as st

st.title("Layout")

left, right = st.columns(2)
with left:
    st.header("Filters")
    st.selectbox("Region", ["All", "East", "West"])
with right:
    st.header("Results")
    st.metric("Revenue", "$1.2M", "+8%")

tab1, tab2 = st.tabs(["Overview", "Details"])
with tab1:
    st.write("Overview content")
with tab2:
    st.write("Details content")

with st.sidebar:
    st.header("Settings")
    st.slider("Threshold", 0.0, 1.0, 0.5)
```

### Charts inside Streamlit
```python
# no-test: application template; run with 'streamlit run app_charts.py'
# app_charts.py
import pandas as pd
import plotly.express as px
import streamlit as st

df = px.data.gapminder()
year = st.selectbox("Year", sorted(df["year"].unique()), index=0)
subset = df[df["year"] == year]

fig = px.scatter(
    subset,
    x="gdpPercap",
    y="lifeExp",
    size="pop",
    color="continent",
    hover_name="country",
    log_x=True,
)

st.plotly_chart(fig, use_container_width=True)
```

Streamlit also has built-in charts (`st.line_chart`, `st.bar_chart`, `st.area_chart`, `st.map`) for quick views.

### Streamlit best practices
- Keep the top level fast; use caches.
- Use `st.form` for multi-field submissions, so the app does not rerun on every keystroke.
- Use `st.stop()` to halt rendering when prerequisites are missing.
- Do not put secrets in code; use `st.secrets` and a `.streamlit/secrets.toml` that is git-ignored.
- Separate data logic from UI code so you can test it.
- Pin Streamlit versions; the API changes frequently.

---

## 2. Shiny for Python: the familiar choice
If you know R Shiny, **Shiny for Python** feels like home. It uses the same UI + server + reactive model.

### A minimal app
```python
# no-test: application template; run with 'shiny run app_shiny.py'
# app_shiny.py
from shiny import App, render, ui
import matplotlib.pyplot as plt
import numpy as np

app_ui = ui.page_fluid(
    ui.h2("My Shiny App"),
    ui.input_slider("n", "Number of points", min=10, max=1000, value=100),
    ui.output_plot("scatter"),
)

def server(input, output, session):
    @render.plot
    def scatter():
        n = input.n()
        x = np.random.randn(n)
        y = np.random.randn(n)
        fig, ax = plt.subplots()
        ax.scatter(x, y, alpha=0.7)
        ax.set_title(f"{n} random points")
        return fig

app = App(app_ui, server)
```

Run it with:

```bash
shiny run --reload app_shiny.py
```

### Reactivity
Shiny tracks dependencies automatically. A `@reactive.calc` runs only when its inputs change.

```python
# no-test: application template; run with 'shiny run app_reactive.py'
# app_reactive.py
from shiny import App, reactive, render, ui
import pandas as pd

app_ui = ui.page_fluid(
    ui.input_select("region", "Region", ["East", "West"]),
    ui.output_text("message"),
    ui.output_data_frame("table"),
)

def server(input, output, session):
    @reactive.calc
    def filtered():
        df = pd.DataFrame({
            "region": ["East", "West", "East", "West"],
            "amount": [100, 150, 90, 120],
        })
        return df[df["region"] == input.region()]

    @render.text
    def message():
        return f"Rows: {len(filtered())}"

    @render.data_frame
    def table():
        return filtered()

app = App(app_ui, server)
```

### R Shiny → Shiny for Python
| R Shiny | Shiny for Python |
| --- | --- |
| `fluidPage()` | `ui.page_fluid()` |
| `sliderInput()` | `ui.input_slider()` |
| `selectInput()` | `ui.input_select()` |
| `plotOutput()` | `ui.output_plot()` |
| `renderPlot()` | `@render.plot` |
| `reactive()` | `@reactive.calc` |
| `observeEvent()` | `@reactive.effect` |
| `shinyApp(ui, server)` | `App(app_ui, server)` |
| `runApp()` | `shiny run app.py` |

### When to choose Shiny over Streamlit
- You need fine-grained reactivity and partial updates.
- Your app has complex dependencies and state.
- You want a familiar mental model from R Shiny.
- You need more control over layout and server-side logic.

Choose Streamlit when you want a working prototype in an hour.

---

## 3. Gradio: quick ML demos
Gradio is designed for model demos: inputs on one side, outputs on the other.

```python
# no-test: application template; launch with demo.launch()
# app_gradio.py
import gradio as gr

def greet(name: str, intensity: int) -> str:
    return f"Hello {name}! " + "!" * intensity

demo = gr.Interface(
    fn=greet,
    inputs=[gr.Textbox(label="Name"), gr.Slider(0, 5, value=2, step=1, label="Intensity")],
    outputs=gr.Textbox(label="Greeting"),
    title="Gradio Demo",
)

# demo.launch()
```

Gradio is excellent for sharing a model with stakeholders, but it is not a general-purpose dashboard tool.

---

## 4. Desktop UIs
If you need a standalone desktop application:

| Tool | Notes |
| --- | --- |
| **Tkinter** | Built into Python; simple windows and forms |
| **CustomTkinter** | Modern-looking Tkinter |
| **PySide6 / PyQt6** | Professional desktop apps; steeper learning curve |
| **Dear PyGui** | High-performance immediate-mode GUI |

For most analysts, a web app is easier to share and maintain. Desktop UIs are best for local utilities that need filesystem access or offline operation.

---

## 5. Explaining your app to stakeholders
A dashboard is a product, not just a script. Before building:

1. **Who** is the audience?
2. **What decision** does the app support?
3. **What is the smallest** useful view?
4. **Where does the data come from**, and how fresh is it?
5. **What happens** when the data is missing or late?
6. **Who owns** the app after you move on?

A one-page app that answers one question beats a sprawling dashboard nobody uses.

---

## 6. Local UIs in Microsoft Fabric
| Need | Recommendation |
| --- | --- |
| Personal exploration | Streamlit/Shiny on your laptop |
| Internal prototype | Streamlit Community Cloud / internal hosting (not Fabric) |
| Governed enterprise reporting | Power BI report or Fabric app |
| Model demo | Gradio or Streamlit, with clear limitations |
| Data access | Use the same Fabric SQL/Delta patterns from Lessons 16 and 24 |
| Secrets | `st.secrets` locally; Key Vault / `notebookutils` in Fabric |

**Don't** point a public Streamlit app at a production Lakehouse with a high-privilege token. Use a service account with read-only access, or materialize a small extract.

---

## 🏆 Challenge Exercise: The Data Filter App
1. Create `filter_app.py`.
2. Use Streamlit to:
   - ask the user to upload a CSV (`st.file_uploader`);
   - display the first five rows;
   - let the user select a numeric column (`st.selectbox`);
   - display a histogram of that column (`st.bar_chart` or `st.plotly_chart`);
   - show summary statistics in a separate tab.
3. Add a button that recalculates the summary only when clicked (use `st.form` or session state).
4. **Bonus:** convert the app to Shiny for Python.
5. **Fabric bonus:** replace the CSV upload with a query against a Fabric SQL endpoint, and cache the result.

---

<!-- footer-nav:start -->
[⬅️ Previous: Interacting with APIs](03_apis.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Git fundamentals ➡️](../09_version_control/01_git_basics.md)
<!-- footer-nav:end -->
