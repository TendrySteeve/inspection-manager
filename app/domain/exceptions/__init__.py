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
from app.domain.exceptions.machine import (
    MachineError,
    MachineNotFoundError,
    MachineAlreadyExistsError,
    InvalidMachineNameError,
    InvalidBrancheReferenceError,
    MachineHasInspectionsError,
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
    "MachineError",
    "MachineNotFoundError",
    "MachineAlreadyExistsError",
    "InvalidMachineNameError",
    "InvalidBrancheReferenceError",
    "MachineHasInspectionsError",
]