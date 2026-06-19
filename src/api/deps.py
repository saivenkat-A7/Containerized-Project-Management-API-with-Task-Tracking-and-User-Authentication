"""
FastAPI dependency-injection wiring.

Each request gets a fresh DB session, repository instances built on
top of it, and service instances built on top of the repositories.
This keeps construction logic in one place and makes it trivial to
swap implementations (e.g. for testing) by overriding these dependencies.
"""
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from src.database.session import get_db
from src.database.repository import UserRepository, ProjectRepository, TaskRepository
from src.database.models import User
from src.services.auth_service import AuthService
from src.services.project_service import ProjectService
from src.services.task_service import TaskService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_project_repository(db: Session = Depends(get_db)) -> ProjectRepository:
    return ProjectRepository(db)


def get_task_repository(db: Session = Depends(get_db)) -> TaskRepository:
    return TaskRepository(db)


def get_auth_service(user_repo: UserRepository = Depends(get_user_repository)) -> AuthService:
    return AuthService(user_repo)


def get_project_service(project_repo: ProjectRepository = Depends(get_project_repository)) -> ProjectService:
    return ProjectService(project_repo)


def get_task_service(
    task_repo: TaskRepository = Depends(get_task_repository),
    project_service: ProjectService = Depends(get_project_service),
) -> TaskService:
    return TaskService(task_repo, project_service)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> User:
    """Resolve the authenticated user from the Bearer JWT, for use as a route dependency."""
    return auth_service.get_current_user(token)
