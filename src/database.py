"""SQLite access: connections, schema, idempotent seeding and transactions."""
import os
import sqlite3
from contextlib import contextmanager

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS services (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    name             TEXT    NOT NULL UNIQUE,
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
    price            INTEGER NOT NULL CHECK (price >= 0),  -- whole South African rand
    is_active        INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS barbers (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT    NOT NULL UNIQUE,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS bookings (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name  TEXT    NOT NULL,
    customer_phone TEXT    NOT NULL,
    service_id     INTEGER NOT NULL REFERENCES services (id),
    barber_id      INTEGER NOT NULL REFERENCES barbers (id),
    booking_date   TEXT    NOT NULL,  -- ISO date YYYY-MM-DD (local time)
    start_time     TEXT    NOT NULL,  -- HH:MM, zero padded so text order == time order
    end_time       TEXT    NOT NULL,
    status         TEXT    NOT NULL DEFAULT 'CONFIRMED'
                           CHECK (status IN ('CONFIRMED', 'CANCELLED')),
    created_at     TEXT    NOT NULL,  -- ISO 8601 with offset
    updated_at     TEXT    NOT NULL,
    CHECK (end_time > start_time)
);

-- Serves the overlap check and availability queries.
CREATE INDEX IF NOT EXISTS idx_bookings_barber_date
    ON bookings (barber_id, booking_date, status);
CREATE INDEX IF NOT EXISTS idx_bookings_date ON bookings (booking_date);
"""

SEED_SERVICES = [
    ("Haircut", 30, 120),
    ("Haircut + Beard", 45, 180),
    ("Beard Trim", 20, 70),
    ("Haircut + Wash", 60, 220),
]
SEED_BARBERS = ["Thabo Mokoena", "Sipho Dlamini", "Lerato Nkosi"]


def connect(db_path):
    """Open a connection in autocommit mode so transactions are explicit."""
    conn = sqlite3.connect(db_path, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path):
    """Create tables and seed reference data. Safe to run repeatedly."""
    parent = os.path.dirname(os.path.abspath(db_path))
    os.makedirs(parent, exist_ok=True)
    conn = connect(db_path)
    try:
        conn.execute("PRAGMA journal_mode = WAL")  # readers don't block the writer
        conn.executescript(SCHEMA)
        # UNIQUE(name) + INSERT OR IGNORE => re-running never duplicates seed rows.
        conn.executemany(
            "INSERT OR IGNORE INTO services (name, duration_minutes, price) VALUES (?, ?, ?)",
            SEED_SERVICES,
        )
        conn.executemany(
            "INSERT OR IGNORE INTO barbers (name) VALUES (?)",
            [(name,) for name in SEED_BARBERS],
        )
    finally:
        conn.close()


def get_db():
    """Per-request connection stored on flask.g."""
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_app(app):
    app.teardown_appcontext(close_db)


@contextmanager
def immediate_transaction(conn):
    """Run a block inside BEGIN IMMEDIATE.

    SQLite's default (deferred) transactions only take the write lock on the
    first write, so two requests could both pass a "is the slot free?" read and
    then both insert. BEGIN IMMEDIATE takes the write lock *before* the check,
    so competing writers queue (up to the connection timeout) and the second one
    sees the first one's booking.
    """
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")


if __name__ == "__main__":
    from .config import get_database_path

    init_db(get_database_path())
    print(f"Database ready at {get_database_path()}")
