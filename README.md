# Project Management API

A containerized, production-ready RESTful API for project and task management, featuring JWT-based authentication, PostgreSQL persistence via SQLAlchemy ORM, and a clean Repository-pattern architecture.

## Description

This service is the backend for a multi-user project management application. Users register and log in to receive a JWT, then create **projects** and track **tasks** within them. Every resource is scoped to its owner — a user can only see and modify their own projects and tasks. The application is fully containerized with Docker and Docker Compose for a one-command setup.

## Features

- 🔐 **JWT Authentication** — secure registration and login with bcrypt password hashing
- 📁 **Project Management** — full CRUD with strict per-user ownership
- ✅ **Task Tracking** — tasks nested under projects with `TODO` / `IN_PROGRESS` / `DONE` status
- 🏗️ **Layered / Clean Architecture** — API → Service (business logic) → Repository (data access) → ORM
- 🗃️ **Repository Pattern** — abstracts all DB access behind `UserRepository`, `ProjectRepository`, `TaskRepository`
- 🧪 **Unit + Integration Tests** — service layer tested in isolation (mocked repos); API tested end-to-end (FastAPI `TestClient`)
- 🐳 **Dockerized** — API + PostgreSQL orchestrated via Docker Compose, with healthchecks and automatic DB seeding
- ⚠️ **Centralized Error Handling** — consistent JSON error shape and correct HTTP status codes everywhere
- ✏️ **Input Validation** — Pydantic schemas validate every request body

## Tech Stack

| Layer | Technology |
|---|---|
| Language / Framework | Python 3.11, FastAPI |
| ORM | SQLAlchemy 2.0 |
| Database | PostgreSQL 15 (SQLite in-memory for tests) |
| Auth | JWT (`python-jose`) + bcrypt (`passlib`) |
| Validation | Pydantic v2 |
| Testing | Pytest, FastAPI TestClient |
| Containerization | Docker, Docker Compose |

## Architecture

```mermaid
flowchart TB
    Client["Client<br/>(Postman / Insomnia / Frontend)"]

    subgraph Docker["Docker Compose Network"]
        subgraph APIContainer["API Container"]
            Router["API Layer<br/>(auth.py / projects.py / tasks.py)"]
            Service["Service Layer<br/>(business logic + authorization)"]
            Repo["Repository Layer<br/>(UserRepo / ProjectRepo / TaskRepo)"]
            ORM["SQLAlchemy ORM<br/>(models.py)"]
            Security["core/security.py<br/>(JWT + bcrypt)"]

            Router --> Service
            Service --> Repo
            Repo --> ORM
            Router -. validates token .-> Security
            Service -. hashes / verifies .-> Security
        end

        subgraph DBContainer["PostgreSQL Container"]
            DB[("PostgreSQL 15<br/>users / projects / tasks")]
        end

        ORM <--> DB
    end

    Client -- "HTTPS REST + JWT Bearer token" --> Router
    Router -- "JSON response" --> Client
```

### Request Flow

1. Client sends `POST /api/auth/login` with credentials.
2. `AuthService` verifies the bcrypt hash via `UserRepository` and issues a JWT (`core/security.py`).
3. Client includes `Authorization: Bearer <token>` on subsequent requests.
4. `get_current_user` dependency decodes the JWT and loads the `User` via `UserRepository`.
5. Route handlers delegate to `ProjectService` / `TaskService`, which enforce ownership rules before calling the corresponding `Repository`.
6. Repositories perform SQLAlchemy ORM operations against PostgreSQL and return domain objects.
7. Pydantic schemas serialize the response back to JSON.

## Folder Structure

