# Lesson 15: Advanced Python for Analysts

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 6: Advanced Python](../README.md#part-6-advanced-python) › **Lesson 15 of 26**

[⬅️ Previous: Deep learning with PyTorch](../07_ml_deep_learning/03_pytorch_neural_networks.md) · [Next: Databases & SQL endpoints ➡️](02_databases.md)

---
<!-- nav:end -->

## Overview
This lesson covers the Python features that make analysis code **maintainable, testable, and fast**:

- type hints and docstrings;
- dataclasses;
- `pathlib` for file paths;
- context managers and generators;
- decorators;
- error handling and logging;
- profiling and vectorization;
- project structure and testing.

You do not need all of these on day one. Adopt them as your scripts grow from a notebook cell into something a team depends on.

> **Fabric note:** the same habits apply inside Fabric notebooks. Put reusable logic in modules/wheels, use `notebookutils` for secrets and file operations, and log instead of scattering `print()` calls.

---

## 1. Type hints and docstrings
R documentation often lives in separate `.Rd` files. In Python, documentation lives next to the code.

```python
def calculate_growth(initial: float, final: float) -> float:
    """Calculate the percentage growth between two values.

    Args:
        initial: The starting value. Must be non-zero.
        final: The ending value.

    Returns:
        The growth as a decimal (0.10 means 10%).

    Raises:
        ValueError: If ``initial`` is zero.
    """
    if initial == 0:
        raise ValueError("initial must be non-zero")
    return (final - initial) / initial

print(calculate_growth(100, 110))
```

### Why type hints matter
- Editors catch mistakes before you run the code.
- `mypy`/`pyright` can find inconsistent types.
- Readers understand the contract without reverse-engineering the function.
- They are **not** enforced at runtime. Use validation for external input.

```python
from typing import Iterable

def mean(values: Iterable[float]) -> float:
    values = list(values)
    if not values:
        raise ValueError("mean() requires at least one value")
    return sum(values) / len(values)

print(mean([1, 2, 3]))
```

Modern Python supports built-in generics: `list[float]`, `dict[str, int]`, `tuple[int, ...]`, and `X | None` instead of `Optional[X]`.

---

## 2. Dataclasses
A `dataclass` generates `__init__`, `__repr__`, and equality methods for simple data containers.

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Experiment:
    name: str
    accuracy: float
    tags: tuple[str, ...] = field(default_factory=tuple)

exp = Experiment(name="baseline", accuracy=0.91, tags=("linear", "diabetes"))
print(exp)

# Frozen means immutable: this raises an error.
try:
    exp.accuracy = 0.95
except Exception as exc:
    print(type(exc).__name__, exc)
```

Use `frozen=True` for value objects. Use a regular class when behavior and mutable state are central.

### `__post_init__` validation
```python
@dataclass
class Thresholds:
    low: float
    high: float

    def __post_init__(self):
        if self.low >= self.high:
            raise ValueError("low must be less than high")

print(Thresholds(0.2, 0.8))
```

---

## 3. Paths with `pathlib`
Avoid string concatenation and absolute paths. `pathlib` is cross-platform and reads clearly.

```python
from pathlib import Path
import tempfile

root = Path(tempfile.mkdtemp())
data_dir = root / "data"
data_dir.mkdir(parents=True, exist_ok=True)

file_path = data_dir / "cars.csv"
file_path.write_text("model,mpg\nmazda,21\n", encoding="utf-8")

print(file_path)
print(file_path.exists())
print(file_path.suffix)
print(file_path.stem)
print(file_path.parent)

for path in data_dir.glob("*.csv"):
    print("Found:", path.name)
```

### Project-relative paths
```python
PROJECT_ROOT = Path.cwd()
DATA_DIR = PROJECT_ROOT / "data"
ARTIFACT_DIR = PROJECT_ROOT / "artifacts"
ARTIFACT_DIR.mkdir(exist_ok=True)
```

In notebooks, `Path.cwd()` is the notebook's directory. Do not assume it is the repository root; resolve it explicitly if needed:

```python
# Walk upward until a marker file is found
def find_project_root(start: Path, marker: str = "pyproject.toml") -> Path:
    current = start.resolve()
    for parent in [current, *current.parents]:
        if (parent / marker).exists():
            return parent
    raise FileNotFoundError(f"Could not find {marker} above {start}")

print(find_project_root(Path.cwd()))
```

---

## 4. Context managers
Context managers guarantee cleanup even when errors occur. Use them for files, database connections, temporary directories, and locks.

```python
from contextlib import contextmanager

@contextmanager
def timed(label: str):
    import time
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed = time.perf_counter() - start
        print(f"{label}: {elapsed:.4f}s")

with timed("sum"):
    total = sum(range(1_000_000))
```

The `finally` block runs whether the body succeeds or raises.

### Class-based context manager
```python
class OpenFile:
    def __init__(self, path, mode):
        self.path = path
        self.mode = mode
        self.handle = None

    def __enter__(self):
        self.handle = open(self.path, self.mode, encoding="utf-8")
        return self.handle

    def __exit__(self, exc_type, exc, traceback):
        if self.handle:
            self.handle.close()
        return False   # do not suppress exceptions

with OpenFile(file_path, "r") as handle:
    print(handle.read())
```

In practice, use `with open(...)` or `Path.read_text()` rather than writing your own file manager.

---

## 5. Generators
A generator produces values lazily. It is ideal for large files or streams where you do not want to load everything into memory.

```python
def read_lines(path):
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            yield line.rstrip("\n")

for line in read_lines(file_path):
    print(line)
```

### Batch processing
```python
def batched(iterable, size):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch

for batch in batched(range(10), 3):
    print(batch)
```

Generators are the Python equivalent of a lazy iterator. They are not a DataFrame; for tabular data, use Polars lazy frames or PyArrow `iter_batches`.

---

## 6. Decorators
A decorator wraps a function to add behavior: timing, logging, retries, caching, authentication.

```python
import functools
import time

def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__} took {elapsed:.4f}s")
        return result
    return wrapper

