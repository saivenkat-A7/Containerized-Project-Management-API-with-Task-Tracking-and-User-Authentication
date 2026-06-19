"""
Task CRUD routes. Nested under projects for creation/listing,
and flat under /tasks/{id} for single-resource operations, as
specified in the API contract. Access is tied to the ownership
of the parent project.
"""
from typing import List

from fastapi import APIRouter, Depends, status

from src.api.deps import get_current_user, get_task_service
from src.api.schemas import TaskCreate, TaskUpdate, TaskOut
from src.database.models import User
from src.services.task_service import TaskService

projects_tasks_router = APIRouter(prefix="/projects", tags=["Tasks"])
tasks_router = APIRouter(prefix="/tasks", tags=["Tasks"])


@projects_tasks_router.get(
    "/{project_id}/tasks", response_model=List[TaskOut], status_code=status.HTTP_200_OK
)
def list_tasks(
    project_id: int,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
):
    tasks = task_service.list_tasks(project_id, owner_id=current_user.id)
    return [TaskOut.model_validate(t) for t in tasks]


@projects_tasks_router.post(
    "/{project_id}/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED
)
def create_task(
    project_id: int,
    payload: TaskCreate,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
):
    task = task_service.create_task(
        project_id=project_id,
        owner_id=current_user.id,
        title=payload.title,
        description=payload.description,
        status=payload.status,
        due_date=payload.due_date,
    )
    return TaskOut.model_validate(task)


@tasks_router.get("/{task_id}", response_model=TaskOut, status_code=status.HTTP_200_OK)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
):
    task = task_service.get_task(task_id, owner_id=current_user.id)
    return TaskOut.model_validate(task)


@tasks_router.put("/{task_id}", response_model=TaskOut, status_code=status.HTTP_200_OK)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
):
    task = task_service.update_task(
        task_id,
        owner_id=current_user.id,
        title=payload.title,
        description=payload.description,
        status=payload.status,
        due_date=payload.due_date,
    )
    return TaskOut.model_validate(task)


@tasks_router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service),
):
    task_service.delete_task(task_id, owner_id=current_user.id)
    return None
