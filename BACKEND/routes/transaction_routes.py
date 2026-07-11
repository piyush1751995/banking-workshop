"""
Transaction routes — deposit and withdraw funds.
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
    flash,
)
from services.account_service import (
    process_deposit,
    process_withdrawal,
    get_balance,
)

transactions_bp = Blueprint("transactions", __name__)


# ---------------------------------------------------------------------------
# Deposit
# ---------------------------------------------------------------------------

@transactions_bp.route("/deposit", methods=["GET", "POST"])
def deposit():
    if "customer_id" not in session:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        amount_str = request.form.get("amount", "")
        result = process_deposit(session["customer_id"], amount_str)

        if result["success"]:
            flash(
                f"Deposit successful! New balance: £{result['new_balance']:,.2f}",
                "success",
            )
            return redirect(url_for("dashboard.dashboard"))

        return render_template("deposit.html", error=result["error"])

    return render_template("deposit.html")


# ---------------------------------------------------------------------------
# Withdraw
# ---------------------------------------------------------------------------

@transactions_bp.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if "customer_id" not in session:
        return redirect(url_for("auth.login"))

    # Pass current balance so the template can show the maximum available
    current_balance = get_balance(session["customer_id"])

    if request.method == "POST":
        amount_str = request.form.get("amount", "")
        result = process_withdrawal(session["customer_id"], amount_str)

        if result["success"]:
            flash(
                f"Withdrawal successful! New balance: £{result['new_balance']:,.2f}",
                "success",
            )
            return redirect(url_for("dashboard.dashboard"))

        return render_template(
            "withdraw.html",
            error=result["error"],
            current_balance=current_balance,
        )

    return render_template("withdraw.html", current_balance=current_balance)
