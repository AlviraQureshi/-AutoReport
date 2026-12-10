"""Data ingestion adapters for supported source types."""
import json
import re
import sqlite3
from pathlib import Path
from typing import Optional

import pandas as pd
import requests


def load_csv(file_path: str) -> pd.DataFrame:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {file_path}")
    return pd.read_csv(path)


def load_excel(file_path: str, sheet_name=0) -> pd.DataFrame:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Excel file not found: {file_path}")
    return pd.read_excel(path, sheet_name=sheet_name)


def _json_to_frame(data) -> pd.DataFrame:
    if isinstance(data, dict):
        data = data.get("data", [data])
    if not isinstance(data, list):
        raise ValueError("JSON must contain an object or a list of records.")
    return pd.DataFrame(data)


def load_json(file_path: str) -> pd.DataFrame:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"JSON file not found: {file_path}")
    with path.open("r", encoding="utf-8") as stream:
        return _json_to_frame(json.load(stream))


def load_sqlite(database_path: str, table_name: str) -> pd.DataFrame:
    path = Path(database_path)
    if not path.is_file():
        raise FileNotFoundError(f"Database not found: {database_path}")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name or ""):
        raise ValueError("Invalid SQLite table name.")
    with sqlite3.connect(path) as connection:
        return pd.read_sql_query(f'SELECT * FROM "{table_name}"', connection)


def load_api(url: str, params: Optional[dict] = None) -> pd.DataFrame:
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return _json_to_frame(response.json())


def load_data(source: str, source_type: Optional[str] = None,
              table_name: Optional[str] = None) -> pd.DataFrame:
    kind = source_type
    if kind is None:
        ext = Path(source).suffix.lower()
        kind = {".csv": "csv", ".xlsx": "excel", ".xls": "excel",
                ".json": "json", ".db": "sqlite", ".sqlite": "sqlite",
                ".sqlite3": "sqlite"}.get(ext)
    if kind is None:
        raise ValueError(f"Cannot infer source type for: {source}")
    kind = kind.lower()
    if kind == "csv":
        return load_csv(source)
    if kind == "excel":
        return load_excel(source)
    if kind == "json":
        return load_json(source)
    if kind == "sqlite":
        if not table_name:
            raise ValueError("Please provide table_name for SQLite.")
        return load_sqlite(source, table_name)
    if kind == "api":
        return load_api(source)
    raise ValueError(f"Unsupported source type: {kind}")
