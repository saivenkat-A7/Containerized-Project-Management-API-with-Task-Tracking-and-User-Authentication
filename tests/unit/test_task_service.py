"""
Unit tests for TaskService — verifies CRUD business logic and that
task access is correctly tied to parent-project ownership.
"""
from unittest.mock import MagicMock

import pytest

from src.core.exceptions import NotFoundException, ForbiddenException
from src.database.models import Project, Task, TaskStatus
from src.services.project_service import ProjectService
from src.services.task_service import TaskService


def make_project(project_id=1, owner_id=1) -> Project:
    project = Project(name="P", description="d", owner_id=owner_id)
    project.id = project_id
    return project


def make_task(task_id=1, project_id=1, title="Task 1") -> Task:
    task = Task(title=title, description="d", status=TaskStatus.TODO, project_id=project_id)
    task.id = task_id
    return task


def build_service(project_repo=None, task_repo=None):
    project_repo = project_repo or MagicMock()
    task_repo = task_repo or MagicMock()
    project_service = ProjectService(project_repo)
    task_service = TaskService(task_repo, project_service)
    return task_service, project_repo, task_repo


class TestCreateTask:
    def test_creates_task_when_project_owned(self):
        project_repo = MagicMock()
        project_repo.get_by_id.return_value = make_project(owner_id=1)
        task_repo = MagicMock()
        task_repo.create.return_value = make_task()
        task_repo.db = MagicMock()

        service, _, _ = build_service(project_repo, task_repo)
        result = service.create_task(
            project_id=1, owner_id=1, title="Task 1", description="d", status=TaskStatus.TODO
        )

        assert result.title == "Task 1"

    def test_raises_forbidden_when_project_not_owned(self):
        project_repo = MagicMock()
        project_repo.get_by_id.return_value = make_project(owner_id=2)
        task_repo = MagicMock()

        service, _, _ = build_service(project_repo, task_repo)
        with pytest.raises(ForbiddenException):
            service.create_task(project_id=1, owner_id=1, title="Task 1", description=None, status=None)

        task_repo.create.assert_not_called()

    def test_raises_not_found_when_project_missing(self):
        project_repo = MagicMock()
        project_repo.get_by_id.return_value = None
        task_repo = MagicMock()

        service, _, _ = build_service(project_repo, task_repo)
        with pytest.raises(NotFoundException):
            service.create_task(project_id=999, owner_id=1, title="Task 1", description=None, status=None)


class TestGetTask:
    def test_returns_task_when_project_owned(self):
        project_repo = MagicMock()
        project_repo.get_by_id.return_value = make_project(owner_id=1)
        task_repo = MagicMock()
        task_repo.get_by_id.return_value = make_task(project_id=1)

        service, _, _ = build_service(project_repo, task_repo)
        result = service.get_task(1, owner_id=1)

        assert result.id == 1

    def test_raises_not_found_when_task_missing(self):
        task_repo = MagicMock()
        task_repo.get_by_id.return_value = None

        service, _, _ = build_service(task_repo=task_repo)
        with pytest.raises(NotFoundException):
            service.get_task(999, owner_id=1)

    def test_raises_forbidden_when_task_project_not_owned(self):
        project_repo = MagicMock()
        project_repo.get_by_id.return_value = make_project(owner_id=2)
        task_repo = MagicMock()
        task_repo.get_by_id.return_value = make_task(project_id=1)

        service, _, _ = build_service(project_repo, task_repo)
        with pytest.raises(ForbiddenException):
            service.get_task(1, owner_id=1)


class TestDeleteTask:
    def test_deletes_task_when_owned(self):
        project_repo = MagicMock()
        project_repo.get_by_id.return_value = make_project(owner_id=1)
        task_repo = MagicMock()
        task = make_task(project_id=1)
        task_repo.get_by_id.return_value = task

        service, _, _ = build_service(project_repo, task_repo)
        service.delete_task(1, owner_id=1)

        task_repo.delete.assert_called_once_with(task)
