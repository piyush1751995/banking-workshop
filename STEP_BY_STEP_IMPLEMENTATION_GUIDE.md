# Banking Web Application — Step-by-Step Implementation Guide

> **Reference:** [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md)
> **Format:** Plain-English instructions and logic. No complete code is provided.

---

## 1. Environment Setup

### 1.1 Prerequisites

Before writing any code, confirm the following tools are installed on your machine:

- **Python 3.9+** — the runtime for the Flask backend.
- **pip** — Python's package manager, used to install Flask and its dependencies.
- A terminal or command prompt.

No Node.js, npm, or build tools are required. Bootstrap will be loaded from a CDN link directly in the HTML.

---

### 1.2 Create the Project Folder Structure

Start by creating the top-level workspace and the two main folders as defined in the architecture:

- Create a `FRONTEND/` folder. Inside it, create a `templates/` subfolder (where HTML pages live) and a `static/` subfolder (for any custom CSS).
- Create a `BACKEND/` folder. Inside it, create three subfolders: `routes/`, `services/`, and `models/`.
- Create a `tests/` folder at the top level for the test suite.

At this point the workspace is scaffolded with empty folders, ready to receive files.

---

### 1.3 Set Up the Python Virtual Environment

A virtual environment keeps the project's Python dependencies isolated from other projects on your machine.

- Inside the `BACKEND/` folder, run the command to create a virtual environment. By convention, name it `venv`.
- Activate the virtual environment. The terminal prompt will change to show the environment name, confirming it is active.
- All subsequent `pip install` commands must be run while this environment is active.

> **Why:** Without a virtual environment, package versions can clash between projects. With it, `pip install` only affects this project.

---

### 1.4 Install Dependencies

With the virtual environment active, install the required Python packages:

- **Flask** — the web framework that handles HTTP routing, templating and sessions.
- **Werkzeug** — ships with Flask and provides password hashing utilities.

After installation, create a `requirements.txt` file inside `BACKEND/` by running `pip freeze > requirements.txt`. This file pins the exact package versions so any other developer can reproduce the environment with a single command.

> **Why** **`requirements.txt`:** It is the standard Python convention for declaring dependencies, and it is required by the CI/CD pipeline defined in `banking-app-ci.yml`.

---

### 1.5 Verify the Flask Installation

As a sanity check, create a temporary minimal Flask file inside `BACKEND/`, run it, and confirm a browser can reach `http://127.0.0.1:5000`. Once verified, delete or overwrite the temporary file — it was only used to confirm Flask works.

---

## 2. Backend Implementation

### 2.1 Create the Flask Application Entry Point (`app.py`)

`app.py` is the starting point of the entire backend. Its responsibilities are:

1. **Create the Flask app instance.** This is the object Flask uses to tie routes, templates, and config together.
2. **Set a secret key.** Flask uses this to sign session cookies. It must be set before any session-related code runs. For local development a hard-coded string is fine; in production it must be a random secret loaded from an environment variable.
3. **Tell Flask where templates live.** Point the `template_folder` argument to `FRONTEND/templates/` so Flask looks there when rendering HTML.
4. **Tell Flask where static files live.** Point `static_folder` to `FRONTEND/static/`.
5. **Import and register blueprints.** Blueprints are Flask's way of grouping related routes. Register one blueprint per feature area (auth, dashboard, transactions).
6. **Initialise the database.** Call the database initialisation function so the SQLite file and tables are created if they do not already exist.
7. **Run the app.** At the bottom, call `app.run(debug=True)` so the development server starts when the file is executed directly.

> **Why blueprints:** Keeping all auth routes in one file and all transaction routes in another makes the code navigable and independently testable.

---

### 2.2 Database Initialisation and Seed Data (models layer)

Inside `BACKEND/models/`, create a database module. Its responsibilities:

1. **Define the database file path.** Store the path to `BACKEND/banking.db` as a constant so every other module that needs a database connection imports it from one place.
2. **Write an** **`init_db()`** **function.** This function opens a connection to SQLite (creating `banking.db` if it does not exist), creates the `customers` table (with columns for ID, username, hashed password, and balance), and commits.
3. **Seed the database.** Inside `init_db()`, after creating the table, check whether any rows already exist. If not, insert a small set of test customers with pre-hashed passwords and starting balances. This avoids duplicating seed data every time the app restarts.
4. **Write a** **`get_db_connection()`** **helper.** Every function that needs to query the database calls this helper to get a fresh connection. The helper sets `row_factory = sqlite3.Row` so query results can be accessed by column name rather than by index.

