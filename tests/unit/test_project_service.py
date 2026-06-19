"""
Unit tests for ProjectService — verifies CRUD business logic and
ownership enforcement, independent of the database.
"""
from unittest.mock import MagicMock

import pytest

from src.core.exceptions import NotFoundException, ForbiddenException
from src.database.models import Project
from src.services.project_service import ProjectService


def make_project(project_id=1, owner_id=1, name="Test Project") -> Project:
    project = Project(name=name, description="desc", owner_id=owner_id)
    project.id = project_id
    return project


class TestCreateProject:
    def test_creates_project_for_owner(self):
        repo = MagicMock()
        repo.create.return_value = make_project()

        service = ProjectService(repo)
        result = service.create_project("Test Project", "desc", owner_id=1)

        repo.create.assert_called_once_with(name="Test Project", description="desc", owner_id=1)
        assert result.owner_id == 1


class TestListProjects:
    def test_returns_items_and_total(self):
        repo = MagicMock()
        repo.list_by_owner.return_value = [make_project(1), make_project(2)]
        repo.count_by_owner.return_value = 2

        service = ProjectService(repo)
        items, total = service.list_projects(owner_id=1)

        assert len(items) == 2
        assert total == 2


class TestGetProject:
    def test_returns_project_when_owned(self):
        repo = MagicMock()
        repo.get_by_id.return_value = make_project(owner_id=1)

        service = ProjectService(repo)
        result = service.get_project(1, owner_id=1)

        assert result.owner_id == 1

    def test_raises_not_found_when_project_missing(self):
        repo = MagicMock()
        repo.get_by_id.return_value = None

        service = ProjectService(repo)
        with pytest.raises(NotFoundException):
            service.get_project(999, owner_id=1)

    def test_raises_forbidden_when_not_owner(self):
        repo = MagicMock()
        repo.get_by_id.return_value = make_project(owner_id=2)

        service = ProjectService(repo)
        with pytest.raises(ForbiddenException):
            service.get_project(1, owner_id=1)


class TestUpdateProject:
    def test_updates_owned_project(self):
        project = make_project(owner_id=1)
        repo = MagicMock()
        repo.get_by_id.return_value = project
        updated_project = make_project(owner_id=1, name="Renamed")
        repo.update.return_value = updated_project

        service = ProjectService(repo)
        result = service.update_project(1, owner_id=1, name="Renamed", description=None)

        assert result.name == "Renamed"

    def test_raises_forbidden_when_updating_unowned_project(self):
        repo = MagicMock()
        repo.get_by_id.return_value = make_project(owner_id=2)

        service = ProjectService(repo)
        with pytest.raises(ForbiddenException):
            service.update_project(1, owner_id=1, name="Hack", description=None)

        repo.update.assert_not_called()


class TestDeleteProject:
    def test_deletes_owned_project(self):
        project = make_project(owner_id=1)
        repo = MagicMock()
        repo.get_by_id.return_value = project

        service = ProjectService(repo)
        service.delete_project(1, owner_id=1)

        repo.delete.assert_called_once_with(project)

    def test_raises_forbidden_when_deleting_unowned_project(self):
        repo = MagicMock()
        repo.get_by_id.return_value = make_project(owner_id=2)

        service = ProjectService(repo)
        with pytest.raises(ForbiddenException):
            service.delete_project(1, owner_id=1)

        repo.delete.assert_not_called()
