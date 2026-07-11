"""
Authentication routes — login (GET + POST) and logout.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
)
from services.account_service import authenticate_customer

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # Already logged in — skip to dashboard
    if "customer_id" in session:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        result = authenticate_customer(username, password)

        if result["success"]:
            session["customer_id"] = result["customer_id"]
            session["username"] = result["username"]
            return redirect(url_for("dashboard.dashboard"))

        return render_template("login.html", error=result["error"])

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
