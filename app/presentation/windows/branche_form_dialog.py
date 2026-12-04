"""Dialogue de formulaire pour ajout/modification de branche."""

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

from app.application.services import BrancheService
from app.application.dto.branche_dto import BrancheCreateRequest, BrancheUpdateRequest
from app.domain.exceptions.branche import (
    BrancheAlreadyExistsError,
    InvalidBrancheNameError,
)
from app.application.dto.branche_dto import BrancheResponse


logger = logging.getLogger(__name__)


class BrancheFormDialog(QDialog):
    """Dialogue pour créer ou modifier une branche."""

    def __init__(
        self,
        branche_service: BrancheService,
        branche: BrancheResponse | None = None,
        parent=None
    ):
        super().__init__(parent)
        self._branche_service = branche_service
        self._branche = branche  # None pour création, BrancheResponse pour modification
        self._is_edit_mode = branche is not None
        self._setup_ui()
        self._connect_signals()

        if self._is_edit_mode:
            self._populate_form()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        title = "Modifier la branche" if self._is_edit_mode else "Ajouter une branche"
        self.setWindowTitle(f"Inspection Manager - {title}")
        self.setFixedSize(450, 300)
        self.setModal(True)
        self.setWindowFlags(
            self.windowFlags()
            & ~Qt.WindowType.WindowContextHelpButtonHint
            | Qt.WindowType.MSWindowsFixedSizeDialogHint
        )

        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # --- En-tête ---
        header_frame = QFrame()
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setObjectName("dialogTitle")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle_text = (
            "Modifiez le nom de la branche."
            if self._is_edit_mode
            else "Entrez le nom de la nouvelle branche."
        )
        subtitle = QLabel(subtitle_text)
        subtitle.setObjectName("dialogSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setWordWrap(True)

        header_layout.addWidget(title_label)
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

        nom_label = QLabel("Nom de la branche *")
        nom_label.setObjectName("fieldLabel")
        self.nom_edit = QLineEdit()
        self.nom_edit.setObjectName("nomEdit")
        self.nom_edit.setPlaceholderText("Ex: Production, Maintenance, Qualité...")
        self.nom_edit.setMaxLength(100)
        self.nom_edit.setClearButtonEnabled(True)
        form_layout.addWidget(nom_label)
        form_layout.addWidget(self.nom_edit)

        # Indice
        hint_label = QLabel(
            "• Le nom doit contenir entre 2 et 100 caractères\n"
            "• Le nom doit être unique"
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

        action_text = "Modifier" if self._is_edit_mode else "Créer"
        self.save_button = QPushButton(action_text)
        self.save_button.setObjectName("saveButton")
        self.save_button.setMinimumWidth(120)
        self.save_button.setDefault(True)
        button_layout.addWidget(self.save_button)

        main_layout.addLayout(button_layout)

        # Focus initial
        self.nom_edit.setFocus()

    def _connect_signals(self) -> None:
        """Connecte les signaux Qt."""
        self.save_button.clicked.connect(self._on_save_clicked)
        self.cancel_button.clicked.connect(self.reject)
        self.nom_edit.returnPressed.connect(self._on_save_clicked)

    def _populate_form(self) -> None:
        """Remplit le formulaire avec les données de la branche à modifier."""
        if self._branche:
            self.nom_edit.setText(self._branche.nom)
            self.nom_edit.selectAll()

    def _on_save_clicked(self) -> None:
        """Gère le clic sur le bouton Enregistrer."""
        nom = self.nom_edit.text().strip()

        if not nom:
            self._show_error("Veuillez entrer un nom de branche.")
            self.nom_edit.setFocus()
            return

        # Désactiver le bouton pendant le traitement
        self.save_button.setEnabled(False)
        action_text = "Modification..." if self._is_edit_mode else "Création..."
        self.save_button.setText(action_text)
        QApplication.processEvents()

        try:
            if self._is_edit_mode:
                request = BrancheUpdateRequest(id=self._branche.id, nom=nom)
                self._branche_service.update_branche(request)
                logger.info("Branche modifiée", extra={"branche_id": self._branche.id, "nom": nom})
            else:
                request = BrancheCreateRequest(nom=nom)
                self._branche_service.create_branche(request)
                logger.info("Branche créée", extra={"nom": nom})

            self.accept()

        except BrancheAlreadyExistsError:
            self._show_error(f"Une branche avec le nom « {nom} » existe déjà.")
            self.nom_edit.setFocus()
            self.nom_edit.selectAll()
        except InvalidBrancheNameError as e:
            self._show_error(str(e))
            self.nom_edit.setFocus()
            self.nom_edit.selectAll()
        except Exception as e:
            logger.exception("Erreur lors de l'enregistrement de la branche")
            self._show_error(
                "Une erreur inattendue est survenue.\n"
                "Veuillez réessayer ou contacter le support."
            )
        finally:
            self.save_button.setEnabled(True)
            action_text = "Modifier" if self._is_edit_mode else "Créer"
            self.save_button.setText(action_text)

    def _show_error(self, message: str) -> None:
        """Affiche une boîte de dialogue d'erreur."""
        QMessageBox.critical(self, "Erreur", message)


# Import tardif pour éviter l'import circulaire
from PyQt6.QtWidgets import QApplication
