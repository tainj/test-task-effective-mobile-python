from datetime import datetime, timedelta, timezone
from typing import Optional
import bcrypt
from jose import jwt
from app.core.config import settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check whether a plain password matches a bcrypt hash."""
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


def get_password_hash(password: str) -> str:
    """Create a bcrypt hash for a password."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Создание JWT токена для пользователя"""
    to_encode = data.copy()

    # Время жизни токена (из конфига или по умолчанию)
    expire = datetime.now(timezone.utc) + (
        expires_delta or settings.get_access_token_expire_delta()
    )

    to_encode.update({"exp": expire})

    # Подпись токена (ключ из конфига)
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_user_access_token(id: str, expires_delta: Optional[timedelta] = None) -> str:
    """Create access token with user id as payload."""
    return create_access_token({"sub": str(id)}, expires_delta)


def decode_access_token(token: str) -> dict:
    """Decode JWT token and return payload. Raises on invalid/expired token."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])