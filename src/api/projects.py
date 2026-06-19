"""
Project CRUD routes. All endpoints require authentication; ownership
is enforced in the service layer.
"""
from fastapi import APIRouter, Depends, Query, status

from src.api.deps import get_current_user, get_project_service
from src.api.schemas import ProjectCreate, ProjectUpdate, ProjectOut, ProjectListOut
from src.database.models import User
from src.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", response_model=ProjectListOut, status_code=status.HTTP_200_OK)
def list_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service),
):
    items, total = project_service.list_projects(owner_id=current_user.id, skip=skip, limit=limit)
    return ProjectListOut(
        total=total, skip=skip, limit=limit, items=[ProjectOut.model_validate(p) for p in items]
    )


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service),
):
    project = project_service.create_project(
        name=payload.name, description=payload.description, owner_id=current_user.id
    )
    return ProjectOut.model_validate(project)


@router.get("/{project_id}", response_model=ProjectOut, status_code=status.HTTP_200_OK)
def get_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service),
):
    project = project_service.get_project(project_id, owner_id=current_user.id)
    return ProjectOut.model_validate(project)


@router.put("/{project_id}", response_model=ProjectOut, status_code=status.HTTP_200_OK)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service),
):
    project = project_service.update_project(
        project_id, owner_id=current_user.id, name=payload.name, description=payload.description
    )
    return ProjectOut.model_validate(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service),
):
    project_service.delete_project(project_id, owner_id=current_user.id)
    return None
