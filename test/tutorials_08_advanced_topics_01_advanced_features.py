"""Auto-generated from tutorials/08_advanced_topics/01_advanced_features.md. Do not edit by hand."""

# Source: tutorials/08_advanced_topics/01_advanced_features.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 32
    (32, 'def calculate_growth(initial: float, final: float) -> float:\n    """Calculate the percentage growth between two values.\n\n    Args:\n        initial: The starting value. Must be non-zero.\n        final: The ending value.\n\n    Returns:\n        The growth as a decimal (0.10 means 10%).\n\n    Raises:\n        ValueError: If ``initial`` is zero.\n    """\n    if initial == 0:\n        raise ValueError("initial must be non-zero")\n    return (final - initial) / initial\n\nprint(calculate_growth(100, 110))'),
    # Block at source line 59
    (59, 'from typing import Iterable\n\ndef mean(values: Iterable[float]) -> float:\n    values = list(values)\n    if not values:\n        raise ValueError("mean() requires at least one value")\n    return sum(values) / len(values)\n\nprint(mean([1, 2, 3]))'),
    # Block at source line 78
    (78, 'from dataclasses import dataclass, field\n\n@dataclass(frozen=True)\nclass Experiment:\n    name: str\n    accuracy: float\n    tags: tuple[str, ...] = field(default_factory=tuple)\n\nexp = Experiment(name="baseline", accuracy=0.91, tags=("linear", "diabetes"))\nprint(exp)\n\n# Frozen means immutable: this raises an error.\ntry:\n    exp.accuracy = 0.95\nexcept Exception as exc:\n    print(type(exc).__name__, exc)'),
    # Block at source line 100
    (100, '@dataclass\nclass Thresholds:\n    low: float\n    high: float\n\n    def __post_init__(self):\n        if self.low >= self.high:\n            raise ValueError("low must be less than high")\n\nprint(Thresholds(0.2, 0.8))'),
    # Block at source line 118
    (118, 'from pathlib import Path\nimport tempfile\n\nroot = Path(tempfile.mkdtemp())\ndata_dir = root / "data"\ndata_dir.mkdir(parents=True, exist_ok=True)\n\nfile_path = data_dir / "cars.csv"\nfile_path.write_text("model,mpg\\nmazda,21\\n", encoding="utf-8")\n\nprint(file_path)\nprint(file_path.exists())\nprint(file_path.suffix)\nprint(file_path.stem)\nprint(file_path.parent)\n\nfor path in data_dir.glob("*.csv"):\n    print("Found:", path.name)'),
    # Block at source line 140
    (140, 'PROJECT_ROOT = Path.cwd()\nDATA_DIR = PROJECT_ROOT / "data"\nARTIFACT_DIR = PROJECT_ROOT / "artifacts"\nARTIFACT_DIR.mkdir(exist_ok=True)'),
    # Block at source line 149
    (149, '# Walk upward until a marker file is found\ndef find_project_root(start: Path, marker: str = "pyproject.toml") -> Path:\n    current = start.resolve()\n    for parent in [current, *current.parents]:\n        if (parent / marker).exists():\n            return parent\n    raise FileNotFoundError(f"Could not find {marker} above {start}")\n\nprint(find_project_root(Path.cwd()))'),
    # Block at source line 166
    (166, 'from contextlib import contextmanager\n\n@contextmanager\ndef timed(label: str):\n    import time\n    start = time.perf_counter()\n    try:\n        yield\n    finally:\n        elapsed = time.perf_counter() - start\n        print(f"{label}: {elapsed:.4f}s")\n\nwith timed("sum"):\n    total = sum(range(1_000_000))'),
    # Block at source line 186
    (186, 'class OpenFile:\n    def __init__(self, path, mode):\n        self.path = path\n        self.mode = mode\n        self.handle = None\n\n    def __enter__(self):\n        self.handle = open(self.path, self.mode, encoding="utf-8")\n        return self.handle\n\n    def __exit__(self, exc_type, exc, traceback):\n        if self.handle:\n            self.handle.close()\n        return False   # do not suppress exceptions\n\nwith OpenFile(file_path, "r") as handle:\n    print(handle.read())'),
    # Block at source line 213
    (213, 'def read_lines(path):\n    with open(path, encoding="utf-8") as handle:\n        for line in handle:\n            yield line.rstrip("\\n")\n\nfor line in read_lines(file_path):\n    print(line)'),
    # Block at source line 224
    (224, 'def batched(iterable, size):\n    batch = []\n    for item in iterable:\n        batch.append(item)\n        if len(batch) == size:\n            yield batch\n            batch = []\n    if batch:\n        yield batch\n\nfor batch in batched(range(10), 3):\n    print(batch)'),
    # Block at source line 246
    (246, 'import functools\nimport time\n\ndef timer(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        start = time.perf_counter()\n        result = func(*args, **kwargs)\n        elapsed = time.perf_counter() - start\n        print(f"{func.__name__} took {elapsed:.4f}s")\n        return result\n    return wrapper\n\n@timer\ndef analyze():\n    time.sleep(0.05)\n    return "done"\n\nprint(analyze())\nprint(analyze.__name__)   # "analyze" because of functools.wraps'),
    # Block at source line 270
    (270, 'def retry(times=3, delay=0.1):\n    def decorator(func):\n        @functools.wraps(func)\n        def wrapper(*args, **kwargs):\n            last_error = None\n            for attempt in range(1, times + 1):\n                try:\n                    return func(*args, **kwargs)\n                except Exception as exc:\n                    last_error = exc\n                    time.sleep(delay)\n            raise last_error\n        return wrapper\n    return decorator\n\n@retry(times=2, delay=0.01)\ndef flaky():\n    raise ConnectionError("temporary failure")\n\ntry:\n    flaky()\nexcept ConnectionError as exc:\n    print("Failed after retries:", exc)'),
    # Block at source line 303
    (303, 'def safe_divide(a, b):\n    try:\n        result = a / b\n    except ZeroDivisionError:\n        print("Cannot divide by zero")\n        return None\n    except TypeError as exc:\n        print(f"Invalid types: {exc}")\n        return None\n    else:\n        print("Division succeeded")\n        return result\n    finally:\n        print("This always runs")\n\nprint(safe_divide(10, 2))\nprint(safe_divide(10, 0))'),
    # Block at source line 326
    (326, '# BAD: hides the real problem\ntry:\n    value = int("not a number")\nexcept Exception:\n    value = 0\n\n# GOOD: handle the specific error\ntry:\n    value = int("not a number")\nexcept ValueError as exc:\n    print(f"Invalid integer: {exc}")\n    value = None'),
    # Block at source line 342
    (342, 'class DataValidationError(ValueError):\n    pass\n\ndef validate_positive(value):\n    if value <= 0:\n        raise DataValidationError(f"expected a positive value, got {value}")\n    return value\n\ntry:\n    validate_positive(-1)\nexcept DataValidationError as exc:\n    print(exc)'),
    # Block at source line 362
    (362, 'import logging\n\nlogger = logging.getLogger("research")\nlogger.setLevel(logging.INFO)\n\nif not logger.handlers:\n    handler = logging.StreamHandler()\n    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))\n    logger.addHandler(handler)\n\nlogger.info("Starting analysis")\nlogger.warning("Missing values detected")\nlogger.error("This is an error message")'),
    # Block at source line 392
    (392, 'import time\n\ndef slow_sum(n):\n    total = 0\n    for i in range(n):\n        total += i\n    return total\n\nstart = time.perf_counter()\nslow_sum(1_000_000)\nprint(f"loop: {time.perf_counter() - start:.4f}s")\n\nstart = time.perf_counter()\nsum(range(1_000_000))\nprint(f"built-in: {time.perf_counter() - start:.4f}s")'),
    # Block at source line 411
    (411, 'import cProfile\nimport pstats\nimport io\n\nprofiler = cProfile.Profile()\nprofiler.enable()\nslow_sum(200_000)\nprofiler.disable()\n\nstream = io.StringIO()\nstats = pstats.Stats(profiler, stream=stream).sort_stats("cumulative")\nstats.print_stats(5)\nprint(stream.getvalue())'),
    # Block at source line 428
    (428, 'import numpy as np\nimport pandas as pd\n\nn = 100_000\npdf = pd.DataFrame({"a": np.arange(n), "b": np.arange(n)})\n\nstart = time.perf_counter()\npdf["c"] = pdf["a"] + pdf["b"]\nprint(f"vectorized: {time.perf_counter() - start:.5f}s")\n\nstart = time.perf_counter()\npdf["d"] = [a + b for a, b in zip(pdf["a"], pdf["b"])]\nprint(f"loop:       {time.perf_counter() - start:.5f}s")'),
    # Block at source line 465
    (465, '# src/research/cleaning.py\ndef standardize_columns(name: str) -> str:\n    return name.strip().lower().replace(" ", "_")'),
    # Block at source line 486
    (486, 'import os\n\napi_url = os.getenv("API_URL", "https://api.example.com")\napi_token = os.getenv("API_TOKEN")\n\nif api_token is None:\n    print("API_TOKEN is not set; running in offline mode.")\nelse:\n    print("API_TOKEN is set (do not print its value).")'),
    # Block at source line 556
    (556, '# Guarded Fabric secret access\ntry:\n    import notebookutils\n    token = notebookutils.credentials.getSecret("https://my-key-vault.vault.azure.net/", "api-token")\n    print("Secret retrieved:", token is not None)\nexcept Exception as exc:\n    print(f"notebookutils is only available in Fabric: {exc}")'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
