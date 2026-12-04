"""Dialogue de détail d'une inspection."""

import logging
from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QTableView,
    QHeaderView,
    QAbstractItemView,
    QScrollArea,
    QWidget,
    QFormLayout,
)
from PyQt6.QtCore import Qt, QAbstractTableModel, QModelIndex
from PyQt6.QtGui import QFont

from app.application.dto.inspection_dto import InspectionResponse


logger = logging.getLogger(__name__)


class AnomalieDetailTableModel(QAbstractTableModel):
    """Modèle de tableau pour l'affichage des anomalies dans le détail."""

    HEADERS = ["Criticité", "Description"]

    def __init__(self, anomalies: list = None):
        super().__init__()
        self._anomalies = anomalies or []

    def rowCount(self, parent=QModelIndex()) -> int:
        return len(self._anomalies)

    def columnCount(self, parent=QModelIndex()) -> int:
        return len(self.HEADERS)

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self._anomalies):
            return None

        anomalie = self._anomalies[index.row()]
        col = index.column()

        if role == Qt.ItemDataRole.DisplayRole:
            if col == 0:
                return anomalie.criticite
            elif col == 1:
                return anomalie.description
        elif role == Qt.ItemDataRole.TextAlignmentRole:
            if col == 0:
                return Qt.AlignmentFlag.AlignCenter
        elif role == Qt.ItemDataRole.ForegroundRole:
            if col == 0:
                from PyQt6.QtGui import QColor
                color_map = {
                    "Critique": QColor("#d32f2f"),
                    "Majeur": QColor("#f57c00"),
                    "Mineur": QColor("#388e3c"),
                    "Information": QColor("#1976d2"),
                }
                return color_map.get(anomalie.criticite)
        return None

    def headerData(self, section: int, orientation: Qt.Orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.HEADERS[section]
        return None


class InspectionDetailDialog(QDialog):
    """Dialogue affichant le détail complet d'une inspection."""

    def __init__(self, inspection: InspectionResponse, parent=None):
        super().__init__(parent)
        self._inspection = inspection
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        title = f"Détail inspection - {self._inspection.date_inspection.strftime('%d/%m/%Y')} {self._inspection.heure_inspection.strftime('%H:%M')}"
        self.setWindowTitle(title)
        self.resize(700, 600)
        self.setMinimumSize(600, 500)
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

        title_label = QLabel("Détail de l'inspection")
        title_label.setObjectName("dialogTitle")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel(
            f"Inspection du {self._inspection.date_inspection.strftime('%d/%m/%Y')} à {self._inspection.heure_inspection.strftime('%H:%M')}"
        )
        subtitle.setObjectName("dialogSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle)
        main_layout.addWidget(header_frame)

        # --- Séparateur ---
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setObjectName("separator")
        main_layout.addWidget(separator)

        # --- Informations principales (scrollable) ---
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(16)
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area, 1)

        # Informations de base
        info_frame = QFrame()
        info_frame.setObjectName("infoFrame")
        info_layout = QFormLayout(info_frame)
        info_layout.setSpacing(12)
        info_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        # Branche
        branche_label = QLabel("Branche")
        branche_label.setObjectName("detailFieldLabel")
        branche_value = QLabel(self._inspection.branche_nom or "—")
        branche_value.setObjectName("detailFieldValue")
        info_layout.addRow(branche_label, branche_value)

        # Machine
        machine_label = QLabel("Machine")
        machine_label.setObjectName("detailFieldLabel")
        machine_value = QLabel(self._inspection.machine_nom or "—")
        machine_value.setObjectName("detailFieldValue")
        info_layout.addRow(machine_label, machine_value)

        # Date et heure
        datetime_label = QLabel("Date et heure")
        datetime_label.setObjectName("detailFieldLabel")
        datetime_value = QLabel(
            f"{self._inspection.date_inspection.strftime('%d/%m/%Y')} à {self._inspection.heure_inspection.strftime('%H:%M')}"
        )
        datetime_value.setObjectName("detailFieldValue")
        info_layout.addRow(datetime_label, datetime_value)

        # Temps estimé
        temps_label = QLabel("Temps estimé")
        temps_label.setObjectName("detailFieldLabel")
        if self._inspection.temps_estime_minutes:
            temps_value = QLabel(self._inspection.temps_estime_formatted)
        else:
            temps_value = QLabel("Non spécifié")
        temps_value.setObjectName("detailFieldValue")
        info_layout.addRow(temps_label, temps_value)

        # Commentaire
        if self._inspection.commentaire:
            commentaire_label = QLabel("Commentaire")
            commentaire_label.setObjectName("detailFieldLabel")
            commentaire_value = QLabel(self._inspection.commentaire)
            commentaire_value.setObjectName("detailFieldValue")
            commentaire_value.setWordWrap(True)
            info_layout.addRow(commentaire_label, commentaire_value)

        # Date de création
        created_label = QLabel("Créée le")
        created_label.setObjectName("detailFieldLabel")
        created_value = QLabel(
            self._inspection.created_at.strftime("%d/%m/%Y %H:%M") if self._inspection.created_at else "—"
        )
        created_value.setObjectName("detailFieldValue")
        info_layout.addRow(created_label, created_value)

        scroll_layout.addWidget(info_frame)

        # --- Section Anomalies ---
        anomalies_header = QLabel("Anomalies constatées")
        anomalies_header.setObjectName("sectionTitle")
        anomalies_font = QFont()
        anomalies_font.setPointSize(12)
        anomalies_font.setBold(True)
        anomalies_header.setFont(anomalies_font)
        scroll_layout.addWidget(anomalies_header)

        if self._inspection.anomalies:
            anomalies_table = QTableView()
            anomalies_table.setObjectName("anomaliesDetailTable")
            anomalies_table.setAlternatingRowColors(True)
            anomalies_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
            anomalies_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            anomalies_table.verticalHeader().setVisible(False)
            anomalies_table.horizontalHeader().setStretchLastSection(True)
            anomalies_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            anomalies_table.setMaximumHeight(250)

            self.anomalies_model = AnomalieDetailTableModel(self._inspection.anomalies)
            anomalies_table.setModel(self.anomalies_model)

            scroll_layout.addWidget(anomalies_table)

            # Légende des criticités
            legend_label = QLabel(
                "Criticité : Critique (rouge) | Majeur (orange) | Mineur (vert) | Information (bleu)"
            )
            legend_label.setObjectName("legendLabel")
            legend_label.setWordWrap(True)
            scroll_layout.addWidget(legend_label)
        else:
            no_anomalies = QLabel("Aucune anomalie constatée pour cette inspection.")
            no_anomalies.setObjectName("emptyLabel")
            no_anomalies.setAlignment(Qt.AlignmentFlag.AlignCenter)
            scroll_layout.addWidget(no_anomalies)

        # --- Bouton de fermeture ---
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.close_button = QPushButton("Fermer")
        self.close_button.setObjectName("primaryButton")
        self.close_button.setMinimumWidth(120)
        self.close_button.clicked.connect(self.accept)
        button_layout.addWidget(self.close_button)

        main_layout.addLayout(button_layout)
