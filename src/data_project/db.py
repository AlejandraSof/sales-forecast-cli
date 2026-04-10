"""Database helpers: connection, schema load, and simple queries."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterator

# Project root: .../Data-Project (parent of sql/)
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = _PROJECT_ROOT / "sql"
DEFAULT_DB_PATH = _PROJECT_ROOT / "data" / "app.db"


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def run_sql_file(conn: sqlite3.Connection, path: Path) -> None:
    script = path.read_text(encoding="utf-8")
    conn.executescript(script)


def init_schema(conn: sqlite3.Connection) -> None:
    run_sql_file(conn, SQL_DIR / "schema.sql")


def seed(conn: sqlite3.Connection) -> None:
    run_sql_file(conn, SQL_DIR / "seed.sql")


def list_items(conn: sqlite3.Connection) -> Iterator[sqlite3.Row]:
    return conn.execute("SELECT id, name, quantity, created_at FROM items ORDER BY id")


def add_item(conn: sqlite3.Connection, name: str, quantity: int = 0) -> int:
    cur = conn.execute(
        "INSERT INTO items (name, quantity) VALUES (?, ?)",
        (name.strip(), quantity),
    )
    conn.commit()
    return int(cur.lastrowid)
