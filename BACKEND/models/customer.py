"""
Customer model functions — the only place in the codebase that runs
SQL against the customers table.
"""

from .db import get_db_connection


def get_customer_by_username(username: str):
    """Return the customer row for *username*, or None if not found."""
    conn = get_db_connection()
    customer = conn.execute(
        "SELECT * FROM customers WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return customer


def get_balance(customer_id: int) -> float:
    """Return the current balance for *customer_id*."""
    conn = get_db_connection()
    row = conn.execute(
        "SELECT balance FROM customers WHERE id = ?", (customer_id,)
    ).fetchone()
    conn.close()
    # Guard against a NULL balance (treat as 0)
    return float(row["balance"]) if row and row["balance"] is not None else 0.0


def update_balance(customer_id: int, new_balance: float) -> None:
    """Persist *new_balance* for *customer_id*."""
    conn = get_db_connection()
    conn.execute(
        "UPDATE customers SET balance = ? WHERE id = ?",
        (new_balance, customer_id),
    )
    conn.commit()
    conn.close()
