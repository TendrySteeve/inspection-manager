"""Fenêtre principale de l'application avec navigation."""

import logging
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QFrame,
    QMessageBox,
    QToolBar,
    QStatusBar,
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QAction, QIcon

from app.application.services import (
    AuthService,
    BrancheService,
    MachineService,
    InspectionService,
)
from app.infrastructure.database.session import get_session
# Les imports des fenêtres sont faits localement dans les méthodes pour éviter les imports circulaires
from app.config.settings import settings


logger = logging.getLogger(__name__)


class NavButton(QPushButton):
    """Bouton de navigation latéral."""

    def __init__(self, text: str, icon_text: str = "", parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedHeight(50)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setText(f"  {icon_text}  {text}" if icon_text else f"  {text}")
        self.setFont(QFont("Segoe UI", 10))
        self.setStyleSheet("""
            NavButton {
                text-align: left;
                padding: 12px 16px;
                border: none;
                border-radius: 0;
                background-color: transparent;
                color: #333;
            }
            NavButton:hover {
                background-color: #f0f0f0;
            }
            NavButton:checked {
                background-color: #e3f2fd;
                color: #1976d2;
                font-weight: bold;
                border-left: 4px solid #1976d2;
            }
        """)


class MainWindow(QMainWindow):
    """Fenêtre principale de l'application avec navigation latérale."""

    def __init__(self, auth_service: AuthService, parent=None):
        super().__init__(parent)
        self._auth_service = auth_service
        self._branche_service = BrancheService(session_factory=get_session)
        self._machine_service = MachineService(session_factory=get_session)
        self._inspection_service = InspectionService(session_factory=get_session)
        self._current_window = None
        self._setup_ui()
        self._connect_signals()
        self._show_dashboard()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        self.setWindowTitle(f"{settings.app_name} v{settings.app_version}")
        self.resize(1200, 800)
        self.setMinimumSize(1000, 700)

        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Barre de navigation latérale ---
        nav_frame = QFrame()
        nav_frame.setObjectName("navFrame")
        nav_frame.setFixedWidth(240)
        nav_frame.setStyleSheet("""
            #navFrame {
                background-color: #fafafa;
                border-right: 1px solid #e0e0e0;
            }
        """)
        nav_layout = QVBoxLayout(nav_frame)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(0)

        # Logo / Titre app
        app_title = QLabel(settings.app_name)
        app_title.setObjectName("appTitle")
        app_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        app_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        app_title.setStyleSheet("padding: 24px 16px; color: #1976d2; border-bottom: 1px solid #e0e0e0;")
        nav_layout.addWidget(app_title)

        # Version
        version_label = QLabel(f"v{settings.app_version}")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet("color: #888; padding-bottom: 16px; border-bottom: 1px solid #e0e0e0; margin: 0 16px 16px;")
        nav_layout.addWidget(version_label)

        # Boutons de navigation
        self.nav_buttons = {}

        nav_items = [
            ("dashboard", "📊", "Tableau de bord"),
            ("inspections", "📋", "Inspections"),
            ("machines", "⚙️", "Machines"),
            ("branches", "🏢", "Branches"),
        ]

        for key, icon, text in nav_items:
            btn = NavButton(text, icon)
            btn.clicked.connect(lambda checked, k=key: self._on_nav_clicked(k))
            self.nav_buttons[key] = btn
            nav_layout.addWidget(btn)

        nav_layout.addStretch()

        # Info utilisateur connecté
        user_frame = QFrame()
        user_frame.setStyleSheet("border-top: 1px solid #e0e0e0; padding: 16px;")
        user_layout = QVBoxLayout(user_frame)
        user_layout.setSpacing(8)

        user_info = self._auth_service.current_user
        if user_info:
            user_label = QLabel(f"👤 {user_info.username}")
            user_label.setStyleSheet("font-weight: bold; color: #333;")
            user_layout.addWidget(user_label)

            role_label = QLabel("Administrateur")
            role_label.setStyleSheet("color: #888; font-size: 11px;")
            user_layout.addWidget(role_label)

        logout_btn = QPushButton("🚪  Déconnexion")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet("""
            QPushButton {
                text-align: left;
                padding: 10px 12px;
                border: none;
                border-radius: 4px;
                background-color: transparent;
                color: #d32f2f;
            }
            QPushButton:hover {
                background-color: #ffebee;
            }
        """)
        logout_btn.clicked.connect(self._on_logout)
        user_layout.addWidget(logout_btn)

        nav_layout.addWidget(user_frame)

        main_layout.addWidget(nav_frame)

        # --- Zone de contenu (stacked widget) ---
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background-color: white;")
        main_layout.addWidget(self.content_stack, 1)

        # Barre d'état
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Prêt")

    def _connect_signals(self) -> None:
        """Connecte les signaux."""
        pass

    def _on_nav_clicked(self, key: str) -> None:
        """Gère le clic sur un bouton de navigation."""
        # Désélectionner tous les boutons
        for btn in self.nav_buttons.values():
            btn.setChecked(False)

        # Sélectionner le bouton cliqué
        self.nav_buttons[key].setChecked(True)

        # Afficher la page correspondante
        if key == "dashboard":
            self._show_dashboard()
        elif key == "inspections":
            self._show_inspections()
        elif key == "machines":
            self._show_machines()
        elif key == "branches":
            self._show_branches()

    def _show_dashboard(self) -> None:
        """Affiche le tableau de bord."""
        from app.presentation.windows.dashboard_window import DashboardWindow
        self._clear_content()
        self._current_window = DashboardWindow(self._inspection_service)
        self.content_stack.addWidget(self._current_window)
        self.content_stack.setCurrentWidget(self._current_window)
        self.status_bar.showMessage("Tableau de bord")

    def _show_inspections(self) -> None:
        """Affiche la liste des inspections."""
        from app.presentation.windows.inspection_list_window import InspectionListWindow
        self._clear_content()
        self._current_window = InspectionListWindow(self._inspection_service)
        self.content_stack.addWidget(self._current_window)
        self.content_stack.setCurrentWidget(self._current_window)
        self.status_bar.showMessage("Historique des inspections")

    def _show_machines(self) -> None:
        """Affiche la liste des machines."""
        from app.presentation.windows.machine_list_window import MachineListWindow
        self._clear_content()
        self._current_window = MachineListWindow(self._machine_service)
        self.content_stack.addWidget(self._current_window)
        self.content_stack.setCurrentWidget(self._current_window)
        self.status_bar.showMessage("Gestion des machines")

    def _show_branches(self) -> None:
        """Affiche la liste des branches."""
        from app.presentation.windows.branche_list_window import BrancheListWindow
        self._clear_content()
        self._current_window = BrancheListWindow(self._branche_service)
        self.content_stack.addWidget(self._current_window)
        self.content_stack.setCurrentWidget(self._current_window)
        self.status_bar.showMessage("Gestion des branches")

    def _clear_content(self) -> None:
        """Nettoie le widget de contenu actuel."""
        if self._current_window:
            self.content_stack.removeWidget(self._current_window)
            self._current_window.deleteLater()
            self._current_window = None

    def _on_logout(self) -> None:
        """Gère la déconnexion."""
        reply = QMessageBox.question(
            self,
            "Confirmer la déconnexion",
            "Voulez-vous vraiment vous déconnecter ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self._auth_service.logout()
            self.close()
