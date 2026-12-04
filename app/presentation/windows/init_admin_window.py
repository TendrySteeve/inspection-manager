"""Fenêtre d'initialisation du premier administrateur."""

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
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from app.application.services import AuthService
from app.application.dto.auth_dto import InitAdminRequest
from app.domain.exceptions.auth import (
    AdminAlreadyInitializedError,
    WeakPasswordError,
    InvalidUsernameError,
)


logger = logging.getLogger(__name__)


class InitAdminWindow(QDialog):
    """Dialogue de création du premier compte administrateur.

    Affiché uniquement lors du premier lancement de l'application.
    """

    def __init__(self, auth_service: AuthService, parent=None):
        super().__init__(parent)
        self._auth_service = auth_service
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        self.setWindowTitle("Inspection Manager - Première configuration")
        self.setFixedSize(480, 520)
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

        title = QLabel("Première configuration")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)

        subtitle = QLabel(
            "Aucun compte administrateur n'existe encore.\n"
            "Créez le premier compte pour accéder à l'application."
        )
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
        self.username_edit.setPlaceholderText("Ex: admin")
        self.username_edit.setMaxLength(50)
        self.username_edit.setClearButtonEnabled(True)
        form_layout.addWidget(username_label)
        form_layout.addWidget(self.username_edit)

        # Mot de passe
        password_label = QLabel("Mot de passe")
        password_label.setObjectName("fieldLabel")
        self.password_edit = QLineEdit()
        self.password_edit.setObjectName("passwordEdit")
        self.password_edit.setPlaceholderText("Minimum 8 caractères")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setMaxLength(128)
        self.password_edit.setClearButtonEnabled(True)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_edit)

        # Confirmation mot de passe
        confirm_label = QLabel("Confirmer le mot de passe")
        confirm_label.setObjectName("fieldLabel")
        self.confirm_edit = QLineEdit()
        self.confirm_edit.setObjectName("confirmEdit")
        self.confirm_edit.setPlaceholderText("Répétez le mot de passe")
        self.confirm_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_edit.setMaxLength(128)
        self.confirm_edit.setClearButtonEnabled(True)
        form_layout.addWidget(confirm_label)
        form_layout.addWidget(self.confirm_edit)

        # Indice de politique
        hint_label = QLabel(
            "• Le nom d'utilisateur doit contenir 3 à 50 caractères (lettres, chiffres, _ et -)\n"
            "• Le mot de passe doit contenir au moins 8 caractères"
        )
        hint_label.setObjectName("hintLabel")
        hint_label.setWordWrap(True)
        form_layout.addWidget(hint_label)

        main_layout.addLayout(form_layout)

        # --- Boutons ---
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.cancel_button = QPushButton("Annuler")
        self.cancel_button.setObjectName("cancelButton")
        self.cancel_button.setMinimumWidth(100)
        button_layout.addWidget(self.cancel_button)

        self.create_button = QPushButton("Créer le compte")
        self.create_button.setObjectName("createButton")
        self.create_button.setMinimumWidth(140)
        self.create_button.setDefault(True)
        button_layout.addWidget(self.create_button)

        main_layout.addLayout(button_layout)

        # Focus initial
        self.username_edit.setFocus()

    def _connect_signals(self) -> None:
        """Connecte les signaux Qt."""
        self.create_button.clicked.connect(self._on_create_clicked)
        self.cancel_button.clicked.connect(self.reject)
        # Entrée dans les champs valide le formulaire
        self.username_edit.returnPressed.connect(self._on_create_clicked)
        self.password_edit.returnPressed.connect(self._on_create_clicked)
        self.confirm_edit.returnPressed.connect(self._on_create_clicked)

    def _on_create_clicked(self) -> None:
        """Gère le clic sur le bouton Créer."""
        username = self.username_edit.text().strip()
        password = self.password_edit.text()
        confirm = self.confirm_edit.text()

        # Validation côté client basique
        if not username:
            self._show_error("Veuillez entrer un nom d'utilisateur.")
            self.username_edit.setFocus()
            return

        if not password:
            self._show_error("Veuillez entrer un mot de passe.")
            self.password_edit.setFocus()
            return

        if password != confirm:
            self._show_error("Les mots de passe ne correspondent pas.")
            self.confirm_edit.setFocus()
            self.confirm_edit.selectAll()
            return

        # Désactiver le bouton pendant le traitement
        self.create_button.setEnabled(False)
        self.create_button.setText("Création en cours...")
        QApplication.processEvents()

        try:
            request = InitAdminRequest(
                username=username,
                password=password,
                password_confirm=confirm,
            )
            response = self._auth_service.initialize_admin(request)

            logger.info(
                "Compte administrateur initialisé",
                extra={"user_id": response.user_id, "username": response.username}
            )

            QMessageBox.information(
                self,
                "Succès",
                f"Le compte administrateur « {response.username} » a été créé avec succès.\n"
                "Vous pouvez maintenant vous connecter."
            )

            self.accept()  # Ferme le dialogue avec Accepted

        except AdminAlreadyInitializedError:
            self._show_error(
                "Un compte administrateur existe déjà.\n"
                "Veuillez utiliser l'écran de connexion."
            )
        except InvalidUsernameError as e:
            self._show_error(str(e))
            self.username_edit.setFocus()
            self.username_edit.selectAll()
        except WeakPasswordError as e:
            self._show_error(str(e))
            self.password_edit.setFocus()
            self.password_edit.selectAll()
        except ValueError as e:
            self._show_error(str(e))
        except Exception as e:
            logger.exception("Erreur lors de l'initialisation de l'admin")
            self._show_error(
                "Une erreur inattendue est survenue.\n"
                "Veuillez réessayer ou contacter le support."
            )
        finally:
            self.create_button.setEnabled(True)
            self.create_button.setText("Créer le compte")

    def _show_error(self, message: str) -> None:
        """Affiche une boîte de dialogue d'erreur."""
        QMessageBox.critical(self, "Erreur", message)

    def closeEvent(self, event):
        """Empêche la fermeture sans créer de compte (premier lancement obligatoire)."""
        # On ne permet pas de fermer sans créer le compte
        # L'utilisateur doit soit créer le compte, soit quitter l'application
        event.ignore()
        self._show_error(
            "La création du compte administrateur est obligatoire\n"
            "pour utiliser l'application pour la première fois."
        )


# Import tardif pour éviter l'import circulaire
from PyQt6.QtWidgets import QApplication
