"""
pytest configuration: shared fixtures for integration tests.

The integration tests patch get_db_connection to return a single persistent
in-memory connection so every call within a test shares the same DB state.
"""

import sys
import os
import sqlite3
import pytest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "BACKEND"))


def _make_in_memory_conn():
    """Create an in-memory SQLite connection with row_factory set."""
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@pytest.fixture()
def in_memory_db():
    """
    Yield a fresh in-memory connection with the customers table seeded.
    Patches models.db.get_db_connection for the duration of the test.
    """
    conn = _make_in_memory_conn()

    # Bootstrap the schema and seed data using the real init logic
    from werkzeug.security import generate_password_hash

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS customers (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL,
            balance  REAL    NOT NULL DEFAULT 0.0
        )
        """
    )
    conn.commit()

    seed = [
        ("alice", "password123", 5000.00),
        ("bob",   "password123", 2500.50),
        ("carol", "password123", 10000.00),
    ]
    for username, pw, balance in seed:
        conn.execute(
            "INSERT INTO customers (username, password, balance) VALUES (?, ?, ?)",
            (username, generate_password_hash(pw), balance),
        )
    conn.commit()

    with patch("models.db.get_db_connection", return_value=conn):
        yield conn

    conn.close()