> **Why** **`sqlite3.Row`:** It makes downstream code read as `customer["username"]` instead of `customer[1]`, which is much easier to follow and maintain.

---

### 2.3 Customer Model Functions (models layer)

Still inside `BACKEND/models/`, add three functions that the service layer will call:

- **`get_customer_by_username(username)`** — Queries the database for a single customer row matching the given username. Returns the row or `None` if not found.
- **`get_balance(customer_id)`** — Queries the database for the balance of the customer with the given ID. Returns the numeric balance.
- **`update_balance(customer_id, new_balance)`** — Updates the balance column for the given customer ID and commits the change.

These three functions are the only place in the entire codebase where raw SQL touches the `customers` table. All other layers call these functions rather than writing SQL themselves.

---

### 2.4 Service Layer (services layer)

Inside `BACKEND/services/`, create a services module. Services sit between routes and models — they contain the business logic that decides whether an operation is valid.

- **`authenticate_customer(username, password)`** — Calls `get_customer_by_username()`. If no customer is found, return a failure result. If a customer is found, use Werkzeug's `check_password_hash` to compare the submitted password against the stored hash. Return a success result containing the customer's ID and username, or a failure result with an error message.
- **`get_dashboard_data(customer_id)`** — Calls `get_balance()` and returns the balance value, ready for the dashboard template to display.
- **`process_deposit(customer_id, amount_str)`** — Converts `amount_str` to a float. If conversion fails or the amount is not greater than zero, return a failure result with an error message. Otherwise, fetch the current balance, add the deposit amount, call `update_balance()`, and return a success result.
- **`process_withdrawal(customer_id, amount_str)`** — Converts `amount_str` to a float. Validate that it is greater than zero. Fetch the current balance. Validate that the withdrawal amount does not exceed the balance. If any check fails, return a failure result. Otherwise, subtract the amount, call `update_balance()`, and return a success result.

> **Why a service layer:** Routes should only deal with HTTP (reading form data, building responses). Keeping business logic in services means it can be tested without making real HTTP requests.

---

### 2.5 Authentication Routes (`routes/auth_routes.py`)

Create `auth_routes.py` inside `BACKEND/routes/`. Define a Flask Blueprint named `auth`.

**GET** **`/`**  **and  GET** **`/login`**

- If the user is already logged in (check `session`), redirect them to the dashboard so they do not see the login page again.
- Otherwise, render `login.html`.

**POST** **`/login`**

- Read `username` and `password` from the submitted form data.
- Call `authenticate_customer()` from the service layer.
- If authentication succeeds, store the customer's ID and username in Flask's `session` dictionary, then redirect to `/dashboard`.
- If authentication fails, re-render `login.html` and pass an error message to the template.

**GET** **`/logout`**

- Call `session.clear()` to destroy all session data.
- Redirect to `/login`.

---

### 2.6 Dashboard Route (`routes/dashboard_routes.py`)

Create `dashboard_routes.py`. Define a Blueprint named `dashboard`.

**GET** **`/dashboard`**

- Check whether `session` contains a logged-in customer ID. If not, redirect to `/login`.
- Call `get_dashboard_data()` with the session's customer ID.
- Render `dashboard.html`, passing the customer's name and balance as template variables.

---

### 2.7 Transaction Routes (`routes/transaction_routes.py`)

Create `transaction_routes.py`. Define a Blueprint named `transactions`.

**GET** **`/deposit`**

- Authentication guard — redirect to `/login` if no session.
- Render `deposit.html`.

**POST** **`/deposit`**

- Authentication guard.
- Read the `amount` field from the form.
- Call `process_deposit()`.
- On success, redirect to `/dashboard` with a success flash message.
- On failure, re-render `deposit.html` with the error message.

**GET** **`/withdraw`**

- Authentication guard — redirect to `/login` if no session.
- Render `withdraw.html`.

**POST** **`/withdraw`**

- Authentication guard.
- Read the `amount` field from the form.
- Call `process_withdrawal()`.
- On success, redirect to `/dashboard` with a success flash message.
- On failure, re-render `withdraw.html` with the error message.

---

### 2.8 Session Management

Flask's built-in `session` object behaves like a dictionary and is signed using the app's `SECRET_KEY`. Use it as follows:

- **On successful login:** Write `session["customer_id"]` and `session["username"]`.
- **On every protected route:** Check `if "customer_id" not in session` at the top of the route function. If the check fails, redirect immediately.
- **On logout:** Call `session.clear()`, which removes all keys and invalidates the session.

