"""
Dashboard route — shows balance to the logged-in customer.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Blueprint, render_template, redirect, url_for, session
from services.account_service import get_dashboard_data

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
def dashboard():
    if "customer_id" not in session:
        return redirect(url_for("auth.login"))

    result = get_dashboard_data(session["customer_id"])
    return render_template(
        "dashboard.html",
        username=session["username"],
        balance=result["balance"],
    )
