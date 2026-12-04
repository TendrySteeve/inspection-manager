"""Dialogue de formulaire pour ajout/modification d'inspection avec anomalies."""

import logging
from datetime import date, time, datetime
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
    QDateEdit,
    QTimeEdit,
    QSpinBox,
    QTextEdit,
    QScrollArea,
    QWidget,
    QFormLayout,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from app.application.services import InspectionService, BrancheService, MachineService
from app.application.dto.inspection_dto import InspectionCreateRequest, InspectionUpdateRequest, AnomalieDTO
from app.domain.exceptions.inspection import (
    InspectionAlreadyExistsError,
    InvalidInspectionDataError,
    InvalidInspectionDateError,
    InvalidTempsEstimeError,
    MachineBrancheMismatchError,
    InvalidAnomalieDataError,
    InvalidCriticiteError,
)
from app.domain.exceptions.branche import BrancheNotFoundError
from app.domain.exceptions.machine import MachineNotFoundError
from app.application.dto.machine_dto import MachineResponse
from app.application.dto.branche_dto import BrancheResponse
from app.infrastructure.database.session import get_session
from app.domain.entities.inspection import CriticiteLevel


logger = logging.getLogger(__name__)


class AnomalieRowWidget(QWidget):
    """Widget représentant une ligne d'anomalie dans le formulaire."""

    def __init__(self, parent=None, anomalie: AnomalieDTO | None = None, on_delete=None):
        super().__init__(parent)
        self._on_delete = on_delete
        self._setup_ui()
        if anomalie:
            self.set_anomalie(anomalie)

    def _setup_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Description
        self.description_edit = QLineEdit()
        self.description_edit.setPlaceholderText("Description de l'anomalie *")
        self.description_edit.setMaxLength(1000)
        self.description_edit.setClearButtonEnabled(True)
        layout.addWidget(self.description_edit, 3)

        # Criticité
        self.criticite_combo = QComboBox()
        for c in CriticiteLevel.values():
            self.criticite_combo.addItem(c, c)
        self.criticite_combo.setCurrentText("Mineur")
        layout.addWidget(self.criticite_combo, 1)

        # Bouton supprimer
        self.delete_button = QPushButton("×")
        self.delete_button.setObjectName("deleteAnomalieButton")
        self.delete_button.setFixedSize(32, 32)
        self.delete_button.setToolTip("Supprimer cette anomalie")
        self.delete_button.clicked.connect(self._on_delete_clicked)
        layout.addWidget(self.delete_button)

    def _on_delete_clicked(self) -> None:
        if self._on_delete:
            self._on_delete(self)

    def get_anomalie_dto(self) -> AnomalieDTO:
        """Retourne un DTO AnomalieDTO à partir des champs du formulaire."""
        return AnomalieDTO(
            description=self.description_edit.text().strip(),
            criticite=self.criticite_combo.currentData()
        )

    def set_anomalie(self, anomalie: AnomalieDTO) -> None:
        """Remplit le widget avec les données d'une anomalie."""
        self.description_edit.setText(anomalie.description)
        index = self.criticite_combo.findData(anomalie.criticite)
        if index >= 0:
            self.criticite_combo.setCurrentIndex(index)

    def is_valid(self) -> tuple[bool, str]:
        """Valide les champs de l'anomalie."""
        description = self.description_edit.text().strip()
        if not description:
            return False, "La description de l'anomalie ne peut pas être vide"
        if len(description) > 1000:
            return False, "La description ne peut pas dépasser 1000 caractères"
        return True, ""


