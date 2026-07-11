"""
Flask application entry point.

Run:
    cd BACKEND
    source venv/bin/activate   # or venv\\Scripts\\activate on Windows
    python app.py

The app is then available at http://127.0.0.1:5000
"""

import os
import sys

# Make BACKEND/ importable when running directly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template

from models.db import init_db
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.transaction_routes import transactions_bp

# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

TEMPLATE_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "FRONTEND", "templates"
)
STATIC_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "FRONTEND", "static"
)

app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR,
)

# Secret key signs session cookies — override via SECRET_KEY env var in production
app.secret_key = os.environ.get("SECRET_KEY", "banking-dev-secret-key-change-in-prod")

# ---------------------------------------------------------------------------
# Register blueprints
# ---------------------------------------------------------------------------

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(transactions_bp)

# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(e):
    return render_template("500.html"), 500


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Initialise the database (creates tables + seeds data on first run)
    init_db()
    app.run(debug=True)
