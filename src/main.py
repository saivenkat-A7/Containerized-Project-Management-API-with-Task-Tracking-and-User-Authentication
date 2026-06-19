"""
Main FastAPI application entry point.

Wires up routers, exception handlers, and runs database initialization
and seeding automatically on startup.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.core.exceptions import register_exception_handlers
from src.database.init_db import init_db, seed_db
from src.api import auth, projects, tasks

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("project_api")

app = FastAPI(
    title=settings.app_name,
    description="A RESTful API for project and task management with JWT authentication.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(auth.router, prefix="/api")
app.include_router(projects.router, prefix="/api")
app.include_router(tasks.projects_tasks_router, prefix="/api")
app.include_router(tasks.tasks_router, prefix="/api")


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    if settings.seed_db:
        seed_db()


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "service": settings.app_name}


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
