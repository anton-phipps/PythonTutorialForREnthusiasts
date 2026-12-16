"""Auto-generated from tutorials/02_dataframes/04_datetime.md. Do not edit by hand."""

# Source: tutorials/02_dataframes/04_datetime.md
# Regenerate with: python scripts/extract_tests.py

BLOCKS: list[tuple[int, str]] = [
    # Block at source line 37
    (37, 'import pandas as pd\nimport polars as pl\nimport pyarrow as pa\nimport pyarrow.compute as pc\n\nraw = {\n    "event": ["launch", "review", "release"],\n    "date_string": ["2024-01-01", "2024-02-15", "2024-03-20"],\n    "value": [10, 20, 30],\n}\n\ndf = pd.DataFrame(raw)\ndf_pl = pl.DataFrame(raw)\ntbl = pa.table(raw)'),
    # Block at source line 58
    (58, 'df["date"] = pd.to_datetime(df["date_string"])\nprint(df.dtypes)\nprint(df["date"])\n\n# Explicit format is faster and safer\ndf["date_explicit"] = pd.to_datetime(df["date_string"], format="%Y-%m-%d")\n\n# Bad values become NaT instead of raising\ndf["date_lenient"] = pd.to_datetime(\n    ["2024-01-01", "not-a-date", None],\n    format="%Y-%m-%d",\n    errors="coerce",\n)\nprint(df["date_lenient"])'),
    # Block at source line 76
    (76, 'df_pl = df_pl.with_columns(\n    date=pl.col("date_string").str.to_datetime("%Y-%m-%d", strict=False)\n)\nprint(df_pl.schema)\nprint(df_pl)\n\n# For a calendar date rather than a datetime\ndf_pl = df_pl.with_columns(\n    date_only=pl.col("date_string").str.strptime(pl.Date, "%Y-%m-%d", strict=False)\n)'),
    # Block at source line 90
    (90, 'dates = pc.strptime(tbl["date_string"], format="%Y-%m-%d", unit="ms")\ntbl = tbl.append_column("date", dates)\nprint(tbl.schema)\nprint(tbl.select(["event", "date"]))'),
    # Block at source line 109
    (109, 'df = df.assign(\n    year=df["date"].dt.year,\n    month=df["date"].dt.month,\n    day=df["date"].dt.day,\n    day_name=df["date"].dt.day_name(),\n    day_of_week=df["date"].dt.dayofweek,   # Monday=0\n    quarter=df["date"].dt.quarter,\n    week=df["date"].dt.isocalendar().week,\n)\nprint(df[["date", "year", "month", "day_name", "quarter", "week"]])'),
    # Block at source line 123
    (123, 'df_pl = df_pl.with_columns(\n    year=pl.col("date").dt.year(),\n    month=pl.col("date").dt.month(),\n    day=pl.col("date").dt.day(),\n    day_name=pl.col("date").dt.strftime("%A"),\n    day_of_week=pl.col("date").dt.weekday(),  # Monday=1\n    quarter=pl.col("date").dt.quarter(),\n    week=pl.col("date").dt.week(),\n)\nprint(df_pl)'),
    # Block at source line 137
    (137, 'tbl = tbl.append_column("year", pc.year(tbl["date"]))\ntbl = tbl.append_column("month", pc.month(tbl["date"]))\ntbl = tbl.append_column("day", pc.day(tbl["date"]))\ntbl = tbl.append_column("day_name", pc.strftime(tbl["date"], format="%A"))\nprint(tbl.select(["event", "date", "year", "month", "day_name"]))'),
    # Block at source line 160
    (160, 'df = df.assign(\n    next_week=df["date"] + pd.Timedelta(days=7),\n    next_month=df["date"] + pd.DateOffset(months=1),\n    days_since=pd.Timestamp("2024-04-01") - df["date"],\n)\nprint(df[["date", "next_week", "next_month", "days_since"]])'),
    # Block at source line 170
    (170, 'df_pl = df_pl.with_columns(\n    next_week=pl.col("date") + pl.duration(days=7),\n    next_month=pl.col("date").dt.offset_by("1mo"),\n    days_since=(pl.date(2024, 4, 1) - pl.col("date")).dt.total_days(),\n)\nprint(df_pl)'),
    # Block at source line 180
    (180, 'one_week = pa.scalar(7 * 24 * 60 * 60, type=pa.duration("s"))\ntbl = tbl.append_column("next_week", pc.add(tbl["date"], one_week))\ntbl = tbl.append_column("month_start", pc.floor_temporal(tbl["date"], unit="month"))\nprint(tbl.select(["event", "date", "next_week", "month_start"]))'),
    # Block at source line 199
    (199, 'naive = pd.Series(pd.to_datetime(["2024-01-15 09:00", "2024-07-15 09:00"]))\n\nutc = naive.dt.tz_localize("UTC")\nny = utc.dt.tz_convert("America/New_York")\n\nprint(utc)\nprint(ny)\nprint(ny.dt.tz)'),
    # Block at source line 213
    (213, 'ambiguous = pd.Series(pd.to_datetime(["2024-11-03 01:30", "2024-11-03 01:30"]))\nprint(\n    ambiguous.dt.tz_localize(\n        "America/New_York",\n        ambiguous="NaT",          # or "raise", "infer", or a boolean array\n        nonexistent="shift_forward",\n    )\n)'),
    # Block at source line 225
    (225, 'df_pl = df_pl.with_columns(\n    date_utc=pl.col("date").dt.replace_time_zone("UTC"),\n    date_ny=pl.col("date").dt.replace_time_zone("UTC").dt.convert_time_zone("America/New_York"),\n)\nprint(df_pl.select(["date", "date_utc", "date_ny"]))'),
    # Block at source line 246
    (246, 'daily = pd.DataFrame({\n    "date": pd.date_range("2024-01-01", periods=60, freq="D"),\n    "value": range(60),\n})\n\nmonthly = (\n    daily\n    .set_index("date")\n    .resample("MS")       # month start\n    .agg(total=("value", "sum"), mean=("value", "mean"))\n    .reset_index()\n)\nprint(monthly)\n\n# Rolling window\ndaily = daily.assign(rolling_7=daily["value"].rolling(7).mean())\nprint(daily.tail())'),
    # Block at source line 267
    (267, 'daily_pl = pl.DataFrame({\n    "date": pl.date_range(pl.date(2024, 1, 1), pl.date(2024, 2, 29), interval="1d", eager=True),\n    "value": list(range(60)),\n})\n\nmonthly_pl = (\n    daily_pl\n    .group_by_dynamic("date", every="1mo")\n    .agg(total=pl.col("value").sum(), mean=pl.col("value").mean())\n)\nprint(monthly_pl)\n\n# Rolling window\nprint(daily_pl.rolling("date", period="7d").agg(pl.col("value").mean()).tail())'),
    # Block at source line 290
    (290, 'start = pd.to_datetime(["2024-01-01 09:00", "2024-01-02 10:30"])\nend = pd.to_datetime(["2024-01-01 17:00", "2024-01-03 09:00"])\n\nduration = end - start\nprint(duration)\nprint(duration.total_seconds() / 3600)  # hours'),
    # Block at source line 300
    (300, 'times = pl.DataFrame({\n    "start": ["2024-01-01 09:00", "2024-01-02 10:30"],\n    "end": ["2024-01-01 17:00", "2024-01-03 09:00"],\n}).with_columns(\n    pl.col("start").str.to_datetime("%Y-%m-%d %H:%M"),\n    pl.col("end").str.to_datetime("%Y-%m-%d %H:%M"),\n)\n\nprint(\n    times.with_columns(\n        duration=pl.col("end") - pl.col("start"),\n        hours=(pl.col("end") - pl.col("start")).dt.total_hours(),\n    )\n)'),
    # Block at source line 318
    (318, 'start = pc.strptime(pa.array(["2024-01-01 09:00"]), format="%Y-%m-%d %H:%M", unit="ms")\nend = pc.strptime(pa.array(["2024-01-01 17:00"]), format="%Y-%m-%d %H:%M", unit="ms")\nprint(pc.subtract(end, start))'),
    # Block at source line 327
    (327, '# pandas\ndf["label"] = df["date"].dt.strftime("%Y-%m-%d")\ndf["month_label"] = df["date"].dt.strftime("%b %Y")\n\n# Polars\ndf_pl = df_pl.with_columns(\n    label=pl.col("date").dt.strftime("%Y-%m-%d"),\n    month_label=pl.col("date").dt.strftime("%b %Y"),\n)\n\n# PyArrow\ntbl = tbl.append_column("label", pc.strftime(tbl["date"], format="%Y-%m-%d"))'),
    # Block at source line 370
    (370, '# A portable, UTC-first preprocessing pattern\nimport pandas as pd\n\nevents = pd.DataFrame({\n    "event_id": [1, 2],\n    "occurred_at": ["2024-01-15T14:00:00Z", "2024-01-16T03:30:00Z"],\n})\n\nevents["occurred_at"] = pd.to_datetime(events["occurred_at"], utc=True)\nevents["report_date_et"] = events["occurred_at"].dt.tz_convert("America/New_York").dt.date\nprint(events)'),
]


def test_tutorial_blocks():
    """Execute every Python block in document order."""
    namespace: dict = {'__name__': '__main__'}
    for line_number, code in BLOCKS:
        location = f'{__file__}:{line_number}'
        exec(compile(code, location, 'exec'), namespace)