class InspectionFormDialog(QDialog):
    """Dialogue pour créer ou modifier une inspection avec ses anomalies."""

    def __init__(
        self,
        inspection_service: InspectionService,
        inspection: InspectionListResponse | None = None,
        machine_id: int | None = None,
        machine_nom: str | None = None,
        parent=None
    ):
        super().__init__(parent)
        self._inspection_service = inspection_service
        self._inspection = inspection  # None pour création, InspectionResponse pour modification
        self._is_edit_mode = inspection is not None
        self._machine_id = machine_id
        self._machine_nom = machine_nom
        self._anomalie_widgets: list[AnomalieRowWidget] = []

        self._setup_ui()
        self._connect_signals()

        if self._is_edit_mode:
            self._populate_form()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        title = "Modifier l'inspection" if self._is_edit_mode else "Nouvelle inspection"
        self.setWindowTitle(f"Inspection Manager - {title}")
        self.resize(700, 700)
        self.setMinimumSize(650, 600)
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
            "Modifiez les informations de l'inspection."
            if self._is_edit_mode
            else "Entrez les informations de la nouvelle inspection."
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

        # --- Formulaire principal (scrollable) ---
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(20)
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area, 1)

        # Machine et Branche (liées)
        machine_branche_layout = QHBoxLayout()
        machine_branche_layout.setSpacing(16)

        # Branche
        branche_layout = QVBoxLayout()
        branche_label = QLabel("Branche *")
        branche_label.setObjectName("fieldLabel")
        self.branche_combo = QComboBox()
        self.branche_combo.setObjectName("brancheCombo")
        self.branche_combo.currentIndexChanged.connect(self._on_branche_changed)
        self._load_branches()
        branche_layout.addWidget(branche_label)
        branche_layout.addWidget(self.branche_combo)
        machine_branche_layout.addLayout(branche_layout)

        # Machine
        machine_layout = QVBoxLayout()
        machine_label = QLabel("Machine *")
        machine_label.setObjectName("fieldLabel")
        self.machine_combo = QComboBox()
        self.machine_combo.setObjectName("machineCombo")
        self._load_machines()
        if self._machine_id:
            index = self.machine_combo.findData(self._machine_id)
            if index >= 0:
                self.machine_combo.setCurrentIndex(index)
                self.machine_combo.setEnabled(False)
        machine_layout.addWidget(machine_label)
        machine_layout.addWidget(self.machine_combo)
        machine_branche_layout.addLayout(machine_layout)

        scroll_layout.addLayout(machine_branche_layout)

        # Date et Heure
        datetime_layout = QHBoxLayout()
        datetime_layout.setSpacing(16)

        date_layout = QVBoxLayout()
        date_label = QLabel("Date d'inspection *")
        date_label.setObjectName("fieldLabel")
        self.date_edit = QDateEdit()
        self.date_edit.setObjectName("dateEdit")
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        self.date_edit.setDate(date.today())
        date_layout.addWidget(date_label)
        date_layout.addWidget(self.date_edit)
        datetime_layout.addLayout(date_layout)

        time_layout = QVBoxLayout()
        time_label = QLabel("Heure d'inspection *")
        time_label.setObjectName("fieldLabel")
        self.time_edit = QTimeEdit()
        self.time_edit.setObjectName("timeEdit")
        self.time_edit.setDisplayFormat("HH:mm")
        self.time_edit.setTime(time(9, 0))
        time_layout.addWidget(time_label)
        time_layout.addWidget(self.time_edit)
        datetime_layout.addLayout(time_layout)

        scroll_layout.addLayout(datetime_layout)

        # Temps estimé et Commentaire
        form_layout = QFormLayout()
        form_layout.setSpacing(16)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        # Temps estimé
        temps_label = QLabel("Temps estimé (minutes)")
        temps_label.setObjectName("fieldLabel")
        self.temps_spin = QSpinBox()
        self.temps_spin.setObjectName("tempsSpin")
        self.temps_spin.setRange(0, 9999)
        self.temps_spin.setSpecialValueText("Non spécifié")
        form_layout.addRow(temps_label, self.temps_spin)

        # Commentaire
        commentaire_label = QLabel("Commentaire")
        commentaire_label.setObjectName("fieldLabel")
        self.commentaire_edit = QTextEdit()
        self.commentaire_edit.setObjectName("commentaireEdit")
        self.commentaire_edit.setPlaceholderText("Commentaire complémentaire (max 2000 caractères)")
        self.commentaire_edit.setMaximumHeight(80)
        form_layout.addRow(commentaire_label, self.commentaire_edit)

        scroll_layout.addLayout(form_layout)

        # --- Section Anomalies ---
        anomalies_header = QLabel("Anomalies constatées")
        anomalies_header.setObjectName("sectionTitle")
        anomalies_font = QFont()
        anomalies_font.setPointSize(12)
        anomalies_font.setBold(True)
        anomalies_header.setFont(anomalies_font)
        scroll_layout.addWidget(anomalies_header)

        # Conteneur pour les lignes d'anomalies
        self.anomalies_container = QWidget()
        self.anomalies_layout = QVBoxLayout(self.anomalies_container)
        self.anomalies_layout.setContentsMargins(0, 0, 0, 0)
        self.anomalies_layout.setSpacing(8)
        scroll_layout.addWidget(self.anomalies_container)

        # Bouton ajouter anomalie
        self.add_anomalie_button = QPushButton("+ Ajouter une anomalie")
        self.add_anomalie_button.setObjectName("secondaryButton")
        self.add_anomalie_button.clicked.connect(self._on_add_anomalie)
        scroll_layout.addWidget(self.add_anomalie_button)

        # Indices
        hint_label = QLabel(
            "• La date, l'heure, la branche et la machine sont obligatoires\n"
            "• Le temps estimé doit être entre 0 et 9999 minutes\n"
            "• Le commentaire ne peut pas dépasser 2000 caractères\n"
            "• Chaque anomalie doit avoir une description et une criticité\n"
            "• La criticité doit être : Critique, Majeur, Mineur ou Information"
        )
        hint_label.setObjectName("hintLabel")
        hint_label.setWordWrap(True)
        scroll_layout.addWidget(hint_label)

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
        self.date_edit.setFocus()

    def _load_branches(self) -> None:
        """Charge la liste des branches dans la combobox."""
        try:
            branche_service = BrancheService(session_factory=get_session)
            response = branche_service.list_branches(page_size=1000)
            self.branche_combo.clear()
            self.branche_combo.addItem("Sélectionner une branche", -1)
            for branche in response.branches:
                self.branche_combo.addItem(branche.nom, branche.id)
        except Exception as e:
            logger.exception("Erreur lors du chargement des branches")
            self.branche_combo.addItem("Erreur de chargement", -1)

    def _load_machines(self, branche_id: int | None = None) -> None:
        """Charge la liste des machines dans la combobox, optionnellement filtrée par branche."""
        try:
            machine_service = MachineService(session_factory=get_session)
            if branche_id and branche_id > 0:
                response = machine_service.list_machines(branche_id=branche_id, page_size=1000)
            else:
                response = machine_service.list_machines(page_size=1000)

            current_id = self.machine_combo.currentData() if self.machine_combo.count() > 0 else None
            self.machine_combo.clear()
            self.machine_combo.addItem("Sélectionner une machine", -1)
            for machine in response.machines:
                self.machine_combo.addItem(f"{machine.nom} ({machine.branche_nom})", machine.id)

            # Restaurer la sélection si possible
            if current_id:
                index = self.machine_combo.findData(current_id)
                if index >= 0:
                    self.machine_combo.setCurrentIndex(index)
        except Exception as e:
            logger.exception("Erreur lors du chargement des machines")
            self.machine_combo.addItem("Erreur de chargement", -1)

    def _on_branche_changed(self) -> None:
        """Filtre les machines quand la branche change."""
        branche_id = self.branche_combo.currentData()
        if branche_id and branche_id > 0:
            self._load_machines(branche_id)
        else:
            self._load_machines()

    def _on_add_anomalie(self) -> None:
        """Ajoute une ligne d'anomalie vide."""
        widget = AnomalieRowWidget(on_delete=self._on_delete_anomalie)
        self.anomalies_layout.addWidget(widget)
        self._anomalie_widgets.append(widget)
        widget.description_edit.setFocus()

    def _on_delete_anomalie(self, widget: AnomalieRowWidget) -> None:
        """Supprime une ligne d'anomalie."""
        self.anomalies_layout.removeWidget(widget)
        self._anomalie_widgets.remove(widget)
        widget.deleteLater()

    def _connect_signals(self) -> None:
        """Connecte les signaux Qt."""
        self.save_button.clicked.connect(self._on_save_clicked)
        self.cancel_button.clicked.connect(self.reject)

    def _populate_form(self) -> None:
        """Remplit le formulaire avec les données de l'inspection à modifier."""
        if not self._inspection:
            return

        # Branche
        if self._inspection.branche_id:
            index = self.branche_combo.findData(self._inspection.branche_id)
            if index >= 0:
                self.branche_combo.setCurrentIndex(index)

        # Machine - sera chargée après le changement de branche
        if self._inspection.machine_id:
            index = self.machine_combo.findData(self._inspection.machine_id)
            if index >= 0:
                self.machine_combo.setCurrentIndex(index)

        # Date et heure
        if self._inspection.date_inspection:
            self.date_edit.setDate(self._inspection.date_inspection)
        if self._inspection.heure_inspection:
            self.time_edit.setTime(self._inspection.heure_inspection)

        # Temps estimé
        if self._inspection.temps_estime_minutes:
            self.temps_spin.setValue(self._inspection.temps_estime_minutes)

        # Commentaire
        if self._inspection.commentaire:
            self.commentaire_edit.setText(self._inspection.commentaire)

        # Anomalies
        if self._inspection.anomalies:
            for anomalie in self._inspection.anomalies:
                widget = AnomalieRowWidget(anomalie=anomalie, on_delete=self._on_delete_anomalie)
                self.anomalies_layout.addWidget(widget)
                self._anomalie_widgets.append(widget)

    def _get_selected_branche_id(self) -> int:
        index = self.branche_combo.currentIndex()
        if index >= 0:
            return self.branche_combo.itemData(index)
        return -1

    def _get_selected_machine_id(self) -> int:
        index = self.machine_combo.currentIndex()
        if index >= 0:
            return self.machine_combo.itemData(index)
        return -1

    def _collect_anomalies(self) -> list[AnomalieDTO]:
        """Collecte et valide les anomalies du formulaire."""
        anomalies = []
        for widget in self._anomalie_widgets:
            valid, error = widget.is_valid()
            if not valid:
                raise InvalidAnomalieDataError(error)
            dto = widget.get_anomalie_dto()
            anomalies.append(dto)
        return anomalies

    def _on_save_clicked(self) -> None:
        """Gère le clic sur le bouton Enregistrer."""
        # Validation des champs obligatoires
        branche_id = self._get_selected_branche_id()
        if branche_id <= 0:
            self._show_error("Veuillez sélectionner une branche.")
            self.branche_combo.setFocus()
            return

        machine_id = self._get_selected_machine_id()
        if machine_id <= 0:
            self._show_error("Veuillez sélectionner une machine.")
            self.machine_combo.setFocus()
            return

        # Valider les anomalies
        try:
            anomalies = self._collect_anomalies()
        except InvalidAnomalieDataError as e:
            self._show_error(str(e))
            return

        # Désactiver le bouton pendant le traitement
        self.save_button.setEnabled(False)
        action_text = "Modification..." if self._is_edit_mode else "Création..."
        self.save_button.setText(action_text)
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()

        try:
            if self._is_edit_mode:
                request = InspectionUpdateRequest(
                    id=self._inspection.id,
                    date_inspection=self.date_edit.date().toPyDate(),
                    heure_inspection=self.time_edit.time().toPyTime(),
                    branche_id=branche_id,
                    machine_id=machine_id,
                    temps_estime_minutes=self.temps_spin.value() if self.temps_spin.value() > 0 else None,
                    commentaire=self.commentaire_edit.toPlainText().strip() or None,
                    anomalies=anomalies
                )
                self._inspection_service.update_inspection(request)
                logger.info("Inspection modifiée", extra={"inspection_id": self._inspection.id})
            else:
                request = InspectionCreateRequest(
                    date_inspection=self.date_edit.date().toPyDate(),
                    heure_inspection=self.time_edit.time().toPyTime(),
                    branche_id=branche_id,
                    machine_id=machine_id,
                    temps_estime_minutes=self.temps_spin.value() if self.temps_spin.value() > 0 else None,
                    commentaire=self.commentaire_edit.toPlainText().strip() or None,
                    anomalies=anomalies
                )
                self._inspection_service.create_inspection(request)
                logger.info("Inspection créée", extra={"branche_id": branche_id, "machine_id": machine_id})

            self.accept()

        except InspectionAlreadyExistsError:
            self._show_error(
                f"Une inspection existe déjà pour cette machine "
                f"le {self.date_edit.date().toString('dd/MM/yyyy')} à {self.time_edit.time().toString('HH:mm')}."
            )
        except MachineBrancheMismatchError as e:
            self._show_error(str(e))
            self.machine_combo.setFocus()
        except BrancheNotFoundError as e:
            self._show_error(str(e))
            self.branche_combo.setFocus()
        except MachineNotFoundError as e:
            self._show_error(str(e))
            self.machine_combo.setFocus()
        except InvalidInspectionDateError as e:
            self._show_error(str(e))
            self.date_edit.setFocus()
        except InvalidTempsEstimeError as e:
            self._show_error(str(e))
            self.temps_spin.setFocus()
        except InvalidCriticiteError as e:
            self._show_error(str(e))
        except InvalidAnomalieDataError as e:
            self._show_error(str(e))
        except Exception as e:
            logger.exception("Erreur lors de l'enregistrement de l'inspection")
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
