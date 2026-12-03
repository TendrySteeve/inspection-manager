"""Exceptions métier."""

from app.domain.exceptions.auth import (
    AuthError,
    UserNotFoundError,
    InvalidCredentialsError,
    UserAlreadyExistsError,
    AdminAlreadyInitializedError,
    WeakPasswordError,
    InvalidUsernameError,
)

__all__ = [
    "AuthError",
    "UserNotFoundError",
    "InvalidCredentialsError",
    "UserAlreadyExistsError",
    "AdminAlreadyInitializedError",
    "WeakPasswordError",
    "InvalidUsernameError",
]