```
.
├── src/
│   ├── api/                    # API layer — routes & request/response schemas
│   │   ├── auth.py             # /api/auth/register, /api/auth/login, /api/users/me
│   │   ├── projects.py         # /api/projects CRUD
│   │   ├── tasks.py            # /api/projects/{id}/tasks, /api/tasks/{id} CRUD
│   │   ├── schemas.py          # Pydantic request/response models
│   │   └── deps.py             # FastAPI dependency injection wiring
│   ├── core/
│   │   ├── config.py           # Settings loaded from environment variables
│   │   ├── security.py         # Password hashing, JWT creation/validation
│   │   └── exceptions.py       # Custom exceptions + centralized error handlers
│   ├── database/
│   │   ├── session.py          # SQLAlchemy engine, session factory, Base
│   │   ├── models.py           # ORM models: User, Project, Task
│   │   ├── repository.py       # Repository pattern: Abstract + concrete repos
│   │   └── init_db.py          # Table creation + idempotent DB seeding
│   ├── services/
│   │   ├── auth_service.py     # Registration, login, current-user resolution
│   │   ├── project_service.py  # Project CRUD + ownership enforcement
│   │   └── task_service.py     # Task CRUD + project-ownership enforcement
│   └── main.py                 # FastAPI app entry point
├── tests/
│   ├── unit/                   # Service-layer tests with mocked repositories
│   │   ├── test_auth_service.py
│   │   ├── test_project_service.py
│   │   └── test_task_service.py
│   └── integration/            # Full API tests via FastAPI TestClient + SQLite
│       ├── conftest.py
│       ├── test_api_auth.py
│       ├── test_api_projects.py
│       └── test_api_tasks.py
├── Dockerfile                  # API service image
├── docker-compose.yml          # Orchestrates API + PostgreSQL
├── .env.example                # Documented environment variables
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Test configuration
└── README.md
```

## Installation & Running

### Prerequisites
- Docker & Docker Compose (recommended), **or** Python 3.11+ and a local PostgreSQL instance for manual setup.

### Option 1 — Docker Compose (recommended, one command)

```bash
# 1. Copy environment variables
cp .env.example .env

# 2. Build and start everything (API + PostgreSQL)
docker-compose up --build

# The API is now available at http://localhost:8000
# Interactive API docs: http://localhost:8000/docs
```

The database automatically initializes its schema and seeds one test user + one project + one task on first startup. No manual migration step is required.

**Seeded test credentials:**
```
email:    testuser@example.com
password: TestPass123!
```

To stop everything:
```bash
docker-compose down        # stop containers, keep data volume
docker-compose down -v     # stop containers and wipe the database volume
```

### Option 2 — Manual / Local Setup

```bash
# 1. Create a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start a local PostgreSQL instance, then export connection settings
export DATABASE_URL="postgresql://user:password@localhost:5432/project_management_db"
export SECRET_KEY="supersecretkeythatshouldbemorandominprod"
export ALGORITHM="HS256"
export ACCESS_TOKEN_EXPIRE_MINUTES=30
export SEED_DB=true

# 4. Run the app (tables are created and seeded automatically on startup)
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Seeding manually (alternative)

If you prefer not to seed automatically on startup, set `SEED_DB=false` and run:
```bash
docker-compose exec api python -m src.database.init_db
```

## Running Tests

```bash
# Install dependencies first (if not already done)
pip install -r requirements.txt

# Run everything (unit + integration)
pytest

# Run only unit tests (mocked repositories, no DB)
pytest tests/unit -v

# Run only integration tests (full API via TestClient + in-memory SQLite)
pytest tests/integration -v

# With coverage
pytest --cov=src
```

> Integration tests use an in-memory SQLite database instead of PostgreSQL so they run quickly and in full isolation. They exercise the real FastAPI app, routers, services, and repositories — only the database engine differs from production.

Inside Docker:
```bash
docker-compose exec api pytest
```

## API Documentation

Interactive Swagger UI is available at `/docs` and ReDoc at `/redoc` once the server is running.

Base URL: `http://localhost:8000/api`

### Authentication

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | No | Register a new user |
| POST | `/auth/login` | No | Authenticate and receive a JWT |
| GET | `/users/me` | Yes | Get the current authenticated user |

**Register**
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "jane@example.com",
  "password": "StrongPass1"
}
```
`201 Created`
```json
{
  "message": "User registered successfully",
  "user": { "id": 1, "email": "jane@example.com", "is_active": true, "created_at": "2026-06-19T10:00:00" }
}
```

**Login**
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "jane@example.com",
  "password": "StrongPass1"
}
```
`200 OK`
```json
{ "access_token": "eyJhbGciOi...", "token_type": "bearer" }
```

All authenticated requests must include:
```
Authorization: Bearer <access_token>
```

### Projects

| Method | Endpoint | Description |
|---|---|---|
| GET | `/projects?skip=0&limit=100` | List the current user's projects (paginated) |
| POST | `/projects` | Create a new project |
| GET | `/projects/{id}` | Get a single project (must be owner) |
| PUT | `/projects/{id}` | Update a project (must be owner) |
| DELETE | `/projects/{id}` | Delete a project + its tasks (must be owner) |

**Create project**
```http
POST /api/projects
Authorization: Bearer <token>
Content-Type: application/json

{ "name": "Website Redesign", "description": "Q3 marketing site overhaul" }
```
`201 Created`
```json
{
  "id": 1, "name": "Website Redesign", "description": "Q3 marketing site overhaul",
  "owner_id": 1, "created_at": "...", "updated_at": "..."
}
```