@timer
def analyze():
    time.sleep(0.05)
    return "done"

print(analyze())
print(analyze.__name__)   # "analyze" because of functools.wraps
```

### Retry decorator
```python
def retry(times=3, delay=0.1):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_error = exc
                    time.sleep(delay)
            raise last_error
        return wrapper
    return decorator

@retry(times=2, delay=0.01)
def flaky():
    raise ConnectionError("temporary failure")

try:
    flaky()
except ConnectionError as exc:
    print("Failed after retries:", exc)
```

For production retries, use a library such as `tenacity` instead of writing your own.

---

## 7. Error handling
In R you might use `tryCatch()`. Python uses `try` / `except` / `else` / `finally`.

```python
def safe_divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("Cannot divide by zero")
        return None
    except TypeError as exc:
        print(f"Invalid types: {exc}")
        return None
    else:
        print("Division succeeded")
        return result
    finally:
        print("This always runs")

print(safe_divide(10, 2))
print(safe_divide(10, 0))
```

### Raise, don't hide
Do not catch every exception and silently continue. That turns a bug into a wrong result.

```python
# BAD: hides the real problem
try:
    value = int("not a number")
except Exception:
    value = 0

# GOOD: handle the specific error
try:
    value = int("not a number")
except ValueError as exc:
    print(f"Invalid integer: {exc}")
    value = None
```

### Custom exceptions
```python
class DataValidationError(ValueError):
    pass

def validate_positive(value):
    if value <= 0:
        raise DataValidationError(f"expected a positive value, got {value}")
    return value

try:
    validate_positive(-1)
except DataValidationError as exc:
    print(exc)
```

---

## 8. Logging instead of `print()`
`print()` is fine for a notebook. For scripts, pipelines, and Fabric notebooks, use `logging`.

```python
import logging

logger = logging.getLogger("research")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)

logger.info("Starting analysis")
logger.warning("Missing values detected")
logger.error("This is an error message")
```

| Level | Use |
| --- | --- |
| `DEBUG` | Detailed diagnostics |
| `INFO` | Normal progress |
| `WARNING` | Something unexpected but recoverable |
| `ERROR` | A failure you handled |
| `CRITICAL` | The process cannot continue |

Do not log secrets, tokens, or personal data.

---

## 9. Profiling and performance
### Measure before optimizing
```python
import time

def slow_sum(n):
    total = 0
    for i in range(n):
        total += i
    return total

start = time.perf_counter()
slow_sum(1_000_000)
print(f"loop: {time.perf_counter() - start:.4f}s")

start = time.perf_counter()
sum(range(1_000_000))
print(f"built-in: {time.perf_counter() - start:.4f}s")
```

### `cProfile`
```python
import cProfile
import pstats
import io

profiler = cProfile.Profile()
profiler.enable()
slow_sum(200_000)
profiler.disable()

stream = io.StringIO()
stats = pstats.Stats(profiler, stream=stream).sort_stats("cumulative")
stats.print_stats(5)
print(stream.getvalue())
```

### Vectorize instead of looping over rows
```python
import numpy as np
import pandas as pd

