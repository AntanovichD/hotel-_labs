"""Подключение к MS SQL Server через pyodbc.

Параметры читаются из .env в корне репозитория (см. .env.example).
Никаких паролей в коде / репозитории.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pyodbc

_ROOT = Path(__file__).resolve().parents[1]
_ENV_PATH = _ROOT / ".env"


def _load_env_file() -> None:
    """Простая загрузка KEY=VALUE из .env (без зависимости от python-dotenv)."""
    if not _ENV_PATH.exists():
        return
    for raw in _ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip().strip('"').strip("'")
        os.environ.setdefault(k, v)


def _build_connection_string() -> str:
    _load_env_file()
    return (
        f"DRIVER={{{os.getenv('MSSQL_DRIVER', 'ODBC Driver 17 for SQL Server')}}};"
        f"SERVER={os.getenv('MSSQL_SERVER', 'localhost')};"
        f"DATABASE={os.getenv('MSSQL_DATABASE', 'HotelDB')};"
        + (
            f"UID={os.getenv('MSSQL_USER')};PWD={os.getenv('MSSQL_PASSWORD')};"
            if os.getenv("MSSQL_USER")
            else "Trusted_Connection=yes;"
        )
        + f"Encrypt={os.getenv('MSSQL_ENCRYPT', 'yes')};"
        f"TrustServerCertificate={os.getenv('MSSQL_TRUST_CERT', 'yes')};"
    )


def connect() -> pyodbc.Connection:
    """Создаёт подключение к SQL Server."""
    return pyodbc.connect(_build_connection_string())


def row_to_dict(row: Any, cursor: pyodbc.Cursor) -> dict:
    return {desc[0]: value for desc, value in zip(cursor.description, row)}


def fetch_all_dict(cursor: pyodbc.Cursor) -> list[dict]:
    cols = [d[0] for d in cursor.description]
    return [dict(zip(cols, r)) for r in cursor.fetchall()]
