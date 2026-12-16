# Lesson 01: Python Language Overview for R Users

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 1: Foundations](../README.md#part-1-foundations) › **Lesson 01 of 26**

[⬅️ Previous: Environment & package management](00_environment.md) · [Next: Jupyter, VS Code & Fabric notebooks ➡️](02_jupyter.md)

---
<!-- nav:end -->

## 1. The mental shift: vectors vs. objects
In R, almost everything is a vector, and operations are vectorized by default. Python has distinct scalar types, and vectorized operations come from libraries such as NumPy, pandas, Polars, and PyArrow.

This distinction is the single biggest adjustment for R users:

```python
# Python scalars
x = 10          # int
y = 10.0        # float
name = "Alice"  # str
flag = True     # bool
```

A Python `list` is **not** a vector. `[1, 2, 3] + [4]` concatenates lists; it does not add element-wise. Use NumPy/pandas/Polars when you want R-style vectorized math.

### Basic types comparison

| Feature | R | Python | Why it matters |
| --- | --- | --- | --- |
| Numeric | `numeric`, `integer` | `int`, `float` | Python distinguishes whole numbers and decimals more strictly. |
| Text | `character` | `str` | Strings are objects with methods: `"hello".upper()`. |
| Logic | `TRUE`, `FALSE` | `True`, `False` | Capitalization matters. `TRUE` raises `NameError`. |
| Missing | `NA`, `NULL` | `None`, `float("nan")`, `pd.NA` | There is no single `NA`; the right choice depends on the data type. |
| Nothing | `NULL` | `None` | `None` is a singleton object meaning "no value." |

```python
print(1 + 1)             # 2
print(10 / 3)            # 3.333...
print(10 // 3)           # 3 (floor division)
print(10 % 3)            # 1 (modulo)
print(2 ** 10)           # 1024
print("a" + "b")         # "ab" (concatenation)
print([1, 2] + [3])      # [1, 2, 3] (concatenation, NOT element-wise addition)
```

---

## 2. Missing values: `None`, `NaN`, and `pd.NA`
This is a common source of bugs.

- `None` is Python's general "null" (similar to R `NULL`).
- `float("nan")` / `np.nan` is a floating-point "Not a Number" (similar to `NA_real_`).
- `pd.NA` is pandas' missing-value sentinel for nullable dtypes.
- `pd.NaT` is missing datetime.

```python
import math
import numpy as np
import pandas as pd

print(None is None)          # True
print(math.isnan(np.nan))    # True
print(np.nan == np.nan)      # False! NaN is not equal to itself.
print(pd.isna(np.nan))       # True
print(pd.isna(None))         # True
print(pd.isna(pd.NA))        # True
```

**Gotcha:** `bool(np.nan)` is `True`, so never use `if x:` to test for missingness. Use `pd.isna(x)` (or `x is None` when you specifically mean `None`).

---

## 3. Collections: lists, tuples, dictionaries, and sets
R users mostly use `list()` and `c()`. Python has four core collections.

| Python | R analogue | Ordered? | Mutable? | Typical use |
| --- | --- | --- | --- | --- |
| `list` | `list()` (unnamed) | Yes | Yes | A sequence of values |
| `tuple` | `c()` (fixed) | Yes | No | A fixed record / return value |
| `dict` | named `list()` | Yes (insertion order) | Yes | Key-value lookup |
| `set` | `unique()` on a vector | No | Yes | Membership and deduplication |

### Lists (ordered, mutable)
```python
# R: my_list <- list(1, "apple", TRUE)
my_list = [1, "apple", True]

# Python is 0-based; R is 1-based.
print(my_list[0])    # 1
print(my_list[-1])   # True (last element)

my_list.append("pear")
print(my_list)
```

### Tuples (ordered, immutable)
```python
# Useful for values that belong together and should not change
point = (40.7128, -74.0060)
lat, lon = point       # tuple unpacking
print(f"Latitude {lat}, longitude {lon}")
```

### Dictionaries (key-value)
```python
# R: my_dict <- list(name = "Alice", age = 30)
my_dict = {"name": "Alice", "age": 30}

print(my_dict["name"])       # "Alice"
print(my_dict.get("city", "unknown"))  # safe lookup with a default

my_dict["city"] = "Boston"
for key, value in my_dict.items():
    print(f"{key}: {value}")
```

### Sets (unordered, unique)
```python
# R: unique(c("a", "b", "a"))
letters = {"a", "b", "a"}
print(letters)               # {'a', 'b'} (order is not guaranteed)

print("a" in letters)        # True
print({"a", "b"} & {"b", "c"})  # intersection: {'b'}
```

### Iteration: list comprehensions (the `lapply` equivalent)
R users love `lapply` and `purrr::map`. The idiomatic Python equivalent is a **list comprehension**.

```python
# R: lapply(1:5, function(x) x^2)
squares = [x ** 2 for x in range(1, 6)]
print(squares)  # [1, 4, 9, 16, 25]

# With a condition (like filter + map)
even_squares = [x ** 2 for x in range(1, 11) if x % 2 == 0]
print(even_squares)
```

**Performance note:** for data analysis, prefer vectorized DataFrame expressions over Python loops and comprehensions. Use comprehensions for small in-memory sequences and list-producing logic.

---

## 4. Indexing and slicing
Python slices are **start-inclusive, end-exclusive**. R slices are inclusive on both ends.

```python
values = [10, 20, 30, 40, 50]

print(values[0])       # 10
print(values[1:3])     # [20, 30]  (index 1 and 2; index 3 is excluded)
print(values[:2])      # [10, 20]
print(values[2:])      # [30, 40, 50]
print(values[::2])     # [10, 30, 50] (step)
print(values[::-1])    # [50, 40, 30, 20, 10] (reverse)
```

This is exactly the behavior you will use with `.iloc` in pandas and with Polars slices.

---

## 5. Operators and strings
### Math operations
| Operation | R | Python |
| --- | --- | --- |
| Division | `10 / 3` | `10 / 3` |
| Floor division | `10 %/% 3` | `10 // 3` |
| Modulo | `10 %% 3` | `10 % 3` |
| Power | `10 ^ 2` or `10 ** 2` | `10 ** 2` |
| Integer overflow | 32-bit by default | Arbitrary precision `int` |

### String methods
Strings in Python are objects with built-in methods.

```python
text = "  Research Analysis  "

# R: trimws(text)
print(text.strip())          # "Research Analysis"

# R: toupper(text)
print(text.upper())          # "  RESEARCH ANALYSIS  "

# R: paste("A", "B", "C", sep = "-")
print("-".join(["A", "B", "C"]))  # "A-B-C"

# R: sprintf("Project lead: %s", name)
name = "Alice"
print(f"Project lead: {name}")

# Splitting and replacing
print("a,b,c".split(","))             # ['a', 'b', 'c']
print("2024-01-15".replace("-", "/"))  # "2024/01/15"
```

**Modern formatting:** use f-strings, not `%` formatting or `str.format`, unless you need a very specific format.

---

## 6. Indentation and control flow
Python uses **indentation** (conventionally 4 spaces) instead of curly braces. There are no `{}` blocks for `if`, `for`, or functions.

```python
temperature = 18

if temperature >= 25:
    print("Warm")
elif temperature >= 15:
    print("Mild")
else:
    print("Cold")

for i in range(3):
    print(i)          # 0, 1, 2

# R: while (x < 3) { ... }
x = 0
while x < 3:
    x += 1
print(x)              # 3
```

**Indentation errors are syntax errors.** Configure your editor to insert spaces, not tabs, and use a formatter such as `ruff format` or `black`.

---

## 7. Functions
Functions map closely to R, but with a few Python-specific rules.

**R version:**
```r
calculate_total <- function(price, tax = 0.05) {
  return(price * (1 + tax))
}
```

**Python version:**
```python
def calculate_total(price, tax=0.05):
    """Calculate the total price including tax."""
    return price * (1 + tax)

print(calculate_total(100))
print(calculate_total(100, tax=0.08))
print(calculate_total(price=100, tax=0.08))
```

### Positional and keyword arguments
```python
def describe_record(name, age, city="unknown"):
    return f"{name} ({age}) from {city}"

# Positional
print(describe_record("Alice", 30))

# Keyword (clearer, and order does not matter)
print(describe_record(age=30, name="Alice", city="Boston"))
```

### The mutable default argument trap
```python
# BAD: the default list is created once and shared across calls.
def add_item_bad(item, bucket=[]):
    bucket.append(item)
    return bucket

print(add_item_bad("a"))  # ['a']
print(add_item_bad("b"))  # ['a', 'b']  <-- surprising!

# GOOD: use None as the sentinel.
def add_item_good(item, bucket=None):
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket

print(add_item_good("a"))  # ['a']
print(add_item_good("b"))  # ['b']
```

### Multiple return values
```python
def summary_stats(values):
    return sum(values), len(values), sum(values) / len(values)

total, count, average = summary_stats([10, 20, 30, 40])
print(total, count, average)  # 100 4 25.0
```

### Variadic arguments
```python
def mean_of(*values):
    return sum(values) / len(values)

print(mean_of(1, 2, 3, 4))
```

---

## 8. Classes and objects
R has several OOP systems (S3, S4, R6). Python has one class system. Everything you use—a DataFrame, a plot, a string—is an object belonging to a class.

```python
class ResearchProject:
    def __init__(self, title, status="Started"):
        self.title = title
        self.status = status

    def update_status(self, new_status):
        self.status = new_status

    def __repr__(self):
        return f"ResearchProject(title={self.title!r}, status={self.status!r})"

project = ResearchProject("Climate Study")
project.update_status("Data Collected")
print(project)
```

For simple data containers, prefer a `dataclass` (covered in Lesson 15) over a hand-written class:

```python
from dataclasses import dataclass

@dataclass
class Project:
    title: str
    status: str = "Started"

print(Project("Climate Study"))
```

---

## 9. Modules and imports
R uses `library()`; Python uses `import`.

```python
# Import the whole module
import math
print(math.sqrt(16))

# Import with a standard alias
import numpy as np
print(np.array([1, 2, 3]))

# Import specific names
from pathlib import Path
print(Path("data") / "raw" / "survey.csv")
```

**Never name a file after a package** (for example, `random.py` or `pandas.py`). Python will import your file instead of the package, producing confusing errors.

---

## 🏆 Challenge Exercise: The Analyst's Calculator
1. **Task:** Create a function `get_stats` that takes a list of numbers.
2. **Requirement:** Return a dictionary with three keys: `sum`, `count`, and `average`.
3. **Edge case:** Return `None` for the average when the list is empty.
4. **Comparison:** How would you do this in R using `list(sum = sum(x), ...)`?

**Example input:** `[10, 20, 30, 40]`
**Expected output:** `{'sum': 100, 'count': 4, 'average': 25.0}`

**Bonus:** Rewrite it to return a `dataclass` instead of a dictionary, and add a type hint for the input.

---

<!-- footer-nav:start -->
[⬅️ Previous: Environment & package management](00_environment.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Jupyter, VS Code & Fabric notebooks ➡️](02_jupyter.md)
<!-- footer-nav:end -->
