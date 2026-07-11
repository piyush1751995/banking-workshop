# Banking Web Application — Implementation Plan

> **Planning document only.** No code, SQL, API contracts or implementation steps are included.

---

## 1. Solution Overview

### Objective

Build a lightweight, browser-based banking application that allows registered customers to securely log in, view their account balance, and perform basic transactions (deposit and withdrawal) through a clean, responsive interface.

### Scope

| In Scope | Out of Scope |
|---|---|
| Customer login and logout | User self-registration |
| View current account balance | Multi-account / joint accounts |
| Deposit funds | Transfers between accounts |
| Withdraw funds | Admin / back-office portal |
| Session management | Payment gateway integration |
| Input validation | Notifications / email alerts |

### Users

| User Type | Description |
|---|---|
| **Customer** | The sole end-user role. An existing account holder who authenticates and manages their own account. |

### Functional Requirements

1. A customer must be able to log in using a username and password.
2. An authenticated customer must be presented with a dashboard showing their current balance.
3. An authenticated customer must be able to deposit a positive monetary amount.
4. An authenticated customer must be able to withdraw a monetary amount that does not exceed their current balance.
5. An authenticated customer must be able to log out, ending their session.
6. Unauthenticated access to any protected page must redirect to the login page.

### Non-Functional Requirements

| Category | Requirement |
|---|---|
| **Security** | Passwords must be stored hashed; sessions must be server-side and invalidated on logout |
| **Usability** | All pages must be responsive and render correctly on desktop and mobile (Bootstrap) |
| **Reliability** | The application must handle invalid inputs gracefully and display user-friendly error messages |
| **Maintainability** | Clear separation of frontend, backend and database layers |
| **Portability** | Runs locally with a single command; no external infrastructure required |

### Assumptions

- A small set of pre-seeded customer accounts exists in the database (no self-registration flow needed).
- SQLite is sufficient for this single-user-session lab environment; no concurrency or high-availability concerns.
- The application runs on `localhost`; HTTPS and production hardening are out of scope.
- Bootstrap is loaded via CDN; no build toolchain (Webpack, npm) is required for the frontend.
- A Python virtual environment is used to isolate backend dependencies.

---

## 2. High-Level Architecture

### Architecture Diagram

```
┌──────────────────────────────────────────────────────┐
│                     BROWSER                          │
│                                                      │
│   ┌────────────┐  ┌──────────────┐  ┌─────────────┐ │
│   │ login.html │  │dashboard.html│  │ forms (dep/ │ │
│   │            │  │              │  │  wdraw).html│ │
│   └─────┬──────┘  └──────┬───────┘  └──────┬──────┘ │
│         │  (HTTP form     │  (fetch/redirect)│        │
└─────────┼─────────────────┼─────────────────┼────────┘
          │                 │                 │
          ▼                 ▼                 ▼
┌─────────────────────────────────────────────────────┐
│                  FLASK BACKEND                       │
│                                                      │
│  ┌───────────┐  ┌───────────┐  ┌──────────────────┐ │
│  │   Auth    │  │ Dashboard │  │   Transaction    │ │
│  │  Module   │  │  Module   │  │     Module       │ │
│  └─────┬─────┘  └─────┬─────┘  └────────┬─────────┘ │
│        │              │                  │            │
│        └──────────────┴──────────────────┘            │
│                       │                               │
│              ┌────────▼────────┐                      │
│              │  Data Access    │                      │
│              │    Layer        │                      │
│              └────────┬────────┘                      │
└───────────────────────┼─────────────────────────────┘
                        │
                        ▼
          ┌─────────────────────────┐
          │       SQLite DB         │
          │  (banking.db — stored   │
          │   inside BACKEND/)      │
          └─────────────────────────┘
```

### Frontend → Backend → Database Interaction

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | HTML + Bootstrap | Renders pages; submits form data via HTTP POST; displays responses |
| Backend | Python Flask | Receives requests, validates input, manages sessions, executes business logic, reads/writes data |
| Database | SQLite | Persists customer credentials and account balance; queried exclusively by the backend |

### Request Lifecycle

1. **Browser** submits a form (e.g. login credentials, deposit amount) via HTTP POST.
2. **Flask route** receives the request and calls the relevant service/controller function.
3. **Service layer** validates input and enforces business rules.
4. **Data access layer** reads or updates the SQLite database.
5. **Flask route** builds a response — either a redirect (on success) or a re-rendered template with an error message (on failure).
6. **Browser** renders the updated HTML page received from Flask.

---

## 3. Component Design

### Frontend Responsibilities

- Render the **login page** with a username/password form.
- Render the **dashboard page** displaying the customer's current balance and navigation links.
- Render the **deposit form** allowing the customer to enter a positive amount.
- Render the **withdrawal form** allowing the customer to enter an amount bounded by their balance.
- Display **success and error feedback** messages returned from the backend.
- Apply **Bootstrap** classes for responsive layout, buttons, alerts and form styling.
- Perform **no business logic** — all validation lives in the backend.

### Backend Responsibilities

- Expose **Flask routes** for login, logout, dashboard, deposit and withdraw.
- Enforce **authentication guards** on all routes except login, redirecting unauthenticated requests.
- Manage **server-side sessions** to track the logged-in customer.
- Validate all **form inputs** (non-empty, correct data types, sufficient balance for withdrawals).
- Delegate **data read/write operations** to the data access layer.
- Return **rendered HTML templates** or **redirects** based on operation outcome.

