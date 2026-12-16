"""Auto-generated from tutorials/01_foundations/01_introduction.md. Do not edit by hand."""

# Source: tutorials/01_foundations/01_introduction.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 16
    (16, '# Python scalars\nx = 10          # int\ny = 10.0        # float\nname = "Alice"  # str\nflag = True     # bool'),
    # Block at source line 36
    (36, 'print(1 + 1)             # 2\nprint(10 / 3)            # 3.333...\nprint(10 // 3)           # 3 (floor division)\nprint(10 % 3)            # 1 (modulo)\nprint(2 ** 10)           # 1024\nprint("a" + "b")         # "ab" (concatenation)\nprint([1, 2] + [3])      # [1, 2, 3] (concatenation, NOT element-wise addition)'),
    # Block at source line 56
    (56, 'import math\nimport numpy as np\nimport pandas as pd\n\nprint(None is None)          # True\nprint(math.isnan(np.nan))    # True\nprint(np.nan == np.nan)      # False! NaN is not equal to itself.\nprint(pd.isna(np.nan))       # True\nprint(pd.isna(None))         # True\nprint(pd.isna(pd.NA))        # True'),
    # Block at source line 84
    (84, '# R: my_list <- list(1, "apple", TRUE)\nmy_list = [1, "apple", True]\n\n# Python is 0-based; R is 1-based.\nprint(my_list[0])    # 1\nprint(my_list[-1])   # True (last element)\n\nmy_list.append("pear")\nprint(my_list)'),
    # Block at source line 97
    (97, '# Useful for values that belong together and should not change\npoint = (40.7128, -74.0060)\nlat, lon = point       # tuple unpacking\nprint(f"Latitude {lat}, longitude {lon}")'),
    # Block at source line 105
    (105, '# R: my_dict <- list(name = "Alice", age = 30)\nmy_dict = {"name": "Alice", "age": 30}\n\nprint(my_dict["name"])       # "Alice"\nprint(my_dict.get("city", "unknown"))  # safe lookup with a default\n\nmy_dict["city"] = "Boston"\nfor key, value in my_dict.items():\n    print(f"{key}: {value}")'),
    # Block at source line 118
    (118, '# R: unique(c("a", "b", "a"))\nletters = {"a", "b", "a"}\nprint(letters)               # {\'a\', \'b\'} (order is not guaranteed)\n\nprint("a" in letters)        # True\nprint({"a", "b"} & {"b", "c"})  # intersection: {\'b\'}'),
    # Block at source line 130
    (130, '# R: lapply(1:5, function(x) x^2)\nsquares = [x ** 2 for x in range(1, 6)]\nprint(squares)  # [1, 4, 9, 16, 25]\n\n# With a condition (like filter + map)\neven_squares = [x ** 2 for x in range(1, 11) if x % 2 == 0]\nprint(even_squares)'),
    # Block at source line 147
    (147, 'values = [10, 20, 30, 40, 50]\n\nprint(values[0])       # 10\nprint(values[1:3])     # [20, 30]  (index 1 and 2; index 3 is excluded)\nprint(values[:2])      # [10, 20]\nprint(values[2:])      # [30, 40, 50]\nprint(values[::2])     # [10, 30, 50] (step)\nprint(values[::-1])    # [50, 40, 30, 20, 10] (reverse)'),
    # Block at source line 175
    (175, 'text = "  Research Analysis  "\n\n# R: trimws(text)\nprint(text.strip())          # "Research Analysis"\n\n# R: toupper(text)\nprint(text.upper())          # "  RESEARCH ANALYSIS  "\n\n# R: paste("A", "B", "C", sep = "-")\nprint("-".join(["A", "B", "C"]))  # "A-B-C"\n\n# R: sprintf("Project lead: %s", name)\nname = "Alice"\nprint(f"Project lead: {name}")\n\n# Splitting and replacing\nprint("a,b,c".split(","))             # [\'a\', \'b\', \'c\']\nprint("2024-01-15".replace("-", "/"))  # "2024/01/15"'),
    # Block at source line 203
    (203, 'temperature = 18\n\nif temperature >= 25:\n    print("Warm")\nelif temperature >= 15:\n    print("Mild")\nelse:\n    print("Cold")\n\nfor i in range(3):\n    print(i)          # 0, 1, 2\n\n# R: while (x < 3) { ... }\nx = 0\nwhile x < 3:\n    x += 1\nprint(x)              # 3'),
    # Block at source line 238
    (238, 'def calculate_total(price, tax=0.05):\n    """Calculate the total price including tax."""\n    return price * (1 + tax)\n\nprint(calculate_total(100))\nprint(calculate_total(100, tax=0.08))\nprint(calculate_total(price=100, tax=0.08))'),
    # Block at source line 249
    (249, 'def describe_record(name, age, city="unknown"):\n    return f"{name} ({age}) from {city}"\n\n# Positional\nprint(describe_record("Alice", 30))\n\n# Keyword (clearer, and order does not matter)\nprint(describe_record(age=30, name="Alice", city="Boston"))'),
    # Block at source line 261
    (261, '# BAD: the default list is created once and shared across calls.\ndef add_item_bad(item, bucket=[]):\n    bucket.append(item)\n    return bucket\n\nprint(add_item_bad("a"))  # [\'a\']\nprint(add_item_bad("b"))  # [\'a\', \'b\']  <-- surprising!\n\n# GOOD: use None as the sentinel.\ndef add_item_good(item, bucket=None):\n    if bucket is None:\n        bucket = []\n    bucket.append(item)\n    return bucket\n\nprint(add_item_good("a"))  # [\'a\']\nprint(add_item_good("b"))  # [\'b\']'),
    # Block at source line 282
    (282, 'def summary_stats(values):\n    return sum(values), len(values), sum(values) / len(values)\n\ntotal, count, average = summary_stats([10, 20, 30, 40])\nprint(total, count, average)  # 100 4 25.0'),
    # Block at source line 291
    (291, 'def mean_of(*values):\n    return sum(values) / len(values)\n\nprint(mean_of(1, 2, 3, 4))'),
    # Block at source line 303
    (303, 'class ResearchProject:\n    def __init__(self, title, status="Started"):\n        self.title = title\n        self.status = status\n\n    def update_status(self, new_status):\n        self.status = new_status\n\n    def __repr__(self):\n        return f"ResearchProject(title={self.title!r}, status={self.status!r})"\n\nproject = ResearchProject("Climate Study")\nproject.update_status("Data Collected")\nprint(project)'),
    # Block at source line 322
    (322, 'from dataclasses import dataclass\n\n@dataclass\nclass Project:\n    title: str\n    status: str = "Started"\n\nprint(Project("Climate Study"))'),
    # Block at source line 338
    (338, '# Import the whole module\nimport math\nprint(math.sqrt(16))\n\n# Import with a standard alias\nimport numpy as np\nprint(np.array([1, 2, 3]))\n\n# Import specific names\nfrom pathlib import Path\nprint(Path("data") / "raw" / "survey.csv")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
