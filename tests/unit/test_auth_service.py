"""
Unit tests for AuthService — verifies business logic in isolation
from the database by mocking the repository layer.
"""
from unittest.mock import MagicMock

import pytest

from src.core.exceptions import ConflictException, UnauthorizedException
from src.core.security import hash_password, create_access_token
from src.database.models import User
from src.services.auth_service import AuthService


def make_user(user_id=1, email="test@example.com", password="StrongPass1", active=True) -> User:
    user = User(email=email, hashed_password=hash_password(password))
    user.id = user_id
    user.is_active = active
    return user


class TestRegisterUser:
    def test_register_creates_new_user_when_email_unused(self):
        repo = MagicMock()
        repo.get_by_email.return_value = None
        repo.create.return_value = make_user()

        service = AuthService(repo)
        result = service.register_user("test@example.com", "StrongPass1")

        repo.get_by_email.assert_called_once_with("test@example.com")
        repo.create.assert_called_once()
        assert result.email == "test@example.com"

    def test_register_raises_conflict_when_email_already_exists(self):
        repo = MagicMock()
        repo.get_by_email.return_value = make_user()

        service = AuthService(repo)
        with pytest.raises(ConflictException):
            service.register_user("test@example.com", "StrongPass1")

        repo.create.assert_not_called()


class TestAuthenticate:
    def test_authenticate_succeeds_with_correct_credentials(self):
        user = make_user(password="CorrectPass1")
        repo = MagicMock()
        repo.get_by_email.return_value = user

        service = AuthService(repo)
        result = service.authenticate("test@example.com", "CorrectPass1")

        assert result.id == user.id

    def test_authenticate_fails_with_wrong_password(self):
        user = make_user(password="CorrectPass1")
        repo = MagicMock()
        repo.get_by_email.return_value = user

        service = AuthService(repo)
        with pytest.raises(UnauthorizedException):
            service.authenticate("test@example.com", "WrongPassword")

    def test_authenticate_fails_when_user_does_not_exist(self):
        repo = MagicMock()
        repo.get_by_email.return_value = None

        service = AuthService(repo)
        with pytest.raises(UnauthorizedException):
            service.authenticate("nouser@example.com", "AnyPassword1")

    def test_authenticate_fails_when_user_is_inactive(self):
        user = make_user(password="CorrectPass1", active=False)
        repo = MagicMock()
        repo.get_by_email.return_value = user

        service = AuthService(repo)
        with pytest.raises(UnauthorizedException):
            service.authenticate("test@example.com", "CorrectPass1")


class TestLogin:
    def test_login_returns_jwt_token(self):
        user = make_user(password="CorrectPass1")
        repo = MagicMock()
        repo.get_by_email.return_value = user

        service = AuthService(repo)
        token = service.login("test@example.com", "CorrectPass1")

        assert isinstance(token, str)
        assert len(token) > 0


class TestGetCurrentUser:
    def test_returns_user_for_valid_token(self):
        user = make_user(user_id=42)
        repo = MagicMock()
        repo.get_by_id.return_value = user

        service = AuthService(repo)
        token = create_access_token(subject="42")
        result = service.get_current_user(token)

        assert result.id == 42
        repo.get_by_id.assert_called_once_with(42)

    def test_raises_for_invalid_token(self):
        repo = MagicMock()
        service = AuthService(repo)

        with pytest.raises(UnauthorizedException):
            service.get_current_user("this.is.not.a.valid.jwt")

    def test_raises_when_user_not_found(self):
        repo = MagicMock()
        repo.get_by_id.return_value = None
        service = AuthService(repo)

        token = create_access_token(subject="999")
        with pytest.raises(UnauthorizedException):
            service.get_current_user(token)
