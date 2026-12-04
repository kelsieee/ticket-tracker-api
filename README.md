# Ticket Tracker API

A RESTful API for managing users, support tickets, and comments, built with Python.

## Tech Stack

- **Language:** Python
- **API Framework:** FastAPI
- **Database ORM:** SQLAlchemy
- **Data Validation:** Pydantic
- **Testing:** Pytest
- **Linting & Formatting:** Ruff

## Project Structure

```text
ticket-tracker-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── database.py
│
├── tests/
│   ├── __init__.py
│   ├── test_schemas.py
│   └── test_importer.py
│
├── requirements.txt
├── pyproject.toml
├── README.md
└── .gitignore
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ticket-tracker-api.git
cd ticket-tracker-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows PowerShell:**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
uvicorn app.main:app --reload
```

API documentation:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Database Models

The application uses SQLAlchemy to define three primary database models:

| Model | Description |
|---|---|
| User | Stores user information |
| Ticket | Stores support ticket details and status |
| Comment | Stores comments associated with tickets |

Pydantic schemas handle input validation and API response serialization.

## Testing

Automated tests are written using `pytest`.

Run all tests:

```bash
pytest -v
```

Test coverage includes:

- Schema validation
- Valid and invalid ticket creation
- Required field validation
- Data type validation
- Importer cleaning logic
- Missing or malformed input
- Regular expression validation
- File processing edge cases

**Target:** At least 10 automated tests.

## Code Quality

Type hints are used throughout the codebase.

Ruff is used for linting and formatting.

Run linting:

```bash
ruff check .
```

Automatically fix lint issues:

```bash
ruff check . --fix
```

Format code:

```bash
ruff format .
```
 