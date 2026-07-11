"""
Database connection helper, table initialisation, and seed data.
This is the only module that opens SQLite connections.
"""

import os
import sqlite3

from werkzeug.security import generate_password_hash

# Absolute path to banking.db, stored inside BACKEND/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "banking.db")


def get_db_connection():
    """Open and return a connection with row_factory set to sqlite3.Row."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables and seed test customers if the table is empty."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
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

    # Only seed when the table is empty
    row_count = cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    if row_count == 0:
        seed_customers = [
            ("alice", "password123", 5000.00),
            ("bob",   "password123", 2500.50),
            ("carol", "password123", 10000.00),
        ]
        for username, plaintext_pw, balance in seed_customers:
            cursor.execute(
                "INSERT INTO customers (username, password, balance) VALUES (?, ?, ?)",
                (username, generate_password_hash(plaintext_pw), balance),
            )
        conn.commit()

    conn.close()
