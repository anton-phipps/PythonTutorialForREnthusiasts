# Lesson 07: Date & Time Manipulation — The lubridate Equivalent

<!-- nav:start -->
[🏠 Home](../../README.md) › [📚 Lesson index](../README.md) › [Part 2: DataFrames](../README.md#part-2-dataframes) › **Lesson 07 of 26**

[⬅️ Previous: The Data Wrangling Rosetta Stone](03_rosetta_stone.md) · [Next: Static plots ➡️](../03_visualization/01_static_plots.md)

---
<!-- nav:end -->

## Overview
Dates and times are where R and Python differ most in *ergonomics*. R's `lubridate` made date work pleasant; Python splits the job across:

- **pandas** — `.dt` accessor, time zones, resampling.
- **Polars** — `.dt` namespace, expressions, dynamic grouping.
- **PyArrow** — timestamp types and vectorized temporal functions.
- **Python standard library** — `datetime`, `date`, `timedelta`, `zoneinfo`.

The concepts are the same. The syntax and the missing-value behavior are not.

---

## 1. The three temporal types
| Concept | R | Python / Arrow |
| --- | --- | --- |
| Instant in time | `POSIXct` | `datetime` / `timestamp` |
| Calendar date | `Date` | `date` / `date32` |
| Duration | `difftime` | `timedelta` / `duration` |
| Time zone | `tzone` attribute | `tzinfo` / `timestamp[us, tz]` |
| Missing | `NA` | `NaT` (pandas) / `null` (Polars/Arrow) |

**Rule for analytics:** store timestamps in **UTC**, convert to a local time zone only for presentation. This avoids daylight-saving bugs and makes comparisons valid across regions.

---

## 2. Setup
```python
import pandas as pd
import polars as pl
import pyarrow as pa
import pyarrow.compute as pc

raw = {
    "event": ["launch", "review", "release"],
    "date_string": ["2024-01-01", "2024-02-15", "2024-03-20"],
    "value": [10, 20, 30],
}

df = pd.DataFrame(raw)
df_pl = pl.DataFrame(raw)
tbl = pa.table(raw)
```

---

## 3. Parsing strings into dates
### pandas
```python
df["date"] = pd.to_datetime(df["date_string"])
print(df.dtypes)
print(df["date"])

# Explicit format is faster and safer
df["date_explicit"] = pd.to_datetime(df["date_string"], format="%Y-%m-%d")

# Bad values become NaT instead of raising
df["date_lenient"] = pd.to_datetime(
    ["2024-01-01", "not-a-date", None],
    format="%Y-%m-%d",
    errors="coerce",
)
print(df["date_lenient"])
```

### Polars
```python
df_pl = df_pl.with_columns(
    date=pl.col("date_string").str.to_datetime("%Y-%m-%d", strict=False)
)
print(df_pl.schema)
print(df_pl)

# For a calendar date rather than a datetime
df_pl = df_pl.with_columns(
    date_only=pl.col("date_string").str.strptime(pl.Date, "%Y-%m-%d", strict=False)
)
```

### PyArrow
```python
dates = pc.strptime(tbl["date_string"], format="%Y-%m-%d", unit="ms")
tbl = tbl.append_column("date", dates)
print(tbl.schema)
print(tbl.select(["event", "date"]))
```

### R → Python parsing map
| R (lubridate) | pandas | Polars | PyArrow |
| --- | --- | --- | --- |
| `ymd("2024-01-31")` | `pd.to_datetime(..., format="%Y-%m-%d")` | `str.to_datetime("%Y-%m-%d")` | `pc.strptime(..., format="%Y-%m-%d", unit="ms")` |
| `mdy("01/31/2024")` | `format="%m/%d/%Y"` | `str.to_datetime("%m/%d/%Y")` | `pc.strptime(format="%m/%d/%Y")` |
| `dmy("31/01/2024")` | `format="%d/%m/%Y"` | `str.to_datetime("%d/%m/%Y")` | `pc.strptime(format="%d/%m/%Y")` |
| `parse_date_time(x, orders=...)` | `pd.to_datetime(..., format="mixed")` | multiple `str.to_datetime` attempts | pre-clean strings |

---

## 4. Extracting components
### pandas (`.dt`)
```python
df = df.assign(
    year=df["date"].dt.year,
    month=df["date"].dt.month,
    day=df["date"].dt.day,
    day_name=df["date"].dt.day_name(),
    day_of_week=df["date"].dt.dayofweek,   # Monday=0
    quarter=df["date"].dt.quarter,
    week=df["date"].dt.isocalendar().week,
)
print(df[["date", "year", "month", "day_name", "quarter", "week"]])
```

### Polars (`.dt`)
```python
df_pl = df_pl.with_columns(
    year=pl.col("date").dt.year(),
    month=pl.col("date").dt.month(),
    day=pl.col("date").dt.day(),
    day_name=pl.col("date").dt.strftime("%A"),
    day_of_week=pl.col("date").dt.weekday(),  # Monday=1
    quarter=pl.col("date").dt.quarter(),
    week=pl.col("date").dt.week(),
)
print(df_pl)
```

### PyArrow (`pc`)
```python
tbl = tbl.append_column("year", pc.year(tbl["date"]))
tbl = tbl.append_column("month", pc.month(tbl["date"]))
tbl = tbl.append_column("day", pc.day(tbl["date"]))
tbl = tbl.append_column("day_name", pc.strftime(tbl["date"], format="%A"))
print(tbl.select(["event", "date", "year", "month", "day_name"]))
```

### R → Python component map
| R | pandas | Polars | PyArrow |
| --- | --- | --- | --- |
| `year(x)` | `.dt.year` | `.dt.year()` | `pc.year` |
| `month(x)` | `.dt.month` | `.dt.month()` | `pc.month` |
| `day(x)` | `.dt.day` | `.dt.day()` | `pc.day` |
| `wday(x, label=TRUE)` | `.dt.day_name()` | `.dt.strftime("%A")` | `pc.strftime("%A")` |
| `week(x)` | `.dt.isocalendar().week` | `.dt.week()` | `pc.iso_week` (depending on version) |
| `quarter(x)` | `.dt.quarter` | `.dt.quarter()` | `pc.quarter` |
| `floor_date(x, "month")` | `.dt.to_period("M")` / `.dt.floor("MS")` | `.dt.truncate("1mo")` | `pc.floor_temporal(unit="month")` |

---

## 5. Date arithmetic
### pandas
```python
df = df.assign(
    next_week=df["date"] + pd.Timedelta(days=7),
    next_month=df["date"] + pd.DateOffset(months=1),
    days_since=pd.Timestamp("2024-04-01") - df["date"],
)
print(df[["date", "next_week", "next_month", "days_since"]])
```

### Polars
```python
df_pl = df_pl.with_columns(
    next_week=pl.col("date") + pl.duration(days=7),
    next_month=pl.col("date").dt.offset_by("1mo"),
    days_since=(pl.date(2024, 4, 1) - pl.col("date")).dt.total_days(),
)
print(df_pl)
```

### PyArrow
```python
one_week = pa.scalar(7 * 24 * 60 * 60, type=pa.duration("s"))
tbl = tbl.append_column("next_week", pc.add(tbl["date"], one_week))
tbl = tbl.append_column("month_start", pc.floor_temporal(tbl["date"], unit="month"))
print(tbl.select(["event", "date", "next_week", "month_start"]))
```

**R map:** `days(7)`, `months(1)`, `years(1)` become `pd.Timedelta`, `pd.DateOffset`, `pl.duration`, or Arrow `duration` units.

---

## 6. Time zones
### The mental model
- A **naive** timestamp has no time zone. It is a wall-clock reading, not a unique instant.
- An **aware** timestamp has a `tzinfo` (or an Arrow timestamp type with a time zone). It represents a unique instant.
- **Localize** converts naive → aware.
- **Convert** changes the display time zone of an aware timestamp.

### pandas
```python
naive = pd.Series(pd.to_datetime(["2024-01-15 09:00", "2024-07-15 09:00"]))

utc = naive.dt.tz_localize("UTC")
ny = utc.dt.tz_convert("America/New_York")

print(utc)
print(ny)
print(ny.dt.tz)
```

### DST edge cases
Some local times do not exist (spring forward) or occur twice (fall back). Be explicit:

```python
ambiguous = pd.Series(pd.to_datetime(["2024-11-03 01:30", "2024-11-03 01:30"]))
print(
    ambiguous.dt.tz_localize(
        "America/New_York",
        ambiguous="NaT",          # or "raise", "infer", or a boolean array
        nonexistent="shift_forward",
    )
)
```

### Polars
```python
df_pl = df_pl.with_columns(
    date_utc=pl.col("date").dt.replace_time_zone("UTC"),
    date_ny=pl.col("date").dt.replace_time_zone("UTC").dt.convert_time_zone("America/New_York"),
)
print(df_pl.select(["date", "date_utc", "date_ny"]))
```

### R map
| R (lubridate) | pandas | Polars |
| --- | --- | --- |
| `ymd_hms(x, tz = "UTC")` | `pd.to_datetime(x, utc=True)` | `str.to_datetime(...).dt.replace_time_zone("UTC")` |
| `with_tz(x, "America/New_York")` | `.dt.tz_convert(...)` | `.dt.convert_time_zone(...)` |
| `force_tz(x, "America/New_York")` | `.dt.tz_localize(..., ambiguous=...)` | `.dt.replace_time_zone(...)` |

**Warning:** `tz_localize` on a Series that already has a time zone raises an error. Use `tz_convert` for aware timestamps.

---

## 7. Resampling and time-based grouping
### pandas
```python
daily = pd.DataFrame({
    "date": pd.date_range("2024-01-01", periods=60, freq="D"),
    "value": range(60),
})

monthly = (
    daily
    .set_index("date")
    .resample("MS")       # month start
    .agg(total=("value", "sum"), mean=("value", "mean"))
    .reset_index()
)
print(monthly)

# Rolling window
daily = daily.assign(rolling_7=daily["value"].rolling(7).mean())
print(daily.tail())
```

### Polars
```python
daily_pl = pl.DataFrame({
    "date": pl.date_range(pl.date(2024, 1, 1), pl.date(2024, 2, 29), interval="1d", eager=True),
    "value": list(range(60)),
})

monthly_pl = (
    daily_pl
    .group_by_dynamic("date", every="1mo")
    .agg(total=pl.col("value").sum(), mean=pl.col("value").mean())
)
print(monthly_pl)

# Rolling window
print(daily_pl.rolling("date", period="7d").agg(pl.col("value").mean()).tail())
```

**R map:** `floor_date(x, "month") %>% group_by() %>% summarise()` ≈ pandas `resample("MS")` ≈ Polars `group_by_dynamic("date", every="1mo")`.

---

## 8. Durations and differences
### pandas
```python
start = pd.to_datetime(["2024-01-01 09:00", "2024-01-02 10:30"])
end = pd.to_datetime(["2024-01-01 17:00", "2024-01-03 09:00"])

duration = end - start
print(duration)
print(duration.total_seconds() / 3600)  # hours
```

### Polars
```python
times = pl.DataFrame({
    "start": ["2024-01-01 09:00", "2024-01-02 10:30"],
    "end": ["2024-01-01 17:00", "2024-01-03 09:00"],
}).with_columns(
    pl.col("start").str.to_datetime("%Y-%m-%d %H:%M"),
    pl.col("end").str.to_datetime("%Y-%m-%d %H:%M"),
)

print(
    times.with_columns(
        duration=pl.col("end") - pl.col("start"),
        hours=(pl.col("end") - pl.col("start")).dt.total_hours(),
    )
)
```

### PyArrow
```python
start = pc.strptime(pa.array(["2024-01-01 09:00"]), format="%Y-%m-%d %H:%M", unit="ms")
end = pc.strptime(pa.array(["2024-01-01 17:00"]), format="%Y-%m-%d %H:%M", unit="ms")
print(pc.subtract(end, start))
```

---

## 9. Formatting for display and export
```python
# pandas
df["label"] = df["date"].dt.strftime("%Y-%m-%d")
df["month_label"] = df["date"].dt.strftime("%b %Y")

# Polars
df_pl = df_pl.with_columns(
    label=pl.col("date").dt.strftime("%Y-%m-%d"),
    month_label=pl.col("date").dt.strftime("%b %Y"),
)

# PyArrow
tbl = tbl.append_column("label", pc.strftime(tbl["date"], format="%Y-%m-%d"))
```

Use ISO 8601 (`YYYY-MM-DD`, `YYYY-MM-DDTHH:MM:SSZ`) for storage and interchange. Use localized formats only in the final presentation layer.

---

## 10. Common pitfalls
| Pitfall | Symptom | Fix |
| --- | --- | --- |
| Mixing naive and aware timestamps | `TypeError` / wrong comparisons | Localize or convert explicitly |
| `tz_localize` on aware data | Error | Use `tz_convert` |
| DST spring-forward time | `NonExistentTimeError` | `nonexistent="shift_forward"` or choose a valid time |
| DST fall-back time | Ambiguous time | `ambiguous="NaT"` or provide a boolean array |
| Parsing day-first vs month-first | Wrong dates | Pass an explicit `format` |
| Treating a date as a datetime | Off-by-one/time zone drift | Use `date` types (`pl.Date`, `pc.cast(..., pa.date32())`) |
| Comparing timestamps with different units | Precision loss | Cast to a common unit (`ms`/`us`) |
| Storing local time as if it were UTC | Reports shift by an hour | Store UTC, convert at display time |

---

## 11. Dates in Microsoft Fabric and Power BI
| Concern | Recommendation |
| --- | --- |
| Storage in OneLake/Delta | Store UTC timestamps; keep a separate local-time column if the business needs it |
| Delta/Arrow types | `timestamp[us, tz=UTC]` is portable; avoid mixing precision units |
| Power BI relationships | Build a dedicated Date table with one row per day |
| Time intelligence (DAX) | Use the Date table, not ad-hoc `YEAR()`/`MONTH()` columns on the fact table |
| Refresh boundaries | Be explicit about the reporting time zone (for example, "US Eastern") |
| Python visuals | Format dates in Python before rendering; Power BI does not re-parse your plot |

```python
# A portable, UTC-first preprocessing pattern
import pandas as pd

events = pd.DataFrame({
    "event_id": [1, 2],
    "occurred_at": ["2024-01-15T14:00:00Z", "2024-01-16T03:30:00Z"],
})

events["occurred_at"] = pd.to_datetime(events["occurred_at"], utc=True)
events["report_date_et"] = events["occurred_at"].dt.tz_convert("America/New_York").dt.date
print(events)
```

---

## 🏆 Challenge Exercise: The Timesheet Analyzer
1. **Data:** Create a small dataset with `start_time` and `end_time` strings for at least five shifts.
2. **Conversion:** Parse both columns to datetime objects.
3. **Calculation:** Create a `duration_hours` column.
4. **Extraction:** Create `weekday`, `week`, and `month` columns.
5. **Aggregation:** Compute total hours per employee per week.
6. **Time zone:** Store the timestamps in UTC, then display them in `America/New_York`.
7. **Bonus:** Implement the workflow in **pandas**, **Polars**, and **PyArrow**. Which syntax felt most "lubridate-like"?

---

<!-- footer-nav:start -->
[⬅️ Previous: The Data Wrangling Rosetta Stone](03_rosetta_stone.md) | [🏠 Home](../../README.md) | [📚 Lesson index](../README.md) | [Next: Static plots ➡️](../03_visualization/01_static_plots.md)
<!-- footer-nav:end -->
