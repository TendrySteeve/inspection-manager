"""Fenêtres principales de l'application."""

from app.presentation.windows.init_admin_window import InitAdminWindow
from app.presentation.windows.login_window import LoginWindow
from app.presentation.windows.branche_list_window import BrancheListWindow
from app.presentation.windows.branche_form_dialog import BrancheFormDialog
from app.presentation.windows.machine_list_window import MachineListWindow
from app.presentation.windows.machine_form_dialog import MachineFormDialog
from app.presentation.windows.inspection_list_window import InspectionListWindow
from app.presentation.windows.inspection_form_dialog import InspectionFormDialog
from app.presentation.windows.inspection_detail_dialog import InspectionDetailDialog
from app.presentation.windows.main_window import MainWindow
from app.presentation.windows.dashboard_window import DashboardWindow

__all__ = [
    "InitAdminWindow",
    "LoginWindow",
    "BrancheListWindow",
    "BrancheFormDialog",
    "MachineListWindow",
    "MachineFormDialog",
    "InspectionListWindow",
    "InspectionFormDialog",
    "InspectionDetailDialog",
    "MainWindow",
    "DashboardWindow",
]
