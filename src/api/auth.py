"""
Authentication routes: register, login, and current-user lookup.
"""
from fastapi import APIRouter, Depends, status

from src.api.deps import get_auth_service, get_current_user
from src.api.schemas import UserCreate, UserLogin, UserOut, UserRegisterResponse, Token
from src.database.models import User
from src.services.auth_service import AuthService

router = APIRouter(tags=["Authentication"])


@router.post("/auth/register", response_model=UserRegisterResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, auth_service: AuthService = Depends(get_auth_service)):
    user = auth_service.register_user(email=payload.email, password=payload.password)
    return UserRegisterResponse(user=UserOut.model_validate(user))


@router.post("/auth/login", response_model=Token, status_code=status.HTTP_200_OK)
def login(payload: UserLogin, auth_service: AuthService = Depends(get_auth_service)):
    access_token = auth_service.login(email=payload.email, password=payload.password)
    return Token(access_token=access_token)


@router.get("/users/me", response_model=UserOut, status_code=status.HTTP_200_OK)
def read_current_user(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)
