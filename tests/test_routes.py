"""
Integration tests for Flask routes using the built-in test client.

Each test uses the `in_memory_db` fixture (defined in conftest.py) which
patches get_db_connection with a single persistent in-memory connection
so every query within a test shares the same seeded database state.
"""

import sys
import os
import unittest
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "BACKEND"))

import app as flask_app_module


def _get_client(in_memory_db):
    """Return a Flask test client backed by the given in-memory DB fixture."""
    application = flask_app_module.app
    application.config["TESTING"] = True
    application.secret_key = "test-secret"
    return application.test_client()


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------

def test_login_page_loads(in_memory_db):
    client = _get_client(in_memory_db)
    resp = client.get("/login")
    assert resp.status_code == 200
    assert b"SecureBank" in resp.data


def test_root_redirects_or_renders(in_memory_db):
    client = _get_client(in_memory_db)
    resp = client.get("/")
    assert resp.status_code in (200, 302)


def test_login_valid_credentials_redirects_to_dashboard(in_memory_db):
    client = _get_client(in_memory_db)
    resp = client.post(
        "/login",
        data={"username": "alice", "password": "password123"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/dashboard" in resp.headers["Location"]


def test_login_wrong_password_shows_error(in_memory_db):
    client = _get_client(in_memory_db)
    resp = client.post(
        "/login",
        data={"username": "alice", "password": "wrongpass"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Invalid" in resp.data


def test_login_unknown_user_shows_error(in_memory_db):
    client = _get_client(in_memory_db)
    resp = client.post(
        "/login",
        data={"username": "nobody", "password": "password123"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Invalid" in resp.data


def test_logout_clears_session_and_redirects(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.get("/logout", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


# ---------------------------------------------------------------------------
# Dashboard route
# ---------------------------------------------------------------------------

def test_dashboard_without_session_redirects_to_login(in_memory_db):
    client = _get_client(in_memory_db)
    resp = client.get("/dashboard", follow_redirects=False)
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_dashboard_with_valid_session_shows_balance(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    # Verify the dashboard rendered with the balance card and customer name
    assert b"alice" in resp.data
    assert b"Current Balance" in resp.data


# ---------------------------------------------------------------------------
# Transaction routes — deposit
# ---------------------------------------------------------------------------

def test_deposit_page_loads(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.get("/deposit")
    assert resp.status_code == 200


def test_deposit_without_session_redirects(in_memory_db):
    client = _get_client(in_memory_db)
    resp = client.get("/deposit", follow_redirects=False)
    assert resp.status_code == 302


def test_valid_deposit_redirects_to_dashboard(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.post("/deposit", data={"amount": "100.00"}, follow_redirects=False)
    assert resp.status_code == 302
    assert "/dashboard" in resp.headers["Location"]


def test_deposit_zero_shows_error(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.post("/deposit", data={"amount": "0"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"greater than zero" in resp.data


def test_deposit_non_numeric_shows_error(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.post("/deposit", data={"amount": "abc"}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"number" in resp.data


# ---------------------------------------------------------------------------
# Transaction routes — withdraw
# ---------------------------------------------------------------------------

def test_withdraw_page_loads(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.get("/withdraw")
    assert resp.status_code == 200


def test_withdraw_without_session_redirects(in_memory_db):
    client = _get_client(in_memory_db)
    resp = client.get("/withdraw", follow_redirects=False)
    assert resp.status_code == 302


def test_valid_withdrawal_redirects_to_dashboard(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.post("/withdraw", data={"amount": "50.00"}, follow_redirects=False)
    assert resp.status_code == 302
    assert "/dashboard" in resp.headers["Location"]


def test_withdrawal_exceeds_balance_shows_error(in_memory_db):
    client = _get_client(in_memory_db)
    client.post("/login", data={"username": "alice", "password": "password123"})
    resp = client.post(
        "/withdraw", data={"amount": "999999.00"}, follow_redirects=True
    )
    assert resp.status_code == 200
    assert b"Insufficient funds" in resp.data
