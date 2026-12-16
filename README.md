# Expense Tracker API

A RESTful backend API for managing personal expenses, built with Python, FastAPI, PostgreSQL and SQLAlchemy.

## Features

- User registration and login
- Secure password hashing using Argon2
- JWT-based authentication
- Expense CRUD operations
- Category and date filtering
- Pagination
- Monthly expense summaries
- User-specific data access
- Database migrations using Alembic
- Docker Compose for PostgreSQL
- 10 automated tests using Pytest

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | REST API framework |
| PostgreSQL | Relational database |
| SQLAlchemy | ORM |
| Alembic | Database migrations |
| Pydantic | Data validation |
| PyJWT | Authentication |
| Argon2 | Password hashing |
| Docker | Database environment |
| Pytest | Automated testing |

## Local Setup (PowerShell)

### 1. Clone the repository

```powershell
git clone https://github.com/sumit-maurya-dev/expense-tracker-api.git
cd expense-tracker-api
```

### 2. Create a virtual environment

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Generate a random secret key:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Set the generated value as `SECRET_KEY` in your local `.env` file. Ensure the database credentials match the PostgreSQL configuration.

### 5. Start PostgreSQL

```powershell
docker compose up -d db
```

Wait until the database is ready.

### 6. Apply database migrations

```powershell
alembic upgrade head
```

### 7. Start the application

```powershell
uvicorn app.main:app --reload
```

Interactive API documentation: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/auth/register` | Register a user |
| POST | `/api/v1/auth/login` | Obtain JWT access token |
| POST | `/api/v1/expenses` | Create an expense |
| GET | `/api/v1/expenses` | List and filter expenses |
| GET | `/api/v1/expenses/{id}` | Retrieve an expense |
| PATCH | `/api/v1/expenses/{id}` | Update an expense |
| DELETE | `/api/v1/expenses/{id}` | Delete an expense |
| GET | `/api/v1/expenses/summary/monthly` | Monthly expense summary |

## Authentication

1. Register a user.
2. Log in to receive an access token.
3. Click Authorize in Swagger UI.
4. Enter the access token.
5. Access protected expense endpoints.

Each user can only access and modify their own expenses.

## Testing

With PostgreSQL running and migrations applied, execute:

```powershell
python -m pytest -v
```

Tested functionality includes:

- Registration and login
- Duplicate registration
- Invalid login credentials
- Unauthorized access
- Invalid JWT tokens
- Expense CRUD operations
- Monthly expense summaries
- User data isolation
- Invalid expense updates
- API health check

Latest verified result: **10 passed**.

## Security

- Passwords are hashed using Argon2.
- JWT access tokens expire after 30 minutes by default.
- Expense operations are scoped to authenticated users.
- Request data is validated using Pydantic.
- Secrets are managed through environment variables.

## Project Purpose

This project demonstrates REST API development, relational database integration, authentication, authorization, database migrations and automated backend testing.

It is a portfolio project and has not undergone a production security audit.