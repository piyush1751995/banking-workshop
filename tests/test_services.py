"""
Unit tests for account_service.py.

All model functions are mocked so no real database is needed.
"""

import sys
import os
import unittest
from unittest.mock import patch

# Ensure BACKEND/ is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "BACKEND"))

from services.account_service import (
    authenticate_customer,
    process_deposit,
    process_withdrawal,
    get_dashboard_data,
)


# ---------------------------------------------------------------------------
# Helpers — fake customer row
# ---------------------------------------------------------------------------

class FakeCustomer:
    """Minimal stand-in for a sqlite3.Row customer record."""
    def __init__(self, id_=1, username="alice", password_hash=None, balance=1000.0):
        from werkzeug.security import generate_password_hash
        self._data = {
            "id": id_,
            "username": username,
            "password": password_hash or generate_password_hash("password123"),
            "balance": balance,
        }

    def __getitem__(self, key):
        return self._data[key]


# ---------------------------------------------------------------------------
# authenticate_customer
# ---------------------------------------------------------------------------

class TestAuthenticateCustomer(unittest.TestCase):

    def _alice(self):
        return FakeCustomer()

    @patch("services.account_service.get_customer_by_username")
    def test_valid_credentials_returns_success(self, mock_get):
        mock_get.return_value = self._alice()
        result = authenticate_customer("alice", "password123")
        self.assertTrue(result["success"])
        self.assertEqual(result["username"], "alice")
        self.assertEqual(result["customer_id"], 1)

    @patch("services.account_service.get_customer_by_username")
    def test_wrong_password_returns_failure(self, mock_get):
        mock_get.return_value = self._alice()
        result = authenticate_customer("alice", "wrongpass")
        self.assertFalse(result["success"])
        self.assertIn("Invalid", result["error"])

    @patch("services.account_service.get_customer_by_username")
    def test_unknown_username_returns_failure(self, mock_get):
        mock_get.return_value = None
        result = authenticate_customer("nobody", "password123")
        self.assertFalse(result["success"])
        self.assertIn("Invalid", result["error"])

    def test_empty_username_returns_failure(self):
        result = authenticate_customer("", "password123")
        self.assertFalse(result["success"])
        self.assertIn("Username is required", result["error"])

    def test_empty_password_returns_failure(self):
        result = authenticate_customer("alice", "")
        self.assertFalse(result["success"])
        self.assertIn("Password is required", result["error"])


# ---------------------------------------------------------------------------
# process_deposit
# ---------------------------------------------------------------------------

class TestProcessDeposit(unittest.TestCase):

    @patch("services.account_service.update_balance")
    @patch("services.account_service.get_balance", return_value=1000.0)
    def test_valid_deposit_succeeds(self, mock_bal, mock_update):
        result = process_deposit(1, "250.00")
        self.assertTrue(result["success"])
        self.assertAlmostEqual(result["new_balance"], 1250.0)
        mock_update.assert_called_once_with(1, 1250.0)

    @patch("services.account_service.get_balance", return_value=1000.0)
    def test_zero_amount_fails(self, _):
        result = process_deposit(1, "0")
        self.assertFalse(result["success"])
        self.assertIn("greater than zero", result["error"])

    @patch("services.account_service.get_balance", return_value=1000.0)
    def test_negative_amount_fails(self, _):
        result = process_deposit(1, "-50")
        self.assertFalse(result["success"])

    @patch("services.account_service.get_balance", return_value=1000.0)
    def test_non_numeric_amount_fails(self, _):
        result = process_deposit(1, "abc")
        self.assertFalse(result["success"])
        self.assertIn("number", result["error"])

    @patch("services.account_service.get_balance", return_value=1000.0)
    def test_empty_amount_fails(self, _):
        result = process_deposit(1, "")
        self.assertFalse(result["success"])
        self.assertIn("enter an amount", result["error"])

    @patch("services.account_service.get_balance", return_value=1000.0)
    def test_exceeds_max_deposit_fails(self, _):
        result = process_deposit(1, "2000000")
        self.assertFalse(result["success"])
        self.assertIn("maximum", result["error"])


# ---------------------------------------------------------------------------
# process_withdrawal
# ---------------------------------------------------------------------------

class TestProcessWithdrawal(unittest.TestCase):

    @patch("services.account_service.update_balance")
    @patch("services.account_service.get_balance", return_value=1000.0)
    def test_valid_withdrawal_succeeds(self, mock_bal, mock_update):
        result = process_withdrawal(1, "200.00")
        self.assertTrue(result["success"])
        self.assertAlmostEqual(result["new_balance"], 800.0)
        mock_update.assert_called_once_with(1, 800.0)

    @patch("services.account_service.update_balance")
    @patch("services.account_service.get_balance", return_value=1000.0)
    def test_withdrawal_equal_to_balance_succeeds(self, mock_bal, mock_update):
        """Edge case: withdraw exactly the full balance."""
        result = process_withdrawal(1, "1000.00")
        self.assertTrue(result["success"])
        self.assertAlmostEqual(result["new_balance"], 0.0)

    @patch("services.account_service.get_balance", return_value=500.0)
    def test_withdrawal_exceeds_balance_fails(self, _):
        result = process_withdrawal(1, "600.00")
        self.assertFalse(result["success"])
        self.assertIn("Insufficient funds", result["error"])

    @patch("services.account_service.get_balance", return_value=500.0)
    def test_zero_withdrawal_fails(self, _):
        result = process_withdrawal(1, "0")
        self.assertFalse(result["success"])

    @patch("services.account_service.get_balance", return_value=500.0)
    def test_non_numeric_withdrawal_fails(self, _):
        result = process_withdrawal(1, "xyz")
        self.assertFalse(result["success"])
        self.assertIn("number", result["error"])

    @patch("services.account_service.get_balance", return_value=500.0)
    def test_empty_withdrawal_fails(self, _):
        result = process_withdrawal(1, "")
        self.assertFalse(result["success"])


if __name__ == "__main__":
    unittest.main()
