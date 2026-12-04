"""Dialogue de formulaire pour ajout/modification de machine."""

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
    QComboBox,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from app.application.services import MachineService, BrancheService
from app.application.dto.machine_dto import MachineCreateRequest, MachineUpdateRequest
from app.domain.exceptions.machine import (
    MachineAlreadyExistsError,
    InvalidMachineNameError,
    InvalidBrancheReferenceError,
)
from app.application.dto.machine_dto import MachineResponse
from app.application.dto.branche_dto import BrancheResponse


logger = logging.getLogger(__name__)


class MachineFormDialog(QDialog):
    """Dialogue pour créer ou modifier une machine."""

    def __init__(
        self,
        machine_service: MachineService,
        machine: MachineResponse | None = None,
        parent=None
    ):
        super().__init__(parent)
        self._machine_service = machine_service
        self._machine = machine  # None pour création, MachineResponse pour modification
        self._is_edit_mode = machine is not None
        self._setup_ui()
        self._connect_signals()

        if self._is_edit_mode:
            self._populate_form()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        title = "Modifier la machine" if self._is_edit_mode else "Ajouter une machine"
        self.setWindowTitle(f"Inspection Manager - {title}")
        self.setFixedSize(450, 420)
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
            "Modifiez les informations de la machine."
            if self._is_edit_mode
            else "Entrez les informations de la nouvelle machine."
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

        # Nom (obligatoire)
        nom_label = QLabel("Nom de la machine *")
        nom_label.setObjectName("fieldLabel")
        self.nom_edit = QLineEdit()
        self.nom_edit.setObjectName("nomEdit")
        self.nom_edit.setPlaceholderText("Ex: Tour CNC, Presse hydraulique...")
        self.nom_edit.setMaxLength(100)
        self.nom_edit.setClearButtonEnabled(True)
        form_layout.addWidget(nom_label)
        form_layout.addWidget(self.nom_edit)

        # Branche (obligatoire)
        branche_label = QLabel("Branche *")
        branche_label.setObjectName("fieldLabel")
        self.branche_combo = QComboBox()
        self.branche_combo.setObjectName("brancheCombo")
        self._load_branches()
        form_layout.addWidget(branche_label)
        form_layout.addWidget(self.branche_combo)

        # Numéro de série (optionnel)
        numero_serie_label = QLabel("Numéro de série")
        numero_serie_label.setObjectName("fieldLabel")
        self.numero_serie_edit = QLineEdit()
        self.numero_serie_edit.setObjectName("numeroSerieEdit")
        self.numero_serie_edit.setPlaceholderText("Ex: SN123456")
        self.numero_serie_edit.setMaxLength(50)
        self.numero_serie_edit.setClearButtonEnabled(True)
        form_layout.addWidget(numero_serie_label)
        form_layout.addWidget(self.numero_serie_edit)

        # Modèle (optionnel)
        modele_label = QLabel("Modèle")
        modele_label.setObjectName("fieldLabel")
        self.modele_edit = QLineEdit()
        self.modele_edit.setObjectName("modeleEdit")
        self.modele_edit.setPlaceholderText("Ex: DMG Mori, Haas VF-2...")
        self.modele_edit.setMaxLength(100)
        self.modele_edit.setClearButtonEnabled(True)
        form_layout.addWidget(modele_label)
        form_layout.addWidget(self.modele_edit)

        # Indice
        hint_label = QLabel(
            "• Le nom doit contenir entre 2 et 100 caractères\n"
            "• Le nom doit être unique au sein de la branche sélectionnée\n"
            "• La branche est obligatoire"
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

    def _load_branches(self) -> None:
        """Charge la liste des branches dans la combobox."""
        try:
            # Récupérer le service de branche depuis le service machine
            # On utilise la session factory du machine_service pour créer un BrancheService
            from app.application.services import BrancheService
            from app.infrastructure.database.session import get_session
            branche_service = BrancheService(session_factory=get_session)
            response = branche_service.list_branches()

            self.branche_combo.clear()
            for branche in response.branches:
                self.branche_combo.addItem(branche.nom, branche.id)
        except Exception as e:
            logger.exception("Erreur lors du chargement des branches")
            self.branche_combo.addItem("Erreur de chargement", -1)

    def _connect_signals(self) -> None:
        """Connecte les signaux Qt."""
        self.save_button.clicked.connect(self._on_save_clicked)
        self.cancel_button.clicked.connect(self.reject)
        self.nom_edit.returnPressed.connect(self._on_save_clicked)

    def _populate_form(self) -> None:
        """Remplit le formulaire avec les données de la machine à modifier."""
        if self._machine:
            self.nom_edit.setText(self._machine.nom)
            self.nom_edit.selectAll()

            # Sélectionner la bonne branche dans la combobox
            if self._machine.branche_id:
                index = self.branche_combo.findData(self._machine.branche_id)
                if index >= 0:
                    self.branche_combo.setCurrentIndex(index)

            if self._machine.numero_serie:
                self.numero_serie_edit.setText(self._machine.numero_serie)
            if self._machine.modele:
                self.modele_edit.setText(self._machine.modele)

    def _get_selected_branche_id(self) -> int:
        """Retourne l'ID de la branche sélectionnée."""
        index = self.branche_combo.currentIndex()
        if index >= 0:
            return self.branche_combo.itemData(index)
        return -1

    def _on_save_clicked(self) -> None:
        """Gère le clic sur le bouton Enregistrer."""
        nom = self.nom_edit.text().strip()
        branche_id = self._get_selected_branche_id()
        numero_serie = self.numero_serie_edit.text().strip() or None
        modele = self.modele_edit.text().strip() or None

        if not nom:
            self._show_error("Veuillez entrer un nom de machine.")
            self.nom_edit.setFocus()
            return

        if branche_id <= 0:
            self._show_error("Veuillez sélectionner une branche valide.")
            self.branche_combo.setFocus()
            return

        # Désactiver le bouton pendant le traitement
        self.save_button.setEnabled(False)
        action_text = "Modification..." if self._is_edit_mode else "Création..."
        self.save_button.setText(action_text)
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()

        try:
            if self._is_edit_mode:
                request = MachineUpdateRequest(
                    id=self._machine.id,
                    nom=nom,
                    branche_id=branche_id,
                    numero_serie=numero_serie,
                    modele=modele
                )
                self._machine_service.update_machine(request)
                logger.info("Machine modifiée", extra={"machine_id": self._machine.id, "nom": nom})
            else:
                request = MachineCreateRequest(
                    nom=nom,
                    branche_id=branche_id,
                    numero_serie=numero_serie,
                    modele=modele
                )
                self._machine_service.create_machine(request)
                logger.info("Machine créée", extra={"nom": nom, "branche_id": branche_id})

            self.accept()

        except MachineAlreadyExistsError:
            self._show_error(f"Une machine avec le nom « {nom} » existe déjà dans cette branche.")
            self.nom_edit.setFocus()
            self.nom_edit.selectAll()
        except InvalidMachineNameError as e:
            self._show_error(str(e))
            self.nom_edit.setFocus()
            self.nom_edit.selectAll()
        except InvalidBrancheReferenceError as e:
            self._show_error(str(e))
            self.branche_combo.setFocus()
        except Exception as e:
            logger.exception("Erreur lors de l'enregistrement de la machine")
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
