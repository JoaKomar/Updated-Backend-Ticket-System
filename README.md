# Ticket System API

[![Tests](https://github.com/JoaKomar/Updated-Backend-Ticket-System/actions/workflows/tests.yml/badge.svg)](https://github.com/JoaKomar/Updated-Backend-Ticket-System/actions/workflows/tests.yml)

REST API for managing support tickets, built with **Python, FastAPI, SQLAlchemy and PostgreSQL**.

Users can register, log in, create and manage tickets, add comments, and access resources according to their role. Authentication is handled with JWT.

This is an updated version of my first project, **Backend-Ticket-System**.

## Features

- User registration and login.
- JWT authentication (Bearer token) and password hashing with bcrypt.
- Role-based authorization: `user` and `admin`.
- Ticket creation, retrieval, updating and soft deletion.
- Ticket status management (`pending`, `in_process`, `completed`) by admins.
- Comments associated with tickets, also with soft deletion.
- Ticket filtering by title and pagination (`offset` and `limit`).
- Input validation with Pydantic.
- Interactive documentation with Swagger UI.
- Health check endpoint (`/health`).
- Docker Compose setup with PostgreSQL and healthchecks.
- Automated tests with Pytest, run on every push with GitHub Actions.

## Access Control

| Action | User | Admin |
|---|---|---|
| View own tickets | Yes | Yes |
| View other users' tickets | No | Yes |
| View soft-deleted tickets | No | Yes |
| Create tickets | Yes | Yes |
| Update tickets | Own tickets | All tickets |
| Change ticket status | No | Yes |
| Delete tickets | No | Yes |
| Delete comments | No | Yes |

Requesting a ticket or comment that belongs to someone else returns `404` instead of `403`, so the API does not reveal that the resource exists.

## Tech Stack

| Area | Technology |
|---|---|
| Language | Python 3.12 |
| Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Authentication | JWT (python-jose) |
| Password hashing | bcrypt |
| Validation | Pydantic |
| Containers | Docker and Docker Compose |
| Testing | Pytest and HTTPX |
| CI | GitHub Actions |

## Project Structure

```text
.
├── .github/workflows/   # CI pipeline (tests)
├── app/
│   ├── auth/            # JWT and password hashing
│   ├── config/          # Environment variables
│   ├── database/        # Database connection and sessions
│   ├── exceptions/      # Custom exceptions
│   ├── models/          # SQLAlchemy models
│   ├── routers/         # API endpoints
│   ├── schemas/         # Pydantic schemas
│   ├── services/        # Reusable business logic
│   └── main.py          # Application entry point
├── scripts/
│   └── create_admin.py  # Creates an admin user
├── tests/               # Automated tests
├── .env.example
├── compose.yaml
├── Dockerfile
└── requirements.txt
```

## Getting Started

**Live demo:** https://ticket-system-api-jy08.onrender.com/docs

> Hosted on a free tier. The first request after inactivity may take about a minute.

### Option 1: Docker Compose

Requirements: Docker and Docker Compose.

```bash
git clone https://github.com/JoaKomar/Updated-Backend-Ticket-System.git
cd Updated-Backend-Ticket-System
cp .env.example .env
```

Edit `.env` and replace the example values with your own credentials and secret key. You can generate a secret key with:

```bash
openssl rand -hex 32
```

Build and start the containers:

```bash
docker compose up --build
```

The API will be available at http://localhost:8000/docs.

Useful commands:

```bash
docker compose down        # stop the containers
docker compose down -v     # stop and delete the database volume (deletes all data)
```

### Option 2: Local setup

Requirements: Python 3.12 and a running PostgreSQL server.

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Set `DATABASE_URL` in `.env` to your local PostgreSQL connection string, then run:

```bash
uvicorn app.main:app --reload
```

The API will be available at http://127.0.0.1:8000/docs.

### Creating an admin user

Registration always creates users with the `user` role. To create an admin, run the script from the project root:

```bash
# Local setup
python -m scripts.create_admin

# Docker Compose
docker compose exec api python -m scripts.create_admin
```

## Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string (local setup; Docker Compose builds its own) |
| `TEST_DATABASE_URL` | Connection string of a separate database used only by the tests |
| `ALGORITHM` | Algorithm used to sign JWTs (e.g. `HS256`) |
| `SECRET_KEY_TOKEN` | Secret key used to sign tokens |
| `POSTGRES_USER` | PostgreSQL username (Docker Compose) |
| `POSTGRES_PASSWORD` | PostgreSQL password (Docker Compose) |
| `POSTGRES_DB` | PostgreSQL database name (Docker Compose) |

Never commit your real `.env` file. Use `.env.example` as a template.

## API Endpoints

### Health

| Method | Route | Description | Access |
|---|---|---|---|
| GET | `/health` | Check that the API is running | Public |

### Authentication

| Method | Route | Description | Access |
|---|---|---|---|
| POST | `/auth/register` | Register a user | Public |
| POST | `/auth/login` | Log in and get a token | Public |

### Tickets

| Method | Route | Description | Access |
|---|---|---|---|
| GET | `/tickets/me` | Get own profile | Authenticated user |
| POST | `/tickets/` | Create a ticket | Authenticated user |
| GET | `/tickets/` | List tickets | Authenticated user |
| GET | `/tickets/{ticket_id}` | Retrieve a ticket | Owner or admin |
| PUT | `/tickets/{ticket_id}` | Update title and description | Owner or admin |
| PATCH | `/tickets/status/{ticket_id}` | Update ticket status | Admin |
| DELETE | `/tickets/{ticket_id}` | Soft-delete a ticket | Admin |
| POST | `/tickets/{ticket_id}/comments` | Add a comment to a ticket | Ticket owner or admin |

The ticket listing accepts these query parameters:

- `title`: filter tickets by title (case-insensitive, partial match).
- `offset`: number of records to skip (default `0`).
- `limit`: maximum number of records to return (default `20`, maximum `100`).

Regular users only see their own, non-deleted tickets. Admins see all tickets, including soft-deleted ones.

### Comments

To add a comment, use `POST /tickets/{ticket_id}/comments` (listed under Tickets). The routes below work with an existing comment.

| Method | Route | Description | Access |
|---|---|---|---|
| GET | `/comments/{comment_id}` | Retrieve a comment | Author or admin |
| PUT | `/comments/{comment_id}` | Update a comment | Author or admin |
| DELETE | `/comments/{comment_id}` | Soft-delete a comment | Admin |

## Authentication in Swagger UI

1. Register a user with `POST /auth/register`.
2. Log in with `POST /auth/login`.
3. Copy the `access_token` value.
4. Click **Authorize** and paste the token.

Protected endpoints will then work according to your role.

## Testing

The tests use a **separate database**, so they never touch your development data.

1. Create the test database (for example, `ticket_system_test`) in your PostgreSQL server.
2. Set `TEST_DATABASE_URL` in `.env` to point to it.
3. Run the tests from the project root:

```bash
python -m pytest -v
```

If `TEST_DATABASE_URL` is not set, the tests stop with an error instead of running against the development database.

The same tests run automatically on every push through GitHub Actions, using a temporary PostgreSQL service.

## Author

**Joaquín**

GitHub: [@JoaKomar](https://github.com/JoaKomar)