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
from app.application.dto.machine_dto import (
    MachineCreateRequest,
    MachineUpdateRequest,
    MachineResponse,
    MachineListResponse,
)
from app.application.dto.inspection_dto import (
    AnomalieDTO,
    InspectionCreateRequest,
    InspectionUpdateRequest,
    AnomalieResponse,
    InspectionResponse,
    InspectionListResponse,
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
    "MachineCreateRequest",
    "MachineUpdateRequest",
    "MachineResponse",
    "MachineListResponse",
    "AnomalieDTO",
    "InspectionCreateRequest",
    "InspectionUpdateRequest",
    "AnomalieResponse",
    "InspectionResponse",
    "InspectionListResponse",
]