### Tasks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/projects/{projectId}/tasks` | List tasks for a project (must own project) |
| POST | `/projects/{projectId}/tasks` | Create a task under a project |
| GET | `/tasks/{id}` | Get a single task (must own parent project) |
| PUT | `/tasks/{id}` | Update a task |
| DELETE | `/tasks/{id}` | Delete a task |

**Create task**
```http
POST /api/projects/1/tasks
Authorization: Bearer <token>
Content-Type: application/json

{ "title": "Design homepage mockup", "description": "Figma draft", "status": "TODO" }
```
`201 Created`
```json
{
  "id": 1, "title": "Design homepage mockup", "description": "Figma draft",
  "status": "TODO", "due_date": null, "project_id": 1,
  "created_at": "...", "updated_at": "..."
}
```

Valid `status` values: `TODO`, `IN_PROGRESS`, `DONE`.

### Error Responses

All errors follow a consistent shape:
```json
{ "detail": "Human-readable error message" }
```

| Status | Meaning |
|---|---|
| 400 | Validation error / bad request |
| 401 | Missing, invalid, or expired JWT / bad credentials |
| 403 | Authenticated, but not the resource owner |
| 404 | Resource not found |
| 409 | Conflict (e.g. duplicate email on registration) |
| 500 | Unexpected server error (never leaks internal details) |

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DB_NAME` | PostgreSQL database name | `project_management_db` |
| `DB_USER` | PostgreSQL username | `user` |
| `DB_PASSWORD` | PostgreSQL password | `password` |
| `DATABASE_URL` | Full SQLAlchemy connection string | `postgresql://user:password@db:5432/project_management_db` |
| `SECRET_KEY` | Secret used to sign JWTs — **change in production** | `supersecretkeythatshouldbemorandominprod` |
| `ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT expiry in minutes | `30` |
| `APP_PORT` | Host port the API is exposed on | `8000` |
| `SEED_DB` | Whether to seed a test user/project/task on startup | `true` |

See [`.env.example`](.env.example) for a ready-to-copy template.

## Architecture & Design Decisions

- **Layered architecture**: API routes never touch the ORM directly. Routes call Services (business logic + authorization), Services call Repositories (data access), Repositories call SQLAlchemy.
- **Repository pattern**: `UserRepository`, `ProjectRepository`, `TaskRepository` encapsulate all CRUD/query logic, with abstract base classes defining the contract. This makes services trivially unit-testable by mocking the repository.
- **Dependency Injection**: FastAPI's `Depends()` is used throughout (`src/api/deps.py`) to construct DB sessions → repositories → services → current user, request-scoped.
- **Authorization model**: Project ownership is the single source of truth. Task access is derived transitively — a task is only accessible if its parent project is owned by the requester.
- **Centralized error handling**: Custom exceptions (`NotFoundException`, `ForbiddenException`, `UnauthorizedException`, `ConflictException`, `BadRequestException`) are mapped to consistent JSON responses in `core/exceptions.py`. A catch-all handler ensures unexpected exceptions never leak stack traces to clients.
- **Cascading deletes**: Deleting a `Project` cascades to its `Task`s at the ORM level (`cascade="all, delete-orphan"`).

## Assumptions Made

Where the task brief allowed flexibility, the following reasonable assumptions were made and are documented here:

1. **Language/Framework**: Python + FastAPI was chosen (explicitly recommended in the brief) over Java + Spring Boot.
2. **Migrations**: Per the brief's FAQ, a simple `create_all()`-based initialization (`src/database/init_db.py`) is used instead of a full migration tool like Alembic, which is acceptable for this task's scope.
3. **Pagination**: `GET /api/projects` supports optional `skip`/`limit` query parameters (default `skip=0`, `limit=100`), per "optionally with pagination support" in the requirements.
4. **Task `due_date`**: Added as an optional field on `Task` per the example ORM model in the brief, exposed as an optional field on create/update endpoints (not in the core requirement list, but present in the model example).
5. **Timestamps**: `created_at` / `updated_at` were added to all entities as a standard professional practice, beyond the minimum schema shown in the brief.
6. **CORS**: Enabled permissively (`allow_origins=["*"]`) since the brief explicitly states no frontend is required; this can be restricted for production use.
7. **Seed credentials**: The seeded test user is `testuser@example.com` / `TestPass123!` — documented here and in startup logs for evaluator convenience.
