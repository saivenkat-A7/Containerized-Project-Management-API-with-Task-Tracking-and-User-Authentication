"""
Authentication business logic: registration, login, and current-user
resolution from a JWT. Depends only on the repository abstraction,
not on SQLAlchemy directly.
"""
from typing import Optional

from src.core.exceptions import ConflictException, UnauthorizedException
from src.core.security import hash_password, verify_password, create_access_token, decode_access_token
from src.database.models import User
from src.database.repository import AbstractUserRepository


class AuthService:
    def __init__(self, user_repository: AbstractUserRepository):
        self.user_repository = user_repository

    def register_user(self, email: str, password: str) -> User:
        existing = self.user_repository.get_by_email(email)
        if existing:
            raise ConflictException("A user with this email already exists")

        hashed = hash_password(password)
        return self.user_repository.create(email=email, hashed_password=hashed)

    def authenticate(self, email: str, password: str) -> User:
        user = self.user_repository.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Incorrect email or password")
        if not user.is_active:
            raise UnauthorizedException("User account is inactive")
        return user

    def login(self, email: str, password: str) -> str:
        user = self.authenticate(email, password)
        return create_access_token(subject=str(user.id))

    def get_current_user(self, token: str) -> User:
        payload = decode_access_token(token)
        if payload is None or "sub" not in payload:
            raise UnauthorizedException("Could not validate credentials")

        try:
            user_id = int(payload["sub"])
        except (ValueError, TypeError):
            raise UnauthorizedException("Could not validate credentials")

        user: Optional[User] = self.user_repository.get_by_id(user_id)
        if user is None:
            raise UnauthorizedException("User not found")
        if not user.is_active:
            raise UnauthorizedException("User account is inactive")
        return user
