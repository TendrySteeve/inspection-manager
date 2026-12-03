"""DTOs de la couche applicative."""

from app.application.dto.auth_dto import (
    LoginRequest,
    LoginResponse,
    InitAdminRequest,
    InitAdminResponse,
    UserInfo,
)

__all__ = [
    "LoginRequest",
    "LoginResponse",
    "InitAdminRequest",
    "InitAdminResponse",
    "UserInfo",
]