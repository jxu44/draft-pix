"""Generic data loading utilities (Parquet, DuckDB, etc.)."""

from __future__ import annotations

import duckdb
import pandas as pd
import pyarrow.parquet as pq
from pathlib import Path


def read_parquet(path: Path) -> pd.DataFrame:
    return pq.read_table(path).to_pandas()


def duckdb_query(sql: str, **kwargs) -> pd.DataFrame:
    return duckdb.query(sql).df()
