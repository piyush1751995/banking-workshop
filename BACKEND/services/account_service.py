"""
Business logic for authentication and account transactions.
All validation lives here — routes only read form data and render responses.
"""

import sys
import os

from werkzeug.security import check_password_hash

# Allow imports from the BACKEND root when running tests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.customer import (
    get_customer_by_username,
    get_balance,
    update_balance,
)

MAX_DEPOSIT = 1_000_000.00  # maximum single deposit amount


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _ok(payload: dict) -> dict:
    return {"success": True, **payload}


def _err(message: str) -> dict:
    return {"success": False, "error": message}


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def authenticate_customer(username: str, password: str) -> dict:
    """
    Validate login credentials.

    Returns:
        success dict with customer_id and username, or
        failure dict with an error message.
    """
    if not username or not username.strip():
        return _err("Username is required.")
    if not password:
        return _err("Password is required.")

    customer = get_customer_by_username(username.strip())
    if customer is None or not check_password_hash(customer["password"], password):
        # Do not reveal which field was wrong (prevents username enumeration)
        return _err("Invalid username or password.")

    return _ok({"customer_id": customer["id"], "username": customer["username"]})


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

def get_dashboard_data(customer_id: int) -> dict:
    """
    Return balance for the dashboard.
    """
    balance = get_balance(customer_id)
    return _ok({"balance": balance})


# ---------------------------------------------------------------------------
# Transactions
# ---------------------------------------------------------------------------

def process_deposit(customer_id: int, amount_str: str) -> dict:
    """
    Validate and apply a deposit.

    Returns success dict with new_balance, or failure dict with error.
    """
    if not amount_str or not amount_str.strip():
        return _err("Please enter an amount.")

    try:
        amount = float(amount_str)
    except ValueError:
        return _err("Amount must be a number.")

    if amount <= 0:
        return _err("Deposit amount must be greater than zero.")

    if amount > MAX_DEPOSIT:
        return _err(f"Amount exceeds the maximum allowed deposit of £{MAX_DEPOSIT:,.2f}.")

    current_balance = get_balance(customer_id)
    new_balance = round(current_balance + amount, 2)
    update_balance(customer_id, new_balance)

    return _ok({"new_balance": new_balance})


def process_withdrawal(customer_id: int, amount_str: str) -> dict:
    """
    Validate and apply a withdrawal.

    Returns success dict with new_balance, or failure dict with error.
    """
    if not amount_str or not amount_str.strip():
        return _err("Please enter an amount.")

    try:
        amount = float(amount_str)
    except ValueError:
        return _err("Amount must be a number.")

    if amount <= 0:
        return _err("Withdrawal amount must be greater than zero.")

    current_balance = get_balance(customer_id)

    if amount > current_balance:
        return _err(
            f"Insufficient funds. Your current balance is £{current_balance:,.2f}."
        )

    new_balance = round(current_balance - amount, 2)
    update_balance(customer_id, new_balance)

    return _ok({"new_balance": new_balance})
