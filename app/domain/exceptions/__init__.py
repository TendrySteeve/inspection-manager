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
from app.domain.exceptions.branche import (
    BrancheError,
    BrancheNotFoundError,
    BrancheAlreadyExistsError,
    InvalidBrancheNameError,
    BrancheHasMachinesError,
)

__all__ = [
    "AuthError",
    "UserNotFoundError",
    "InvalidCredentialsError",
    "UserAlreadyExistsError",
    "AdminAlreadyInitializedError",
    "WeakPasswordError",
    "InvalidUsernameError",
    "BrancheError",
    "BrancheNotFoundError",
    "BrancheAlreadyExistsError",
    "InvalidBrancheNameError",
    "BrancheHasMachinesError",
]