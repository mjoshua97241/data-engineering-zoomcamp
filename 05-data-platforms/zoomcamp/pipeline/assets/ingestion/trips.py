"""@bruin
name: ingestion.trips
type: python
image: python:3.11
connection: duckdb-default

materialization:
  type: table
  strategy: append
@bruin"""

import io
import json
import os
from datetime import datetime, timezone
from typing import Iterable

import pandas as pd
import pyarrow.parquet as pq
import requests
from dateutil.relativedelta import relativedelta


TLC_BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/"


def _read_bruin_vars() -> dict:
    raw = os.environ.get("BRUIN_VARS", "") or ""
    if not raw.strip():
        return {}
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse BRUIN_VARS as JSON: {raw!r}") from e
    if not isinstance(parsed, dict):
        raise ValueError(f"BRUIN_VARS must be a JSON object, got: {type(parsed).__name__}")
    return parsed


def _parse_date_env(var_name: str) -> datetime:
    raw = os.environ.get(var_name)
    if not raw:
        raise ValueError(f"Missing required environment variable: {var_name}")
    try:
        # BRUIN_START_DATE / BRUIN_END_DATE are YYYY-MM-DD
        dt = datetime.strptime(raw, "%Y-%m-%d")
    except ValueError as e:
        raise ValueError(f"Invalid {var_name} (expected YYYY-MM-DD): {raw!r}") from e
    return dt


def _month_starts_for_window(start_date: datetime, end_date: datetime) -> Iterable[datetime]:
    """
    Generate month starts for the run window.

    We treat `end_date` as an exclusive bound (e.g. start=2022-01-01, end=2022-03-01 -> Jan, Feb).
    """
    if end_date <= start_date:
        return []

    current = start_date.replace(day=1)
    while current < end_date:
        yield current
        current = current + relativedelta(months=1)


def _download_parquet_to_df(url: str) -> pd.DataFrame:
    resp = requests.get(url, timeout=60)
    if resp.status_code == 404:
        return pd.DataFrame()
    resp.raise_for_status()
    table = pq.read_table(io.BytesIO(resp.content))
    return table.to_pandas()


def _build_monthly_url(taxi_type: str, month_start: datetime) -> str:
    yyyy_mm = month_start.strftime("%Y-%m")
    return f"{TLC_BASE_URL}{taxi_type}_tripdata_{yyyy_mm}.parquet"


def materialize():
    """
    Ingest raw NYC taxi trip parquet data from TLC public files for the current run window.

    Uses:
    - `BRUIN_START_DATE` / `BRUIN_END_DATE` (YYYY-MM-DD)
    - `BRUIN_VARS` JSON to read `taxi_types` (e.g. ["yellow", "green"])
    """
    start_date = _parse_date_env("BRUIN_START_DATE")
    end_date = _parse_date_env("BRUIN_END_DATE")

    vars_ = _read_bruin_vars()
    taxi_types = vars_.get("taxi_types") or ["yellow"]
    if not isinstance(taxi_types, list) or not all(isinstance(x, str) for x in taxi_types):
        raise ValueError("Pipeline variable `taxi_types` must be an array of strings.")

    extracted_at = datetime.now(timezone.utc)

    frames: list[pd.DataFrame] = []
    for month_start in _month_starts_for_window(start_date, end_date):
        for taxi_type in taxi_types:
            url = _build_monthly_url(taxi_type, month_start)
            df = _download_parquet_to_df(url)
            df["taxi_type"] = taxi_type
            df["source_url"] = url
            df["extracted_at"] = extracted_at
            frames.append(df)

    if not frames:
        return pd.DataFrame()

    return pd.concat(frames, ignore_index=True)


