"""
Pydantic schemas defining request and response bodies for the API.
Provides automatic input validation and a clear, typed API contract.
"""
import datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field, ConfigDict

from src.database.models import TaskStatus


# --------------------------------------------------------------------------
# Auth / User schemas
# --------------------------------------------------------------------------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime.datetime


class UserRegisterResponse(BaseModel):
    message: str = "User registered successfully"
    user: UserOut


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --------------------------------------------------------------------------
# Project schemas
# --------------------------------------------------------------------------
class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str]
    owner_id: int
    created_at: datetime.datetime
    updated_at: datetime.datetime


class ProjectListOut(BaseModel):
    total: int
    skip: int
    limit: int
    items: List[ProjectOut]


# --------------------------------------------------------------------------
# Task schemas
# --------------------------------------------------------------------------
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[TaskStatus] = TaskStatus.TODO
    due_date: Optional[datetime.datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[TaskStatus] = None
    due_date: Optional[datetime.datetime] = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    due_date: Optional[datetime.datetime]
    project_id: int
    created_at: datetime.datetime
    updated_at: datetime.datetime
