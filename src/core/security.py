"""
Security utilities: password hashing (bcrypt) and JWT creation/validation.
"""
import datetime
from typing import Optional

from jose import jwt, JWTError
from passlib.context import CryptContext

from src.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against its bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(subject: str, expires_minutes: Optional[int] = None) -> str:
    """
    Create a signed JWT access token.
    `subject` is typically the user's email or id, stored in the `sub` claim.
    """
    expire_delta = expires_minutes or settings.access_token_expire_minutes
    expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=expire_delta)
    to_encode = {"sub": subject, "exp": expire, "iat": datetime.datetime.utcnow()}
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT. Returns the payload dict, or None if invalid/expired."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None
