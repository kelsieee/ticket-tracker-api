# Ticket Tracker API

[![CI](https://github.com/kelsieee/ticket-tracker-api/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kelsieee/ticket-tracker-api/actions/workflows/ci.yml)

A backend REST API for managing support tickets, built with FastAPI and PostgreSQL. It has JWT authentication, role-based access (only admins can delete tickets), a raw-SQL stats endpoint, automated tests, CI, and a Docker deployment on Render.

**Live demo:** https://ticket-tracker-api-0riw.onrender.com/docs

> The demo runs on Render's free tier, so it sleeps after 15 minutes without traffic. The first request after a pause can take up to a minute to respond.

> Live demo uses a free Render database that expires after 30 days, so the link may be down. To run it yourself: docker compose up -d db, then uvicorn app.main:app.

## Tech Stack

- **Python 3.14**, **FastAPI**
- **PostgreSQL 16** with **SQLAlchemy 2** and **Alembic** migrations
- **JWT** authentication with **argon2** password hashing
- **Pydantic** for validation
- **pytest** for testing, **ruff** for linting
- **Docker** and docker compose
- **GitHub Actions** CI, deployed on **Render**

## Features

- Create, read, update and delete tickets, with filtering and pagination
- Comments on tickets, and users
- Register and log in with a hashed password; the API returns a JWT access token
- Roles: every user is a `user`; only an `admin` can delete tickets (401 if not logged in, 403 if not an admin)
- Closing a ticket records `resolved_at`; reopening clears it
- `GET /stats` runs raw SQL to return ticket counts by status and the average resolution time in hours
- A CSV importer script (`scripts/import_tickets.py`) that cleans and validates ticket rows (trims whitespace, normalises status and priority, skips invalid rows and duplicate titles) and prints a summary
- 35 automated tests running against a separate test database

- CI runs ruff and pytest on every push
## Architecture

**What happens when someone calls the API:**

```mermaid
flowchart LR
    client["Client<br/>Swagger, curl, a front end"] -->|"HTTPS request"| api["FastAPI app<br/>routes + Pydantic validation"]
    api -->|"Depends"| auth["Auth<br/>JWT check and roles"]
    api -->|"SQLAlchemy"| db[("PostgreSQL 16")]
    auth -->|"load user"| db
```

**How a change reaches production:**

```mermaid
flowchart LR
    dev["Developer"] -->|"push branch"| ci["GitHub Actions<br/>ruff + pytest"]
    ci -->|"green: merge PR"| main["main branch"]
    main -->|"auto-deploy"| render["Render<br/>Docker container<br/>runs start.sh"]
    render --> rdb[("Render PostgreSQL")]
```

## API Overview

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | none | Create an account |
| POST | `/auth/login` | none | Log in (form field `username` is the email) and receive a token |
| GET | `/auth/me` | token | Current user |
| GET | `/tickets` | none | List tickets (filtering and pagination) |
| POST | `/tickets` | none | Create a ticket |
| GET | `/tickets/{id}` | none | Get one ticket |
| PATCH | `/tickets/{id}` | none | Update a ticket |
| DELETE | `/tickets/{id}` | **admin** | Delete a ticket |
| GET | `/stats` | none | Counts by status and average resolution hours |

Comment and user endpoints are listed in the interactive docs at `/docs`.

## Project Structure

```text
ticket-tracker-api/
├── app/
│   ├── main.py            # routes and app setup
│   ├── models.py          # SQLAlchemy tables (User, Ticket, Comment)
│   ├── schemas.py         # Pydantic request/response models
│   ├── database.py        # engine, session, DATABASE_URL
│   └── security.py        # password hashing, JWT, auth dependencies
├── alembic/               # database migrations
├── alembic.ini
├── scripts/
│   └── import_tickets.py  # cleans and validates tickets from a CSV
├── data/
│   └── sample_tickets.csv # sample input for the importer
├── tests/
│   ├── conftest.py        # fixtures: test client, test database, auth headers
│   ├── test_tickets.py    # API tests
│   ├── test_schemas.py    # schema validation tests
│   └── test_importer.py   # importer cleaning-logic tests
├── .github/workflows/ci.yml   # ruff + pytest on every push
├── Dockerfile
├── docker-compose.yml     # Postgres + API for local use
├── start.sh               # runs migrations, then starts the server (used on Render)
├── requirements.txt       # runtime dependencies
├── requirements-dev.txt   # runtime + pytest, httpx, ruff
├── pyproject.toml         # ruff and pytest settings
└── README.md
```

## Getting Started

### Option 1: Docker (easiest)

```bash
git clone https://github.com/kelsieee/ticket-tracker-api.git
cd ticket-tracker-api
docker compose up --build
```

This starts PostgreSQL and the API, and applies the migrations automatically. Open http://localhost:8000/docs.

### Option 2: Python on your machine

1. Clone and enter the project:

```bash
git clone https://github.com/kelsieee/ticket-tracker-api.git
cd ticket-tracker-api
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\Activate.ps1       # Windows PowerShell
```

3. Install dependencies:

```bash
pip install -r requirements-dev.txt
```

4. Start the database (Postgres is published on port 5440):

```bash
docker compose up -d db
```

5. Apply migrations and run the API:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Configuration

Settings come from environment variables, with local-development defaults:

| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | Database connection string | local Postgres on port 5440 |
| `SECRET_KEY` | Signs JWT tokens | a dev-only value |
| `TEST_DATABASE_URL` | Database used by the tests | local `tickets_test` database |

**In production, always set a real `SECRET_KEY`.** Generate one with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Making an admin

There is deliberately no API endpoint to promote a user to admin. Do it directly in the database:

```sql
UPDATE users SET role = 'admin' WHERE email = 'you@example.com';
```

The role is read from the database on every request, so the change applies immediately without logging in again.

## Importing Tickets from CSV

`scripts/import_tickets.py` reads a CSV of tickets, cleans each row, validates it against the same `TicketCreate` schema the API uses, and prints a summary. It does not write to the database.

Run it from the project root:

```bash
python -m scripts.import_tickets data/sample_tickets.csv
```

What it does to each row:

- trims whitespace and lowercases `status` and `priority`
- maps aliases such as `in progress` and `wip` to `in_progress`
- treats blank cells as "not provided", so the schema defaults apply
- skips rows that fail validation
- skips duplicate titles, ignoring case

Example output:

```text
Rows read: 10
Invalid rows skipped: 2
Duplicates skipped: 1
Tickets loaded: 7
```

## Database Models

| Model | Description |
|---|---|
| User | Name, email, hashed password, role (`user` or `admin`) |
| Ticket | Title, description, status (`open`, `in_progress`, `closed`), client, `created_at`, `resolved_at` |
| Comment | A comment attached to a ticket |

Schema changes are managed with Alembic. After changing `app/models.py`:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

## Testing

Tests run against a separate `tickets_test` database so they never touch your development data.

First time only, create the test database (with the Postgres container running):

```bash
docker compose exec db createdb -U tickets tickets_test
```

Then run:

```bash
pytest -v
```

The 35 tests cover the API (creating, reading, updating and deleting tickets, filtering and pagination, the 401/403/204 rules for deleting, `resolved_at`, `/stats`), schema validation, registration and login, and the CSV importer's cleaning logic.

## Code Quality

Type hints are used throughout, and ruff enforces them (rules E, F, I and ANN).

```bash
ruff check .          # lint
ruff check . --fix    # auto-fix what is safe
```

GitHub Actions runs `ruff check .` and `pytest` against a Postgres service on every push.

## Design decisions

| Decision | Why | Trade-off |
| --- | --- | --- |
| PostgreSQL, not SQLite | A real server database, closer to production | Needs a running database (Docker compose) |
| Separate Pydantic schemas and SQLAlchemy models | Controls what enters and leaves the API, and keeps `hashed_password` out of responses | More classes to keep in step |
| Alembic migrations | Table changes are recorded and repeatable on any database | One extra step after every model change |
| Role read from the database on each request | Promoting or demoting a user takes effect immediately | One extra query per protected request |
| No API endpoint to promote admins | Such an endpoint would itself need protecting, so promotion is a deliberate database action | Promoting needs database access |
| JWT with a 30-minute expiry | Stateless: no session table | A token cannot be revoked before it expires |
| Raw SQL for `/stats` | Aggregations are clearer in SQL | Less portable, and not checked by Python |
| `start.sh` on Render | Render does not run commands through a shell | One extra file to maintain |

## Deployment

The API is deployed on Render as a Docker web service, with a Render PostgreSQL database in the same region.

- Render builds the `Dockerfile` and runs `sh start.sh`, which applies migrations and then starts the server on the port Render provides.
- `DATABASE_URL` (using the `postgresql+psycopg://` prefix) and `SECRET_KEY` are set as environment variables in the Render dashboard, never in code.
- Free-tier limits: the web service sleeps after 15 minutes of inactivity, and the free database expires 30 days after creation.
