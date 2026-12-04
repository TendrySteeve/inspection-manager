"""Fenêtre d'historique et liste des inspections."""

import logging
from datetime import date
from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableView,
    QHeaderView,
    QMessageBox,
    QFrame,
    QAbstractItemView,
    QComboBox,
    QDateEdit,
    QLineEdit,
    QFormLayout,
)
from PyQt6.QtCore import Qt, QAbstractTableModel, QModelIndex, QSortFilterProxyModel
from PyQt6.QtGui import QFont, QAction

from app.application.services import InspectionService, BrancheService, MachineService, ExportService
from app.application.dto.inspection_dto import InspectionListResponse
from app.domain.exceptions.inspection import (
    InspectionNotFoundError,
    InspectionAlreadyExistsError,
    InvalidInspectionDataError,
)
from app.domain.entities.inspection import CriticiteLevel
from app.infrastructure.database.session import get_session
from PyQt6.QtWidgets import QFileDialog
from PyQt6.QtWidgets import QApplication


logger = logging.getLogger(__name__)


class InspectionTableModel(QAbstractTableModel):
    """Modèle de tableau pour l'affichage des inspections."""

    HEADERS = ["ID", "Date", "Heure", "Branche", "Machine", "Anomalies", "Temps estimé", "Créée le"]

    def __init__(self, inspections: list = None):
        super().__init__()
        self._inspections = inspections or []

    def rowCount(self, parent=QModelIndex()) -> int:
        return len(self._inspections)

    def columnCount(self, parent=QModelIndex()) -> int:
        return len(self.HEADERS)

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self._inspections):
            return None

        inspection = self._inspections[index.row()]
        col = index.column()

        if role == Qt.ItemDataRole.DisplayRole:
            if col == 0:
                return str(inspection.id)
            elif col == 1:
                return inspection.date_inspection.strftime("%d/%m/%Y") if inspection.date_inspection else ""
            elif col == 2:
                return inspection.heure_inspection.strftime("%H:%M") if inspection.heure_inspection else ""
            elif col == 3:
                return inspection.branche_nom or ""
            elif col == 4:
                return inspection.machine_nom or ""
            elif col == 5:
                return self._format_anomalies(inspection)
            elif col == 6:
                return f"{inspection.temps_estime_minutes} min" if inspection.temps_estime_minutes else ""
            elif col == 7:
                return inspection.created_at.strftime("%d/%m/%Y %H:%M") if inspection.created_at else ""
        elif role == Qt.ItemDataRole.TextAlignmentRole:
            if col == 0:
                return Qt.AlignmentFlag.AlignCenter
            elif col == 5:
                return Qt.AlignmentFlag.AlignCenter
        return None

    def _format_anomalies(self, inspection) -> str:
        """Formate l'affichage des anomalies avec indicateur de criticité."""
        if not inspection.anomalies:
            return "—"
        counts = {}
        for a in inspection.anomalies:
            counts[a.criticite] = counts.get(a.criticite, 0) + 1
        parts = []
        for criticite in ["Critique", "Majeur", "Mineur", "Information"]:
            if criticite in counts:
                parts.append(f"{criticite}: {counts[criticite]}")
        return " | ".join(parts) if parts else str(len(inspection.anomalies))

    def headerData(self, section: int, orientation: Qt.Orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.HEADERS[section]
        return None

    def update_data(self, inspections: list) -> None:
        """Met à jour les données du modèle."""
        self.beginResetModel()
        self._inspections = inspections
        self.endResetModel()

    def get_inspection_at(self, row: int):
        """Retourne l'inspection à la ligne donnée."""
        if 0 <= row < len(self._inspections):
            return self._inspections[row]
        return None


class InspectionListWindow(QDialog):
    """Fenêtre d'historique et consultation des inspections avec filtres."""

    def __init__(
        self,
        inspection_service: InspectionService,
        parent=None,
        machine_id: int | None = None,
        machine_nom: str | None = None
    ):
        super().__init__(parent)
        self._inspection_service = inspection_service
        self._machine_id = machine_id
        self._machine_nom = machine_nom
        self._setup_ui()
        self._connect_signals()
        self._load_inspections()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        title = "Inspection Manager - Historique des inspections"
        if self._machine_id and self._machine_nom:
            title += f" - Machine: {self._machine_nom}"
        self.setWindowTitle(title)
        self.resize(1100, 600)
        self.setMinimumSize(900, 500)

        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # --- En-tête avec titre et bouton ajout ---
        header_layout = QHBoxLayout()

        title_label = QLabel("Historique des inspections")
        if self._machine_id and self._machine_nom:
            title_label.setText(f"Inspections - Machine: {self._machine_nom}")
        title_label.setObjectName("windowTitle")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        self.add_button = QPushButton("+ Nouvelle inspection")
        self.add_button.setObjectName("primaryButton")
        self.add_button.setMinimumWidth(180)
        header_layout.addWidget(self.add_button)

        main_layout.addLayout(header_layout)

        # --- Zone de filtres ---
        filter_frame = QFrame()
        filter_frame.setObjectName("filterFrame")
        filter_layout = QVBoxLayout(filter_frame)
        filter_layout.setContentsMargins(12, 12, 12, 12)
        filter_layout.setSpacing(12)

        # Ligne 1 : Machine, Branche, Criticité
        filter_row1 = QHBoxLayout()

        # Machine
        machine_layout = QVBoxLayout()
        machine_label = QLabel("Machine")
        machine_label.setObjectName("filterLabel")
        self.machine_combo = QComboBox()
        self.machine_combo.setObjectName("machineCombo")
        self.machine_combo.addItem("Toutes les machines", -1)
        self._load_machines()
        if self._machine_id:
            index = self.machine_combo.findData(self._machine_id)
            if index >= 0:
                self.machine_combo.setCurrentIndex(index)
                self.machine_combo.setEnabled(False)
        machine_layout.addWidget(machine_label)
        machine_layout.addWidget(self.machine_combo)
        filter_row1.addLayout(machine_layout)

        # Branche
        branche_layout = QVBoxLayout()
        branche_label = QLabel("Branche")
        branche_label.setObjectName("filterLabel")
        self.branche_combo = QComboBox()
        self.branche_combo.setObjectName("brancheCombo")
        self.branche_combo.addItem("Toutes les branches", -1)
        self._load_branches()
        branche_layout.addWidget(branche_label)
        branche_layout.addWidget(self.branche_combo)
        filter_row1.addLayout(branche_layout)

        # Criticité
        criticite_layout = QVBoxLayout()
        criticite_label = QLabel("Criticité")
        criticite_label.setObjectName("filterLabel")
        self.criticite_combo = QComboBox()
        self.criticite_combo.setObjectName("criticiteCombo")
        self.criticite_combo.addItem("Toutes", "")
        for c in CriticiteLevel.values():
            self.criticite_combo.addItem(c, c)
        criticite_layout.addWidget(criticite_label)
        criticite_layout.addWidget(self.criticite_combo)
        filter_row1.addLayout(criticite_layout)

        filter_row1.addStretch()
        filter_layout.addLayout(filter_row1)

        # Ligne 2 : Période
        filter_row2 = QHBoxLayout()

        date_debut_layout = QVBoxLayout()
        date_debut_label = QLabel("Du")
        date_debut_label.setObjectName("filterLabel")
        self.date_debut_edit = QDateEdit()
        self.date_debut_edit.setObjectName("dateDebutEdit")
        self.date_debut_edit.setCalendarPopup(True)
        self.date_debut_edit.setDisplayFormat("dd/MM/yyyy")
        self.date_debut_edit.setSpecialValueText(" ")
        self.date_debut_edit.setDate(date.today())
        # Par défaut, pas de date de début (vider le champ)
        self.date_debut_edit.setDate(date(2000, 1, 1))
        date_debut_layout.addWidget(date_debut_label)
        date_debut_layout.addWidget(self.date_debut_edit)
        filter_row2.addLayout(date_debut_layout)

        date_fin_layout = QVBoxLayout()
        date_fin_label = QLabel("Au")
        date_fin_label.setObjectName("filterLabel")
        self.date_fin_edit = QDateEdit()
        self.date_fin_edit.setObjectName("dateFinEdit")
        self.date_fin_edit.setCalendarPopup(True)
        self.date_fin_edit.setDisplayFormat("dd/MM/yyyy")
        self.date_fin_edit.setSpecialValueText(" ")
        self.date_fin_edit.setDate(date.today())
        self.date_fin_edit.setDate(date(2099, 12, 31))
        date_fin_layout.addWidget(date_fin_label)
        date_fin_layout.addWidget(self.date_fin_edit)
        filter_row2.addLayout(date_fin_layout)

        # Bouton reset filtres
        self.reset_filters_button = QPushButton("Réinitialiser")
        self.reset_filters_button.setObjectName("secondaryButton")
        self.reset_filters_button.setMinimumWidth(100)
        filter_row2.addWidget(self.reset_filters_button)

        filter_row2.addStretch()
        filter_layout.addLayout(filter_row2)

        main_layout.addWidget(filter_frame)

        # --- Tableau ---
        self.table_view = QTableView()
        self.table_view.setObjectName("inspectionTable")
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_view.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_view.setSortingEnabled(True)
        self.table_view.verticalHeader().setVisible(False)
        self.table_view.horizontalHeader().setStretchLastSection(True)
        self.table_view.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table_view.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table_view.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table_view.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table_view.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table_view.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.table_view.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        self.table_view.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)

        self.table_model = InspectionTableModel()
        self.proxy_model = QSortFilterProxyModel()
        self.proxy_model.setSourceModel(self.table_model)
        self.table_view.setModel(self.proxy_model)

        main_layout.addWidget(self.table_view, 1)

        # --- État vide ---
        self.empty_label = QLabel(
            "Aucune inspection enregistrée.\nCliquez sur \"Nouvelle inspection\" pour commencer."
        )
        self.empty_label.setObjectName("emptyLabel")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)
        self.empty_label.hide()
        main_layout.addWidget(self.empty_label)

        # --- Barre de bas ---
        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()

        self.export_button = QPushButton("📥 Exporter Excel")
        self.export_button.setObjectName("secondaryButton")
        self.export_button.setMinimumWidth(140)
        bottom_layout.addWidget(self.export_button)

        self.refresh_button = QPushButton("Actualiser")
        self.refresh_button.setObjectName("secondaryButton")
        self.refresh_button.setMinimumWidth(100)
        bottom_layout.addWidget(self.refresh_button)

        self.detail_button = QPushButton("Voir le détail")
        self.detail_button.setObjectName("secondaryButton")
        self.detail_button.setMinimumWidth(120)
        self.detail_button.setEnabled(False)
        bottom_layout.addWidget(self.detail_button)

        self.close_button = QPushButton("Fermer")
        self.close_button.setObjectName("secondaryButton")
        self.close_button.setMinimumWidth(100)
        bottom_layout.addWidget(self.close_button)

        main_layout.addLayout(bottom_layout)

        # Menu contextuel
        self.table_view.setContextMenuPolicy(Qt.ContextMenuPolicy.ActionsContextMenu)
        self.edit_action = QAction("Modifier", self)
        self.delete_action = QAction("Supprimer", self)
        self.detail_action = QAction("Voir le détail", self)
        self.export_action = QAction("📥 Exporter la sélection", self)
        self.table_view.addAction(self.edit_action)
        self.table_view.addAction(self.delete_action)
        self.table_view.addAction(self.detail_action)
        self.table_view.addAction(self.export_action)

    def _load_machines(self) -> None:
        """Charge la liste des machines dans la combobox."""
        try:
            from app.application.services import MachineService
            from app.infrastructure.database.session import get_session
            machine_service = MachineService(session_factory=get_session)
            response = machine_service.list_machines(page_size=1000)
            for machine in response.machines:
                self.machine_combo.addItem(f"{machine.nom} ({machine.branche_nom})", machine.id)
        except Exception as e:
            logger.exception("Erreur lors du chargement des machines")
            self.machine_combo.addItem("Erreur de chargement", -1)

    def _load_branches(self) -> None:
        """Charge la liste des branches dans la combobox."""
        try:
            from app.application.services import BrancheService
            from app.infrastructure.database.session import get_session
            branche_service = BrancheService(session_factory=get_session)
            response = branche_service.list_branches(page_size=1000)
            for branche in response.branches:
                self.branche_combo.addItem(branche.nom, branche.id)
        except Exception as e:
            logger.exception("Erreur lors du chargement des branches")
            self.branche_combo.addItem("Erreur de chargement", -1)

    def _connect_signals(self) -> None:
        """Connecte les signaux Qt."""
        self.add_button.clicked.connect(self._on_add_clicked)
        self.refresh_button.clicked.connect(self._load_inspections)
        self.close_button.clicked.connect(self.accept)
        self.detail_button.clicked.connect(self._on_detail_clicked)
        self.export_button.clicked.connect(self._on_export_clicked)
        self.edit_action.triggered.connect(self._on_edit_clicked)
        self.delete_action.triggered.connect(self._on_delete_clicked)
        self.detail_action.triggered.connect(self._on_detail_clicked)
        self.export_action.triggered.connect(self._on_export_clicked)
        self.table_view.doubleClicked.connect(self._on_detail_clicked)
        self.table_view.selectionModel().selectionChanged.connect(self._on_selection_changed)
        self.reset_filters_button.clicked.connect(self._reset_filters)
        self.machine_combo.currentIndexChanged.connect(self._load_inspections)
        self.branche_combo.currentIndexChanged.connect(self._load_inspections)
        self.criticite_combo.currentIndexChanged.connect(self._load_inspections)
        self.date_debut_edit.dateChanged.connect(self._load_inspections)
        self.date_fin_edit.dateChanged.connect(self._load_inspections)

    def _on_selection_changed(self) -> None:
        """Active/désactive les boutons selon la sélection."""
        has_selection = len(self.table_view.selectionModel().selectedRows()) > 0
        self.detail_button.setEnabled(has_selection)
        self.edit_action.setEnabled(has_selection)
        self.delete_action.setEnabled(has_selection)
        self.detail_action.setEnabled(has_selection)

    def _reset_filters(self) -> None:
        """Réinitialise tous les filtres."""
        self.machine_combo.setCurrentIndex(0)
        self.branche_combo.setCurrentIndex(0)
        self.criticite_combo.setCurrentIndex(0)
        self.date_debut_edit.setDate(date(2000, 1, 1))
        self.date_fin_edit.setDate(date(2099, 12, 31))
        self._load_inspections()

    def _get_current_filters(self) -> dict:
        """Récupère les filtres actuels."""
        filters = {}
        machine_id = self.machine_combo.currentData()
        if machine_id and machine_id > 0:
            filters["machine_id"] = machine_id

        branche_id = self.branche_combo.currentData()
        if branche_id and branche_id > 0:
            filters["branche_id"] = branche_id

        criticite = self.criticite_combo.currentData()
        if criticite:
            filters["criticite"] = criticite

        date_debut = self.date_debut_edit.date().toPyDate()
        if date_debut > date(2000, 1, 1):
            filters["date_debut"] = date_debut

        date_fin = self.date_fin_edit.date().toPyDate()
        if date_fin < date(2099, 12, 31):
            filters["date_fin"] = date_fin

        return filters

    def _load_inspections(self) -> None:
        """Charge la liste des inspections depuis le service avec les filtres actuels."""
        try:
            filters = self._get_current_filters()
            response = self._inspection_service.list_inspections(**filters)
            self.table_model.update_data(response.inspections)

            # Gérer l'état vide
            if response.total == 0:
                self.table_view.hide()
                self.empty_label.show()
            else:
                self.table_view.show()
                self.empty_label.hide()

        except Exception as e:
            logger.exception("Erreur lors du chargement des inspections")
            QMessageBox.critical(
                self,
                "Erreur",
                f"Impossible de charger la liste des inspections :\n{str(e)}"
            )

    def _on_add_clicked(self) -> None:
        """Ouvre le formulaire d'ajout."""
        from app.presentation.windows.inspection_form_dialog import InspectionFormDialog
        dialog = InspectionFormDialog(
            self._inspection_service,
            machine_id=self._machine_id,
            machine_nom=self._machine_nom,
            parent=self
        )
        if dialog.exec() == InspectionFormDialog.DialogCode.Accepted:
            self._load_inspections()

    def _on_edit_clicked(self) -> None:
        """Ouvre le formulaire de modification pour l'inspection sélectionnée."""
        selection = self.table_view.selectionModel().selectedRows()
        if not selection:
            return

        proxy_index = selection[0]
        source_index = self.proxy_model.mapToSource(proxy_index)
        inspection = self.table_model.get_inspection_at(source_index.row())

        if inspection is None:
            return

        from app.presentation.windows.inspection_form_dialog import InspectionFormDialog
        dialog = InspectionFormDialog(
            self._inspection_service,
            inspection=inspection,
            parent=self
        )
        if dialog.exec() == InspectionFormDialog.DialogCode.Accepted:
            self._load_inspections()

    def _on_detail_clicked(self) -> None:
        """Ouvre le détail de l'inspection sélectionnée."""
        selection = self.table_view.selectionModel().selectedRows()
        if not selection:
            return

        proxy_index = selection[0]
        source_index = self.proxy_model.mapToSource(proxy_index)
        inspection = self.table_model.get_inspection_at(source_index.row())

        if inspection is None:
            return

        from app.presentation.windows.inspection_detail_dialog import InspectionDetailDialog
        dialog = InspectionDetailDialog(inspection, parent=self)
        dialog.exec()

    def _on_delete_clicked(self) -> None:
        """Supprime l'inspection sélectionnée après confirmation."""
        selection = self.table_view.selectionModel().selectedRows()
        if not selection:
            return

        proxy_index = selection[0]
        source_index = self.proxy_model.mapToSource(proxy_index)
        inspection = self.table_model.get_inspection_at(source_index.row())

        if inspection is None:
            return

        # Confirmation
        reply = QMessageBox.question(
            self,
            "Confirmer la suppression",
            f"Voulez-vous vraiment supprimer l'inspection du {inspection.date_inspection.strftime('%d/%m/%Y')} à {inspection.heure_inspection.strftime('%H:%M')} ?\n\n"
            f"Machine: {inspection.machine_nom}\n"
            f"Branche: {inspection.branche_nom}\n\n"
            "Cette action supprimera également toutes les anomalies associées et est irréversible.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            result = self._inspection_service.delete_inspection(inspection.id)
            if result:
                logger.info("Inspection supprimée", extra={"inspection_id": inspection.id})
                self._load_inspections()
            else:
                QMessageBox.warning(self, "Non trouvée", "L'inspection n'existe plus.")

        except Exception as e:
            logger.exception("Erreur lors de la suppression de l'inspection")
            error_msg = str(e)
            if "foreign key" in error_msg.lower() or "constraint" in error_msg.lower():
                QMessageBox.critical(
                    self,
                    "Suppression impossible",
                    "Impossible de supprimer cette inspection\n"
                    "car elle est référencée par d'autres données."
                )
            else:
                QMessageBox.critical(
                    self,
                    "Erreur",
                    f"Erreur lors de la suppression :\n{error_msg}"
                )

    def _on_export_clicked(self) -> None:
        """Exporte les inspections filtrées vers Excel."""
        # Boîte de dialogue pour choisir le fichier
        file_dialog = QFileDialog(self)
        file_dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        file_dialog.setNameFilter("Fichiers Excel (*.xlsx)")
        file_dialog.setDefaultSuffix("xlsx")

        # Nom de fichier suggéré avec date
        from datetime import date
        today = date.today().strftime("%Y%m%d")
        if self._machine_id and self._machine_nom:
            suggested_name = f"inspections_{self._machine_nom}_{today}.xlsx"
        else:
            suggested_name = f"inspections_{today}.xlsx"
        file_dialog.selectFile(suggested_name)

        if file_dialog.exec() != QFileDialog.DialogCode.Accepted:
            return

        file_path = file_dialog.selectedFiles()[0]

        # Récupérer les filtres actuels
        filters = self._get_current_filters()

        # Désactiver le bouton pendant l'export
        self.export_button.setEnabled(False)
        self.export_button.setText("⏳ Export...")
        QApplication.processEvents()

        try:
            # Créer le service d'export
            export_service = ExportService(self._inspection_service)

            # Lancer l'export
            result = export_service.export_inspections(
                file_path=file_path,
                machine_id=filters.get("machine_id"),
                branche_id=filters.get("branche_id"),
                date_debut=filters.get("date_debut"),
                date_fin=filters.get("date_fin"),
                criticite=filters.get("criticite"),
                include_filters_info=True
            )

            if result['success']:
                QMessageBox.information(
                    self,
                    "Export réussi",
                    f"{result['message']}\n\nFichier : {file_path}"
                )
                logger.info("Export Excel depuis l'interface", extra={"file_path": file_path, "count": result['count']})
            else:
                QMessageBox.critical(
                    self,
                    "Erreur d'export",
                    result['message']
                )

        except Exception as e:
            logger.exception("Erreur lors de l'export Excel")
            QMessageBox.critical(
                self,
                "Erreur",
                f"Une erreur inattendue est survenue lors de l'export :\n{str(e)}"
            )
        finally:
            self.export_button.setEnabled(True)
            self.export_button.setText("📥 Exporter Excel")
