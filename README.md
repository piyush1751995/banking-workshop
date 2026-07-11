# SecureBank — Banking Web Application

A full-stack banking application built with **Python Flask**, **SQLite** and **Bootstrap 5**.

## Features

- Customer login with hashed password verification
- Dashboard showing current account balance
- Deposit funds (with validation)
- Withdraw funds (with balance check)
- Logout with session invalidation

## Tech Stack

| Layer    | Technology                  |
|----------|-----------------------------|
| Frontend | HTML, Jinja2, Bootstrap 5   |
| Backend  | Python 3 + Flask            |
| Database | SQLite (file-based)         |
| Tests    | pytest + unittest.mock      |

## Project Structure

```
banking-workshop/
├── FRONTEND/
│   ├── templates/          # Jinja2 HTML templates
│   └── static/             # Custom CSS
├── BACKEND/
│   ├── app.py              # Flask entry point
│   ├── routes/             # HTTP route handlers (blueprints)
│   ├── services/           # Business logic & validation
│   ├── models/             # SQLite data access layer
│   ├── banking.db          # Auto-created on first run
│   └── requirements.txt    # Python dependencies
└── tests/                  # pytest unit & integration tests
```

## Quick Start

```bash
# 1. Navigate into the backend folder
cd BACKEND

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

### Demo Credentials

| Username | Password    | Starting Balance |
|----------|-------------|-----------------|
| alice    | password123 | £5,000.00       |
| bob      | password123 | £2,500.50       |
| carol    | password123 | £10,000.00      |

## Running Tests

```bash
# From the workspace root
cd BACKEND && source venv/bin/activate && cd ..
pytest tests/ -v
```

## Security Notes

- Passwords are stored as **bcrypt-style hashes** via Werkzeug — never plaintext.
- All database queries use **parameterised statements** — no SQL injection risk.
- The `SECRET_KEY` should be overridden via the `SECRET_KEY` environment variable in production.
