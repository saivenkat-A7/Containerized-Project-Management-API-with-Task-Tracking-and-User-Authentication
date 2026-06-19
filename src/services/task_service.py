"""
Task business logic: CRUD operations. Access is tied to the ownership
of the parent project (a user may only manage tasks under their own
projects), enforced via ProjectService.
"""
from typing import Optional, List

from src.core.exceptions import NotFoundException
from src.database.models import Task, TaskStatus
from src.database.repository import AbstractTaskRepository
from src.services.project_service import ProjectService


class TaskService:
    def __init__(self, task_repository: AbstractTaskRepository, project_service: ProjectService):
        self.task_repository = task_repository
        self.project_service = project_service

    def create_task(
        self,
        project_id: int,
        owner_id: int,
        title: str,
        description: Optional[str],
        status: Optional[TaskStatus],
        due_date=None,
    ) -> Task:
        # Raises NotFoundException / ForbiddenException if not the owner.
        self.project_service.get_project(project_id, owner_id)
        task = self.task_repository.create(
            title=title, description=description, status=status, project_id=project_id
        )
        if due_date is not None:
            task.due_date = due_date
            self.task_repository.db.commit()
            self.task_repository.db.refresh(task)
        return task

    def list_tasks(self, project_id: int, owner_id: int) -> List[Task]:
        self.project_service.get_project(project_id, owner_id)
        return self.task_repository.list_by_project(project_id)

    def get_task(self, task_id: int, owner_id: int) -> Task:
        task = self.task_repository.get_by_id(task_id)
        if task is None:
            raise NotFoundException("Task not found")
        # Ensures the requesting user owns the parent project.
        self.project_service.get_project(task.project_id, owner_id)
        return task

    def update_task(
        self,
        task_id: int,
        owner_id: int,
        title: Optional[str],
        description: Optional[str],
        status: Optional[TaskStatus],
        due_date=None,
    ) -> Task:
        task = self.get_task(task_id, owner_id)
        updated = self.task_repository.update(task, title=title, description=description, status=status)
        if due_date is not None:
            updated.due_date = due_date
            self.task_repository.db.commit()
            self.task_repository.db.refresh(updated)
        return updated

    def delete_task(self, task_id: int, owner_id: int) -> None:
        task = self.get_task(task_id, owner_id)
        self.task_repository.delete(task)
