"""
Project business logic: CRUD operations with strict ownership enforcement.
"""
from typing import Optional, Tuple, List

from src.core.exceptions import NotFoundException, ForbiddenException
from src.database.models import Project
from src.database.repository import AbstractProjectRepository


class ProjectService:
    def __init__(self, project_repository: AbstractProjectRepository):
        self.project_repository = project_repository

    def create_project(self, name: str, description: Optional[str], owner_id: int) -> Project:
        return self.project_repository.create(name=name, description=description, owner_id=owner_id)

    def list_projects(self, owner_id: int, skip: int = 0, limit: int = 100) -> Tuple[List[Project], int]:
        items = self.project_repository.list_by_owner(owner_id, skip=skip, limit=limit)
        total = self.project_repository.count_by_owner(owner_id)
        return items, total

    def get_project(self, project_id: int, owner_id: int) -> Project:
        project = self.project_repository.get_by_id(project_id)
        if project is None:
            raise NotFoundException("Project not found")
        self._assert_owner(project, owner_id)
        return project

    def update_project(
        self, project_id: int, owner_id: int, name: Optional[str], description: Optional[str]
    ) -> Project:
        project = self.get_project(project_id, owner_id)
        return self.project_repository.update(project, name=name, description=description)

    def delete_project(self, project_id: int, owner_id: int) -> None:
        project = self.get_project(project_id, owner_id)
        self.project_repository.delete(project)

    @staticmethod
    def _assert_owner(project: Project, owner_id: int) -> None:
        if project.owner_id != owner_id:
            raise ForbiddenException("You do not have access to this project")
