"""Fenêtres principales de l'application."""

from app.presentation.windows.init_admin_window import InitAdminWindow
from app.presentation.windows.login_window import LoginWindow
from app.presentation.windows.branche_list_window import BrancheListWindow
from app.presentation.windows.branche_form_dialog import BrancheFormDialog
from app.presentation.windows.machine_list_window import MachineListWindow
from app.presentation.windows.machine_form_dialog import MachineFormDialog

__all__ = [
    "InitAdminWindow",
    "LoginWindow",
    "BrancheListWindow",
    "BrancheFormDialog",
    "MachineListWindow",
    "MachineFormDialog",
]