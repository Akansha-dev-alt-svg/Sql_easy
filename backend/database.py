from __future__ import annotations

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "database"
DB_PATH = DATA_DIR / "app.db"
SEED_SQL_PATH = DATA_DIR / "seed_data.sql"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if DB_PATH.exists() and DB_PATH.stat().st_size > 0:
        return

    with get_connection() as connection:
        connection.executescript(SEED_SQL_PATH.read_text(encoding="utf-8"))
        connection.commit()