n = 100_000
pdf = pd.DataFrame({"a": np.arange(n), "b": np.arange(n)})

start = time.perf_counter()
pdf["c"] = pdf["a"] + pdf["b"]
print(f"vectorized: {time.perf_counter() - start:.5f}s")

start = time.perf_counter()
pdf["d"] = [a + b for a, b in zip(pdf["a"], pdf["b"])]
print(f"loop:       {time.perf_counter() - start:.5f}s")
```

Use the fastest tool for the job: NumPy for numeric arrays, pandas/Polars for tabular operations, PyArrow for files, Spark for scale.

---

## 10. Modules, packages, and configuration
### Move logic out of notebooks
```text
project/
  pyproject.toml
  src/
    research/
      __init__.py
      cleaning.py
      features.py
      models.py
  notebooks/
    exploration.ipynb
  tests/
    test_cleaning.py
```

```python
# src/research/cleaning.py
def standardize_columns(name: str) -> str:
    return name.strip().lower().replace(" ", "_")
```

```python
# no-test: illustrative import from the example package
# notebook
from research.cleaning import standardize_columns
```

Install the local package in editable mode:

```bash
uv pip install -e .
```

### Configuration and secrets
Use environment variables for configuration and secrets. Never hard-code tokens.

```python
import os

api_url = os.getenv("API_URL", "https://api.example.com")
api_token = os.getenv("API_TOKEN")

if api_token is None:
    print("API_TOKEN is not set; running in offline mode.")
else:
    print("API_TOKEN is set (do not print its value).")
```

For local development, use a `.env` file that is **git-ignored**. For Fabric, use `notebookutils.credentials.getSecret`.

---

## 11. Testing
A notebook is not a test suite. Put reusable logic in modules and test it with `pytest`.

```python
# no-test: illustrative test module for the example package
# tests/test_cleaning.py
from research.cleaning import standardize_columns

def test_standardize_columns():
    assert standardize_columns(" Total Sales ") == "total_sales"
    assert standardize_columns("A  B") == "a__b"
```

```bash
uv add --dev pytest
uv run pytest
```

Test the edges: empty input, missing values, duplicate keys, time zones, and invalid types. These are the cases that break production pipelines.

---

## 12. Code quality tools
| Tool | Purpose | Command |
| --- | --- | --- |
| `ruff` | Linting and formatting | `uv run ruff check .` |
| `ruff format` | Formatting (Black-compatible) | `uv run ruff format .` |
| `mypy` / `pyright` | Static type checking | `uv run mypy src` |
| `pytest` | Testing | `uv run pytest` |
| `pre-commit` | Run checks before commit | `pre-commit install` |

A minimal `pyproject.toml` section:

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.pytest.ini_options]
testpaths = ["tests"]
```

---

## 13. Advanced Python in Microsoft Fabric
| Concern | Recommendation |
| --- | --- |
| Reusable code | Package it as a wheel, upload to the workspace/environment, import it |
| Secrets | `notebookutils.credentials.getSecret` or Azure Key Vault |
| File operations | `notebookutils.fs` or mounted Lakehouse paths |
| Logging | Python `logging`; capture logs in the notebook output or a Delta log table |
| Configuration | Notebook parameters / Fabric pipeline parameters, not hard-coded paths |
| Testing | Test modules locally; run a smoke test in a Fabric notebook before scheduling |

```python
# Guarded Fabric secret access
try:
    import notebookutils
    token = notebookutils.credentials.getSecret("https://my-key-vault.vault.azure.net/", "api-token")
    print("Secret retrieved:", token is not None)
except Exception as exc:
    print(f"notebookutils is only available in Fabric: {exc}")
```

---

## 🏆 Challenge Exercise: The Performance Tracker
1. **Create a decorator** called `logger` that prints "Starting..." before a function runs and "Finished..." after. Use `functools.wraps`.
2. **Use a list comprehension** to generate all numbers between 1 and 1000 divisible by both 3 and 5.
3. **Combine them:** apply `@logger` to a function that performs the comprehension.
4. **Profile** the function with `cProfile` and identify the slowest line.
5. **Vectorize** the same calculation with NumPy and compare timings.
6. **Test** the helper with `pytest`, including an empty-input case.
7. **Comparison:** how would you implement a "logger" in R? (Likely a wrapper function using `on.exit()`.)

---

<!-- footer-nav:start -->
[⬅️ Previous: Deep learning with PyTorch](../07_ml_deep_learning/03_pytorch_neural_networks.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Databases & SQL endpoints ➡️](02_databases.md)
<!-- footer-nav:end -->
