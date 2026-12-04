"""Fenêtre de connexion."""

import logging
from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFrame,
    QCheckBox,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from app.application.services import AuthService
from app.application.dto.auth_dto import LoginRequest
from app.domain.exceptions.auth import InvalidCredentialsError, InvalidUsernameError


logger = logging.getLogger(__name__)


class LoginWindow(QDialog):
    """Dialogue de connexion utilisateur."""

    def __init__(self, auth_service: AuthService, parent=None):
        super().__init__(parent)
        self._auth_service = auth_service
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        self.setWindowTitle("Inspection Manager - Connexion")
        self.setFixedSize(420, 400)
        self.setModal(True)
        self.setWindowFlags(
            self.windowFlags()
            & ~Qt.WindowType.WindowContextHelpButtonHint
            | Qt.WindowType.MSWindowsFixedSizeDialogHint
        )

        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 32, 32, 32)
        main_layout.setSpacing(24)

        # --- En-tête ---
        header_frame = QFrame()
        header_frame.setObjectName("headerFrame")
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)

        title = QLabel("Connexion")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)

        subtitle = QLabel("Entrez vos identifiants pour accéder à l'application")
        subtitle.setObjectName("subtitleLabel")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setWordWrap(True)

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        main_layout.addWidget(header_frame)

        # --- Séparateur ---
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setObjectName("separator")
        main_layout.addWidget(separator)

        # --- Formulaire ---
        form_layout = QVBoxLayout()
        form_layout.setSpacing(16)

        # Nom d'utilisateur
        username_label = QLabel("Nom d'utilisateur")
        username_label.setObjectName("fieldLabel")
        self.username_edit = QLineEdit()
        self.username_edit.setObjectName("usernameEdit")
        self.username_edit.setPlaceholderText("Votre identifiant")
        self.username_edit.setMaxLength(50)
        self.username_edit.setClearButtonEnabled(True)
        form_layout.addWidget(username_label)
        form_layout.addWidget(self.username_edit)

        # Mot de passe
        password_label = QLabel("Mot de passe")
        password_label.setObjectName("fieldLabel")
        self.password_edit = QLineEdit()
        self.password_edit.setObjectName("passwordEdit")
        self.password_edit.setPlaceholderText("Votre mot de passe")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setMaxLength(128)
        self.password_edit.setClearButtonEnabled(True)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_edit)

        # Option "Se souvenir de moi" (pour plus tard)
        # self.remember_checkbox = QCheckBox("Se souvenir de moi")
        # self.remember_checkbox.setObjectName("rememberCheckbox")
        # form_layout.addWidget(self.remember_checkbox)

        main_layout.addLayout(form_layout)

        # --- Boutons ---
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.quit_button = QPushButton("Quitter")
        self.quit_button.setObjectName("quitButton")
        self.quit_button.setMinimumWidth(100)
        button_layout.addWidget(self.quit_button)

        self.login_button = QPushButton("Se connecter")
        self.login_button.setObjectName("loginButton")
        self.login_button.setMinimumWidth(140)
        self.login_button.setDefault(True)
        button_layout.addWidget(self.login_button)

        main_layout.addLayout(button_layout)

        # Focus initial
        self.username_edit.setFocus()

    def _connect_signals(self) -> None:
        """Connecte les signaux Qt."""
        self.login_button.clicked.connect(self._on_login_clicked)
        self.quit_button.clicked.connect(self.reject)
        self.username_edit.returnPressed.connect(self._on_login_clicked)
        self.password_edit.returnPressed.connect(self._on_login_clicked)

    def _on_login_clicked(self) -> None:
        """Gère le clic sur le bouton Se connecter."""
        username = self.username_edit.text().strip()
        password = self.password_edit.text()

        if not username:
            self._show_error("Veuillez entrer votre nom d'utilisateur.")
            self.username_edit.setFocus()
            return

        if not password:
            self._show_error("Veuillez entrer votre mot de passe.")
            self.password_edit.setFocus()
            return

        # Désactiver le bouton pendant le traitement
        self.login_button.setEnabled(False)
        self.login_button.setText("Connexion en cours...")
        QApplication.processEvents()

        try:
            request = LoginRequest(username=username, password=password)
            response = self._auth_service.login(request)

            logger.info(
                "Connexion réussie",
                extra={"user_id": response.user_id, "username": response.username}
            )

            self.accept()  # Ferme le dialogue avec Accepted

        except InvalidCredentialsError:
            self._show_error("Nom d'utilisateur ou mot de passe incorrect.")
            self.password_edit.clear()
            self.password_edit.setFocus()
        except InvalidUsernameError as e:
            self._show_error(str(e))
            self.username_edit.setFocus()
            self.username_edit.selectAll()
        except Exception as e:
            logger.exception("Erreur lors de la connexion")
            self._show_error(
                "Une erreur inattendue est survenue.\n"
                "Veuillez réessayer ou contacter le support."
            )
        finally:
            self.login_button.setEnabled(True)
            self.login_button.setText("Se connecter")

    def _show_error(self, message: str) -> None:
        """Affiche une boîte de dialogue d'erreur."""
        QMessageBox.critical(self, "Erreur de connexion", message)


# Import tardif pour éviter l'import circulaire
from PyQt6.QtWidgets import QApplication