No additional session library is needed for this application. Flask's built-in cookie-based session is sufficient for a single-server local deployment.

---

### 2.9 Flash Messages

Flask provides `flash()` to pass one-time messages between a redirect and the next page render.

- Call `flash("Deposit successful!", "success")` before a redirect to the dashboard after a successful operation.
- In templates, loop over `get_flashed_messages(with_categories=True)` to display messages as Bootstrap alert banners.
- Flash messages are consumed once — they disappear after being displayed, so a page refresh does not re-show them.

---

### 2.10 Error Handling

Register two error handler functions on the Flask app:

- **404 handler** — renders a simple "page not found" template with a link back to the dashboard.
- **500 handler** — renders a generic "something went wrong" template. In development mode, Flask's default debugger is more useful, so only register this handler for production.

For user-facing input errors (bad amount, wrong password), do not raise exceptions — instead, return failure results from the service layer and pass error strings to the template as a template variable named `error`.

---

## 3. Frontend Implementation

All HTML files live in `FRONTEND/templates/`. Every page shares the same Bootstrap CDN `<link>` and common structural elements. Rather than duplicating the `<head>` block, create a `base.html` layout template that all other templates extend.

### 3.1 Base Layout (`base.html`)

The base template defines the page skeleton:

- `<html>`, `<head>`, and `<body>` tags.
- Bootstrap 5 CDN stylesheet in `<head>`.
- A `<nav>` bar (shown only when the user is logged in) with links to Dashboard, Deposit, Withdraw, and a Logout button.
- A content `{% block %}` placeholder where child templates inject their unique content.
- A flash message block directly above the content block — it iterates over flash messages and renders each one as a Bootstrap alert in the appropriate colour (`success` → green, `danger` → red).

> **Why a base template:** Any change to the nav bar or page structure only needs to happen in one file.

---

### 3.2 Login Page (`login.html`)

Extends `base.html`. The nav bar should be hidden on this page because the user is not yet authenticated.

Content:

- A centred Bootstrap card containing the application name/logo.
- A form with two fields: **Username** (text input) and **Password** (password input).
- A **Login** submit button styled with Bootstrap's `btn-primary`.
- If an `error` variable is passed from the route, display it in a red Bootstrap alert above the form.
- The form's `action` attribute points to `POST /login` and `method="post"`.

---

### 3.3 Dashboard Page (`dashboard.html`)

Extends `base.html`. The nav bar is visible here.

Content:

- A welcome heading displaying the customer's name (passed as a template variable).
- A Bootstrap card or jumbotron showing the current balance in large, clearly readable text, formatted as currency.
- Three Bootstrap buttons: **Deposit**, **Withdraw**, and **Logout** — each linking to their respective routes.
- Any flash messages (e.g. "Deposit successful") are displayed automatically by the base template's flash block.

---

### 3.4 Deposit Form (`deposit.html`)

Extends `base.html`.

Content:

- A page heading: "Deposit Funds".
- A form with a single **Amount** field (number input, `step="0.01"`, `min="0.01"`).
- A **Submit** button.
- If an `error` variable is present, display it in a red Bootstrap alert.
- The form posts to `POST /deposit`.
- A **Back to Dashboard** link below the form.

---

### 3.5 Withdraw Form (`withdraw.html`)

Extends `base.html`. Structure is identical to `deposit.html` with the following differences:

- Page heading: "Withdraw Funds".
- The form posts to `POST /withdraw`.
- Optionally display the customer's current balance as context so they know the maximum they can withdraw.

---

### 3.6 Bootstrap Layout Principles

Apply Bootstrap classes consistently across all pages:

| Element                    | Bootstrap Class                  |
| -------------------------- | -------------------------------- |
| Page wrapper               | `container` or `container-fluid` |
| Card panels                | `card`, `card-body`              |
| Form fields                | `form-control`                   |
| Form groups                | `mb-3` (margin-bottom spacing)   |
| Primary button             | `btn btn-primary`                |
| Secondary / outline button | `btn btn-outline-secondary`      |
| Success alert              | `alert alert-success`            |
| Error alert                | `alert alert-danger`             |
| Responsive nav bar         | `navbar navbar-expand-lg`        |

---

## 4. Integration Steps

### 4.1 Connect Flask to Templates

Flask resolves templates by name relative to the `template_folder` configured in `app.py`. Since `template_folder` points to `FRONTEND/templates/`, calling `render_template("dashboard.html")` will find and render `FRONTEND/templates/dashboard.html`. No additional wiring is needed — this works automatically once `template_folder` is set correctly.

---

