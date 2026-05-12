"""Лаб. 1. Развёртывание базы данных HotelDB на MS SQL Server.

Запускает по порядку все .sql из lab1/sql/.
Скрипты разделяются на батчи по строке «GO» — pyodbc не умеет выполнять
скрипты с GO «как есть», поэтому разрезаем сами.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyodbc

from common.db import _build_connection_string, _load_env_file  # noqa: E402

SQL_DIR = Path(__file__).resolve().parent / "sql"
SCRIPTS = [
    "01_create_database.sql",
    "02_tables.sql",
    "03_views.sql",
    "04_functions.sql",
    "05_procedures.sql",
    "06_triggers.sql",
    "07_seed.sql",
]
_GO_RE = re.compile(r"^\s*GO\s*$", re.MULTILINE | re.IGNORECASE)


def split_batches(script: str) -> list[str]:
    parts = _GO_RE.split(script)
    return [p.strip() for p in parts if p.strip()]


def main() -> None:
    _load_env_file()
    # Первый скрипт создаёт БД — подключаемся к master.
    # Подменяем DATABASE временно.
    import os
    target_db = os.environ.get("MSSQL_DATABASE", "HotelDB")
    os.environ["MSSQL_DATABASE"] = "master"

    print(f"Подключаемся: {_build_connection_string()}")
    conn = pyodbc.connect(_build_connection_string(), autocommit=True)

    try:
        for name in SCRIPTS:
            path = SQL_DIR / name
            print(f"--- выполняем {name} ---")
            for batch in split_batches(path.read_text(encoding="utf-8-sig")):
                conn.cursor().execute(batch)
            # после создания базы переключаемся на HotelDB
            if name == "01_create_database.sql":
                os.environ["MSSQL_DATABASE"] = target_db
                conn.close()
                conn = pyodbc.connect(_build_connection_string(), autocommit=True)
        print("HotelDB готова к работе.")
        cur = conn.cursor()
        for tbl in ("RoomTypes", "Rooms", "Guests", "Employees",
                    "Stays", "Services", "StayServices"):
            n = cur.execute(f"SELECT COUNT(*) FROM dbo.{tbl}").fetchone()[0]
            print(f"  {tbl:<15} строк: {n}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
