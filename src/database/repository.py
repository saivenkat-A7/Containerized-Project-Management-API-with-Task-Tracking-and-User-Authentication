"""
Repository pattern implementation.

Encapsulates all database access logic for each entity, so that the
service layer (business logic) never touches SQLAlchemy or raw SQL
directly. This keeps business logic independent of the ORM/database
technology and improves testability (repositories can be mocked).
"""
from abc import ABC, abstractmethod
from typing import List, Optional

from sqlalchemy.orm import Session

from src.database.models import User, Project, Task, TaskStatus


# --------------------------------------------------------------------------
# User Repository
# --------------------------------------------------------------------------
class AbstractUserRepository(ABC):
    @abstractmethod
    def create(self, email: str, hashed_password: str) -> User: ...

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]: ...

    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[User]: ...


class UserRepository(AbstractUserRepository):
    def __init__(self, db: Session):
        self.db = db

    def create(self, email: str, hashed_password: str) -> User:
        user = User(email=email, hashed_password=hashed_password)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()


# --------------------------------------------------------------------------
# Project Repository
# --------------------------------------------------------------------------
class AbstractProjectRepository(ABC):
    @abstractmethod
    def create(self, name: str, description: Optional[str], owner_id: int) -> Project: ...

    @abstractmethod
    def get_by_id(self, project_id: int) -> Optional[Project]: ...

    @abstractmethod
    def list_by_owner(self, owner_id: int, skip: int = 0, limit: int = 100) -> List[Project]: ...

    @abstractmethod
    def count_by_owner(self, owner_id: int) -> int: ...

    @abstractmethod
    def update(self, project: Project, name: Optional[str], description: Optional[str]) -> Project: ...

    @abstractmethod
    def delete(self, project: Project) -> None: ...


class ProjectRepository(AbstractProjectRepository):
    def __init__(self, db: Session):
        self.db = db

    def create(self, name: str, description: Optional[str], owner_id: int) -> Project:
        project = Project(name=name, description=description, owner_id=owner_id)
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project

    def get_by_id(self, project_id: int) -> Optional[Project]:
        return self.db.query(Project).filter(Project.id == project_id).first()

    def list_by_owner(self, owner_id: int, skip: int = 0, limit: int = 100) -> List[Project]:
        return (
            self.db.query(Project)
            .filter(Project.owner_id == owner_id)
            .order_by(Project.id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_by_owner(self, owner_id: int) -> int:
        return self.db.query(Project).filter(Project.owner_id == owner_id).count()

    def update(self, project: Project, name: Optional[str], description: Optional[str]) -> Project:
        if name is not None:
            project.name = name
        if description is not None:
            project.description = description
        self.db.commit()
        self.db.refresh(project)
        return project

    def delete(self, project: Project) -> None:
        self.db.delete(project)
        self.db.commit()


# --------------------------------------------------------------------------
# Task Repository
# --------------------------------------------------------------------------
class AbstractTaskRepository(ABC):
    @abstractmethod
    def create(
        self, title: str, description: Optional[str], status: TaskStatus, project_id: int
    ) -> Task: ...

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[Task]: ...

    @abstractmethod
    def list_by_project(self, project_id: int) -> List[Task]: ...

    @abstractmethod
    def update(
        self,
        task: Task,
        title: Optional[str],
        description: Optional[str],
        status: Optional[TaskStatus],
    ) -> Task: ...

    @abstractmethod
    def delete(self, task: Task) -> None: ...


class TaskRepository(AbstractTaskRepository):
    def __init__(self, db: Session):
        self.db = db

    def create(
        self, title: str, description: Optional[str], status: TaskStatus, project_id: int
    ) -> Task:
        task = Task(
            title=title,
            description=description,
            status=status or TaskStatus.TODO,
            project_id=project_id,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_by_id(self, task_id: int) -> Optional[Task]:
        return self.db.query(Task).filter(Task.id == task_id).first()

    def list_by_project(self, project_id: int) -> List[Task]:
        return (
            self.db.query(Task)
            .filter(Task.project_id == project_id)
            .order_by(Task.id)
            .all()
        )

    def update(
        self,
        task: Task,
        title: Optional[str],
        description: Optional[str],
        status: Optional[TaskStatus],
    ) -> Task:
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if status is not None:
            task.status = status
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete(self, task: Task) -> None:
        self.db.delete(task)
        self.db.commit()