### 4.2 Connect Flask to SQLite

Every model function that queries the database:

1. Calls `get_db_connection()` to open a connection to `BACKEND/banking.db`.
2. Executes a parameterised query using `?` placeholders (never string concatenation — that causes SQL injection).
3. Commits any writes.
4. Closes the connection when done.

The connection is opened and closed within each function call. There is no persistent connection pool needed at this scale.

---

### 4.3 Wire Form Submissions to Routes

Each HTML form must have:

- `method="post"` — sends data in the request body, not the URL.
- `action="/login"` (or the appropriate route URL) — tells the browser where to send the request.
- `name` attributes on every input — Flask reads form values using these names via `request.form["field_name"]`.

Template variables passed from Flask (e.g. `{{ balance }}`, `{{ error }}`) are rendered by Jinja2 when Flask calls `render_template()`. No JavaScript is needed for the core flows.

---

### 4.4 End-to-End Flow Verification

Before writing any tests, manually trace through the following sequence to confirm all layers are connected:

1. Start the Flask app.
2. Open `http://127.0.0.1:5000` — should display the login page.
3. Submit valid credentials — should redirect to the dashboard showing the correct balance.
4. Click Deposit — fill in an amount — submit — should redirect back to the dashboard with an updated balance and a success message.
5. Click Withdraw — fill in an amount within the balance — submit — dashboard balance decreases.
6. Click Logout — should return to the login page and clear the session.
7. Try navigating directly to `/dashboard` after logout — should redirect back to `/login`.

---

## 5. Validation Rules

### 5.1 Login Validation

Performed inside `authenticate_customer()` in the service layer:

| Rule                                          | Action on Failure                                                                                                      |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Username field must not be empty              | Return error: "Username is required"                                                                                   |
| Password field must not be empty              | Return error: "Password is required"                                                                                   |
| Username must exist in the database           | Return error: "Invalid username or password" (do not reveal which field is wrong — this prevents username enumeration) |
| Submitted password must match the stored hash | Return error: "Invalid username or password"                                                                           |

---

### 5.2 Balance Validation

Performed inside `get_dashboard_data()` and `process_withdrawal()`:

| Rule                                                      | Action on Failure                                                     |
| --------------------------------------------------------- | --------------------------------------------------------------------- |
| The customer ID in session must resolve to a real account | Log the anomaly; redirect to login with a session-cleared error       |
| Balance must be a numeric value in the database           | If for any reason balance is NULL, treat it as zero and log a warning |

---

### 5.3 Deposit Validation

Performed inside `process_deposit()` in the service layer:

| Rule                                                 | Action on Failure                                          |
| ---------------------------------------------------- | ---------------------------------------------------------- |
| Amount field must not be empty                       | Return error: "Please enter an amount"                     |
| Amount must be convertible to a number               | Return error: "Amount must be a number"                    |
| Amount must be greater than zero                     | Return error: "Deposit amount must be greater than zero"   |
| Amount must be a reasonable value (e.g. ≤ 1,000,000) | Return error: "Amount exceeds the maximum allowed deposit" |

---

### 5.4 Withdrawal Validation

Performed inside `process_withdrawal()` in the service layer:

| Rule                                       | Action on Failure                                           |
| ------------------------------------------ | ----------------------------------------------------------- |
| Amount field must not be empty             | Return error: "Please enter an amount"                      |
| Amount must be convertible to a number     | Return error: "Amount must be a number"                     |
| Amount must be greater than zero           | Return error: "Withdrawal amount must be greater than zero" |
| Amount must not exceed the current balance | Return error: "Insufficient funds. Your balance is £X.XX"   |

---

### 5.5 General Input Handling Principles

- All validation happens in the **service layer**, not in the route or the template.
- Never trust data from `request.form` — always validate type, range, and presence before using a value.
- Use `try/except` when converting strings to floats so a non-numeric entry never causes an unhandled exception.
- Return validation errors as strings inside a result object so the route can pass them to the template without modification.

---

## 6. Testing

### 6.1 Unit Tests (services layer)

Create test files inside `tests/`. Prefix file names with `test_` so pytest discovers them automatically (e.g. `test_services.py`).

**What to test:**

- `authenticate_customer()` — test with valid credentials, wrong password, and non-existent username.
- `process_deposit()` — test with a positive amount, zero, a negative number, and a non-numeric string.
- `process_withdrawal()` — test with a valid amount, an amount equal to the balance (edge case), an amount exceeding the balance, and a non-numeric string.

**How to isolate from the real database:**