### Database Responsibilities

- Persist **customer account records** (identity and hashed password).
- Persist the **current account balance** per customer.
- Serve as the **single source of truth** for all financial data.
- All access is mediated by the Flask backend — the frontend never talks to the database directly.

---

## 4. Folder Structure

```
banking-workshop/
│
├── FRONTEND/                   # All HTML pages and static assets
│   ├── templates/              # Jinja2 HTML templates served by Flask
│   │   ├── login.html          # Login page
│   │   ├── dashboard.html      # Customer dashboard (balance + navigation)
│   │   ├── deposit.html        # Deposit funds form
│   │   └── withdraw.html       # Withdraw funds form
│   └── static/                 # CSS overrides, images (Bootstrap via CDN)
│
├── BACKEND/                    # Flask application and database
│   ├── app.py                  # Flask app entry point; registers all routes
│   ├── routes/                 # Route handlers (one file per feature area)
│   ├── services/               # Business logic and validation
│   ├── models/                 # Data access layer (SQLite queries)
│   ├── banking.db              # SQLite database file (auto-created at first run)
│   └── requirements.txt        # Python dependencies
│
└── tests/                      # Pytest unit and integration tests
```

### Folder Responsibility Summary

| Folder / File | Responsibility |
|---|---|
| `FRONTEND/templates/` | HTML views rendered by Flask's template engine |
| `FRONTEND/static/` | Local static assets (custom CSS if needed) |
| `BACKEND/app.py` | App factory, config, and blueprint registration |
| `BACKEND/routes/` | HTTP route definitions — map URLs to controller actions |
| `BACKEND/services/` | Business logic — validation, balance calculations, transaction rules |
| `BACKEND/models/` | Database interaction — all raw SQL queries against SQLite |
| `BACKEND/banking.db` | SQLite database file — created and managed by the backend |
| `BACKEND/requirements.txt` | Pinned Python package list for the virtual environment |
| `tests/` | Automated test suite (unit + integration) |

---

## 5. Module Breakdown

### Authentication Module

**Goal:** Verify customer identity and control access to protected pages.

- Login form submission → username/password lookup → session creation on success.
- All protected routes check for a valid session before proceeding.
- Logout destroys the session and redirects to the login page.

### Dashboard Module

**Goal:** Provide the customer with an overview of their account after login.

- Reads the current balance from the database using the session's customer ID.
- Displays balance and navigation links to deposit and withdraw.
- Acts as the central hub the customer lands on after login.

### Account Management Module

**Goal:** Display and maintain the customer's account state.

- Owned by the dashboard and transaction modules — there is no separate UI.
- Responsible for reading account data and ensuring state consistency before and after transactions.

### Transactions Module

**Goal:** Allow the customer to modify their balance through deposits and withdrawals.

- **Deposit flow:** Validate amount > 0 → add to balance → confirm and redirect to dashboard.
- **Withdrawal flow:** Validate amount > 0 and amount ≤ current balance → subtract from balance → confirm and redirect to dashboard.
- Any validation failure returns the form with an error message; the balance is not modified.

---

## 6. Implementation Roadmap

### Development Phases

| Phase | Description | Key Deliverables |
|---|---|---|
| **Phase 1 — Foundation** | Project scaffolding and environment setup | Virtual env, `requirements.txt`, `app.py` entry point, folder structure created |
| **Phase 2 — Database Layer** | SQLite setup and data access layer | Database initialised with seed data, model functions for read/write operations |
| **Phase 3 — Backend Core** | Flask routes and business logic | Auth routes, dashboard route, deposit and withdraw routes, session management |
| **Phase 4 — Frontend** | HTML templates with Bootstrap | Login, dashboard, deposit and withdraw pages wired to Flask routes |
| **Phase 5 — Integration** | End-to-end connection and validation | Full login-to-logout flow working locally, input validation active |
| **Phase 6 — Testing** | Automated test coverage | Pytest unit tests for services, integration tests for routes |
| **Phase 7 — Review** | Final checks and cleanup | Code review, error handling verified, README updated |

### Estimated Effort

| Phase | Relative Effort |
|---|---|
| Phase 1 — Foundation | Low |
| Phase 2 — Database Layer | Medium |
| Phase 3 — Backend Core | High |
| Phase 4 — Frontend | Medium |
| Phase 5 — Integration | Medium |
| Phase 6 — Testing | Medium |
| Phase 7 — Review | Low |

### Dependencies

```
Phase 1 (Foundation)
    └── Phase 2 (Database Layer)
            └── Phase 3 (Backend Core)
                    ├── Phase 4 (Frontend)
                    └── Phase 5 (Integration)
                                └── Phase 6 (Testing)
                                            └── Phase 7 (Review)
```

- **Phase 3 depends on Phase 2** — routes cannot be implemented without a working data access layer.
- **Phase 4 depends on Phase 3** — templates cannot be finalised until route URLs and response structures are known.
- **Phase 5 depends on both Phase 3 and Phase 4** — integration requires both layers to be in place.
- **Phase 6 depends on Phase 5** — tests verify the integrated system end-to-end.

---

*This document covers planning only. Proceed to `STEP_BY_STEP_IMPLEMENTATION_GUIDE.md` for detailed implementation instructions.*
