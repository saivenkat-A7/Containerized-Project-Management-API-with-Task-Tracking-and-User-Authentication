# Architecture Overview

## Entity-Relationship Diagram

```mermaid
erDiagram
    USER {
        int id PK
        string email
        string hashed_password
        bool is_active
        datetime created_at
    }
    PROJECT {
        int id PK
        string name
        string description
        int owner_id FK
        datetime created_at
        datetime updated_at
    }
    TASK {
        int id PK
        string title
        string description
        enum status
        datetime due_date
        int project_id FK
        datetime created_at
        datetime updated_at
    }

    USER ||--o{ PROJECT : "owns"
    PROJECT ||--o{ TASK : "contains"
```

## Layered Architecture

```mermaid
flowchart LR
    subgraph API["API Layer (src/api)"]
        Auth["auth.py"]
        Proj["projects.py"]
        Tasks["tasks.py"]
    end

    subgraph SVC["Service Layer (src/services)"]
        AuthSvc["AuthService"]
        ProjSvc["ProjectService"]
        TaskSvc["TaskService"]
    end

    subgraph REPO["Repository Layer (src/database/repository.py)"]
        UserRepo["UserRepository"]
        ProjRepo["ProjectRepository"]
        TaskRepo["TaskRepository"]
    end

    ORM["SQLAlchemy ORM Models"]
    PG[("PostgreSQL")]

    Auth --> AuthSvc --> UserRepo --> ORM
    Proj --> ProjSvc --> ProjRepo --> ORM
    Tasks --> TaskSvc --> TaskRepo --> ORM
    TaskSvc -.uses for ownership check.-> ProjSvc
    ORM --> PG
```

## Sequence: User Login

```mermaid
sequenceDiagram
    actor Client
    participant API as auth.py
    participant Svc as AuthService
    participant Repo as UserRepository
    participant DB as PostgreSQL

    Client->>API: POST /api/auth/login {email, password}
    API->>Svc: login(email, password)
    Svc->>Repo: get_by_email(email)
    Repo->>DB: SELECT * FROM users WHERE email = ?
    DB-->>Repo: User row
    Repo-->>Svc: User object
    Svc->>Svc: verify_password(password, hashed_password)
    Svc->>Svc: create_access_token(subject=user.id)
    Svc-->>API: JWT access token
    API-->>Client: 200 OK {access_token, token_type}
```

## Sequence: Create Task (Authenticated + Authorized)

```mermaid
sequenceDiagram
    actor Client
    participant API as tasks.py
    participant Dep as get_current_user
    participant TaskSvc as TaskService
    participant ProjSvc as ProjectService
    participant ProjRepo as ProjectRepository
    participant TaskRepo as TaskRepository
    participant DB as PostgreSQL

    Client->>API: POST /api/projects/{id}/tasks (Bearer JWT)
    API->>Dep: decode_access_token(token)
    Dep-->>API: current_user
    API->>TaskSvc: create_task(project_id, owner_id, ...)
    TaskSvc->>ProjSvc: get_project(project_id, owner_id)
    ProjSvc->>ProjRepo: get_by_id(project_id)
    ProjRepo->>DB: SELECT * FROM projects WHERE id = ?
    DB-->>ProjRepo: Project row
    ProjRepo-->>ProjSvc: Project object
    alt project.owner_id != owner_id
        ProjSvc-->>TaskSvc: raise ForbiddenException
        TaskSvc-->>API: 403 Forbidden
    else owned
        ProjSvc-->>TaskSvc: Project object (authorized)
        TaskSvc->>TaskRepo: create(title, description, status, project_id)
        TaskRepo->>DB: INSERT INTO tasks (...)
        DB-->>TaskRepo: new Task row
        TaskRepo-->>TaskSvc: Task object
        TaskSvc-->>API: Task object
        API-->>Client: 201 Created {task}
    end
```

## Deployment Architecture (Docker Compose)

```mermaid
flowchart TB
    subgraph Host["Host Machine"]
        direction TB
        subgraph Compose["docker-compose up"]
            API["project_api container<br/>FastAPI + Uvicorn<br/>Port 8000"]
            DB[("project_db container<br/>PostgreSQL 15-alpine<br/>Port 5432")]
            Vol[("db_data volume<br/>persistent storage")]
        end
    end

    Client["External Client<br/>(Postman / browser / frontend)"] -->|HTTP :8000| API
    API -->|depends_on: service_healthy| DB
    DB --> Vol
```
