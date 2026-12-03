"""DTOs de la couche applicative."""

from app.application.dto.auth_dto import (
    LoginRequest,
    LoginResponse,
    InitAdminRequest,
    InitAdminResponse,
    UserInfo,
)
from app.application.dto.branche_dto import (
    BrancheCreateRequest,
    BrancheUpdateRequest,
    BrancheResponse,
    BrancheListResponse,
)

__all__ = [
    "LoginRequest",
    "LoginResponse",
    "InitAdminRequest",
    "InitAdminResponse",
    "UserInfo",
    "BrancheCreateRequest",
    "BrancheUpdateRequest",
    "BrancheResponse",
    "BrancheListResponse",
]