Use Python's built-in `unittest.mock.patch` to replace the model functions (`get_customer_by_username`, `get_balance`, `update_balance`) with mock versions. The service tests then run without touching the database at all.

---

### 6.2 Integration Tests (routes layer)

Create `test_routes.py`. Use Flask's built-in test client, which lets you make HTTP requests against the app in-process without a real browser or server.

**How to set up:**

Configure the Flask app in test mode (`TESTING = True`) and point it at an in-memory SQLite database (`":memory:"`) so tests do not write to the real `banking.db`.

**What to test:**

| Scenario                               | Expected Outcome                                         |
| -------------------------------------- | -------------------------------------------------------- |
| GET `/login`                           | Returns HTTP 200, login page rendered                    |
| POST `/login` with valid credentials   | Returns HTTP 302, redirects to `/dashboard`              |
| POST `/login` with wrong password      | Returns HTTP 200, login page with error message          |
| GET `/dashboard` without session       | Returns HTTP 302, redirects to `/login`                  |
| GET `/dashboard` with valid session    | Returns HTTP 200, balance visible in response            |
| POST `/deposit` with valid amount      | Returns HTTP 302, redirects to `/dashboard`              |
| POST `/deposit` with zero amount       | Returns HTTP 200, deposit page with error                |
| POST `/withdraw` with amount > balance | Returns HTTP 200, withdraw page with error               |
| GET `/logout`                          | Returns HTTP 302, redirects to `/login`, session cleared |

---

### 6.3 Manual Testing Checklist

Use this checklist to verify the application works end-to-end before any review:

**Authentication**

- [ ] Login with correct credentials succeeds and lands on dashboard.
- [ ] Login with wrong password shows an error on the login page.
- [ ] Login with an unknown username shows an error.
- [ ] Visiting `/dashboard` when not logged in redirects to `/login`.
- [ ] Logging out clears the session and redirects to `/login`.
- [ ] After logout, pressing the browser Back button and landing on `/dashboard` redirects to `/login`.

**Dashboard**

- [ ] Dashboard displays the correct balance for the logged-in customer.
- [ ] Dashboard shows the customer's name.
- [ ] Deposit and Withdraw links navigate to the correct forms.

**Deposit**

- [ ] A valid deposit amount updates the balance on the dashboard.
- [ ] Submitting zero shows a validation error.
- [ ] Submitting a negative number shows a validation error.
- [ ] Submitting text (e.g. "abc") shows a validation error.

**Withdrawal**

- [ ] A valid withdrawal amount decreases the balance on the dashboard.
- [ ] Submitting an amount greater than the balance shows an "Insufficient funds" error.
- [ ] Submitting zero shows a validation error.

**Responsiveness**

- [ ] All pages render cleanly on a narrow (mobile) browser window.

---

## 7. Deployment

### 7.1 Run Locally

To start the application on a development machine:

1. Open a terminal and navigate to the `BACKEND/` folder.
2. Activate the virtual environment (`source venv/bin/activate` on Mac/Linux or `venv\Scripts\activate` on Windows).
3. Run `python app.py`.
4. Flask will print the local URL — open `http://127.0.0.1:5000` in a browser.
5. The database (`banking.db`) is created automatically on first run with the seed customer datag.
6. To stop the server, press `Ctrl + C` in the terminal.

> **Tip:** With `debug=True` set in `app.py`, Flask automatically reloads when you save a file. You do not need to restart the server after every code change during development.

---

### 7.2 Production Considerations

The development server built into Flask (`app.run()`) is not suitable for production. The following changes would be needed before deploying to a real environment:

| Concern                | Development Approach          | Production Approach                                              |
| ---------------------- | ----------------------------- | ---------------------------------------------------------------- |
| **Web server**         | Flask built-in (`app.run()`)  | WSGI server such as Gunicorn or uWSGI                            |
| **Secret key**         | Hard-coded string in `app.py` | Random secret loaded from an environment variable                |
| **Database**           | SQLite file on disk           | PostgreSQL or MySQL with connection pooling                      |
| **Debug mode**         | `debug=True`                  | `debug=False` — never expose the debugger publicly               |
| **HTTPS**              | Not configured                | TLS certificate via Nginx reverse proxy or a cloud load balancer |
| **Static files**       | Served by Flask               | Served by Nginx or a CDN for performance                         |
| **Environment config** | Inline in `app.py`            | Separate config class or `.env` file loaded via `python-dotenv`  |

For this lab, none of the production steps are required — the goal is a working local application.

---

*Implementation guide complete. Proceed to the full application build using this document as the reference for each layer.*
