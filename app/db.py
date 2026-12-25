from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS account (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    initial_cash INTEGER NOT NULL,
    cash_available INTEGER NOT NULL,
    cash_pending INTEGER NOT NULL,
    current_index INTEGER NOT NULL,
    bot_enabled INTEGER NOT NULL DEFAULT 0,
    bot_symbol TEXT NOT NULL DEFAULT 'HPG'
);

CREATE TABLE IF NOT EXISTS lots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    qty INTEGER NOT NULL,
    price REAL NOT NULL,
    buy_index INTEGER NOT NULL,
    available_index INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    side TEXT NOT NULL,
    qty INTEGER NOT NULL,
    status TEXT NOT NULL,
    created_index INTEGER NOT NULL,
    fill_index INTEGER,
    fill_price REAL,
    fee INTEGER DEFAULT 0,
    tax INTEGER DEFAULT 0,
    reason TEXT
);

CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    side TEXT NOT NULL,
    qty INTEGER NOT NULL,
    price REAL NOT NULL,
    fee INTEGER NOT NULL,
    tax INTEGER NOT NULL,
    index_no INTEGER NOT NULL,
    realized_pnl INTEGER NOT NULL DEFAULT 0,
    note TEXT
);

CREATE TABLE IF NOT EXISTS cash_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount INTEGER NOT NULL,
    available_index INTEGER NOT NULL,
    released INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS equity (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    index_no INTEGER NOT NULL UNIQUE,
    date TEXT NOT NULL,
    nav INTEGER NOT NULL,
    cash_available INTEGER NOT NULL,
    cash_pending INTEGER NOT NULL,
    positions_value INTEGER NOT NULL,
    drawdown REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS journal (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    index_no INTEGER NOT NULL,
    date TEXT NOT NULL,
    kind TEXT NOT NULL,
    message TEXT NOT NULL
);
"""


def connect(path: str | Path) -> sqlite3.Connection:
    path = str(path)
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()
