"""Fenêtre de liste des branches."""

import logging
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
)
from PyQt6.QtCore import Qt, QAbstractTableModel, QModelIndex, QSortFilterProxyModel
from PyQt6.QtGui import QFont, QAction

from app.application.services import BrancheService
from app.application.dto.branche_dto import BrancheCreateRequest, BrancheUpdateRequest
from app.domain.exceptions.branche import (
    BrancheNotFoundError,
    BrancheAlreadyExistsError,
    InvalidBrancheNameError,
)
from app.presentation.windows.branche_form_dialog import BrancheFormDialog


logger = logging.getLogger(__name__)


class BrancheTableModel(QAbstractTableModel):
    """Modèle de tableau pour l'affichage des branches."""

    HEADERS = ["ID", "Nom", "Créée le"]

    def __init__(self, branches: list = None):
        super().__init__()
        self._branches = branches or []

    def rowCount(self, parent=QModelIndex()) -> int:
        return len(self._branches)

    def columnCount(self, parent=QModelIndex()) -> int:
        return len(self.HEADERS)

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self._branches):
            return None

        branche = self._branches[index.row()]
        col = index.column()

        if role == Qt.ItemDataRole.DisplayRole:
            if col == 0:
                return str(branche.id)
            elif col == 1:
                return branche.nom
            elif col == 2:
                return branche.created_at.strftime("%d/%m/%Y %H:%M") if branche.created_at else ""
        elif role == Qt.ItemDataRole.TextAlignmentRole:
            if col == 0:
                return Qt.AlignmentFlag.AlignCenter
        return None

    def headerData(self, section: int, orientation: Qt.Orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.HEADERS[section]
        return None

    def update_data(self, branches: list) -> None:
        """Met à jour les données du modèle."""
        self.beginResetModel()
        self._branches = branches
        self.endResetModel()

    def get_branche_at(self, row: int):
        """Retourne la branche à la ligne donnée."""
        if 0 <= row < len(self._branches):
            return self._branches[row]
        return None


class BrancheListWindow(QDialog):
    """Fenêtre de consultation et gestion des branches."""

    def __init__(self, branche_service: BrancheService, parent=None):
        super().__init__(parent)
        self._branche_service = branche_service
        self._setup_ui()
        self._connect_signals()
        self._load_branches()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        self.setWindowTitle("Inspection Manager - Gestion des branches")
        self.resize(700, 500)
        self.setMinimumSize(600, 400)

        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # --- En-tête avec titre et bouton ajout ---
        header_layout = QHBoxLayout()

        title = QLabel("Branches")
        title.setObjectName("windowTitle")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.add_button = QPushButton("+ Ajouter une branche")
        self.add_button.setObjectName("primaryButton")
        self.add_button.setMinimumWidth(180)
        header_layout.addWidget(self.add_button)

        main_layout.addLayout(header_layout)

        # --- Tableau ---
        self.table_view = QTableView()
        self.table_view.setObjectName("brancheTable")
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_view.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_view.setSortingEnabled(True)
        self.table_view.verticalHeader().setVisible(False)
        self.table_view.horizontalHeader().setStretchLastSection(True)
        self.table_view.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table_view.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table_view.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

        self.table_model = BrancheTableModel()
        self.proxy_model = QSortFilterProxyModel()
        self.proxy_model.setSourceModel(self.table_model)
        self.table_view.setModel(self.proxy_model)

        main_layout.addWidget(self.table_view, 1)

        # --- État vide ---
        self.empty_label = QLabel("Aucune branche enregistrée.\nCliquez sur \"Ajouter une branche\" pour commencer.")
        self.empty_label.setObjectName("emptyLabel")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)
        self.empty_label.hide()
        main_layout.addWidget(self.empty_label)

        # --- Barre de bas ---
        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()

        self.refresh_button = QPushButton("Actualiser")
        self.refresh_button.setObjectName("secondaryButton")
        self.refresh_button.setMinimumWidth(100)
        bottom_layout.addWidget(self.refresh_button)

        self.close_button = QPushButton("Fermer")
        self.close_button.setObjectName("secondaryButton")
        self.close_button.setMinimumWidth(100)
        bottom_layout.addWidget(self.close_button)

        main_layout.addLayout(bottom_layout)

        # Menu contextuel
        self.table_view.setContextMenuPolicy(Qt.ContextMenuPolicy.ActionsContextMenu)
        self.edit_action = QAction("Modifier", self)
        self.delete_action = QAction("Supprimer", self)
        self.table_view.addAction(self.edit_action)
        self.table_view.addAction(self.delete_action)

    def _connect_signals(self) -> None:
        """Connecte les signaux Qt."""
        self.add_button.clicked.connect(self._on_add_clicked)
        self.refresh_button.clicked.connect(self._load_branches)
        self.close_button.clicked.connect(self.accept)
        self.edit_action.triggered.connect(self._on_edit_clicked)
        self.delete_action.triggered.connect(self._on_delete_clicked)
        self.table_view.doubleClicked.connect(self._on_edit_clicked)

    def _load_branches(self) -> None:
        """Charge la liste des branches depuis le service."""
        try:
            response = self._branche_service.list_branches()
            self.table_model.update_data(response.branches)

            # Gérer l'état vide
            if response.total == 0:
                self.table_view.hide()
                self.empty_label.show()
            else:
                self.table_view.show()
                self.empty_label.hide()

        except Exception as e:
            logger.exception("Erreur lors du chargement des branches")
            QMessageBox.critical(
                self,
                "Erreur",
                f"Impossible de charger la liste des branches :\n{str(e)}"
            )

    def _on_add_clicked(self) -> None:
        """Ouvre le formulaire d'ajout."""
        dialog = BrancheFormDialog(self._branche_service, parent=self)
        if dialog.exec() == BrancheFormDialog.DialogCode.Accepted:
            self._load_branches()

    def _on_edit_clicked(self) -> None:
        """Ouvre le formulaire de modification pour la branche sélectionnée."""
        selection = self.table_view.selectionModel().selectedRows()
        if not selection:
            return

        # Obtenir la branche via le proxy model
        proxy_index = selection[0]
        source_index = self.proxy_model.mapToSource(proxy_index)
        branche = self.table_model.get_branche_at(source_index.row())

        if branche is None:
            return

        dialog = BrancheFormDialog(self._branche_service, branche=branche, parent=self)
        if dialog.exec() == BrancheFormDialog.DialogCode.Accepted:
            self._load_branches()

    def _on_delete_clicked(self) -> None:
        """Supprime la branche sélectionnée après confirmation."""
        selection = self.table_view.selectionModel().selectedRows()
        if not selection:
            return

        proxy_index = selection[0]
        source_index = self.proxy_model.mapToSource(proxy_index)
        branche = self.table_model.get_branche_at(source_index.row())

        if branche is None:
            return

        # Confirmation
        reply = QMessageBox.question(
            self,
            "Confirmer la suppression",
            f"Voulez-vous vraiment supprimer la branche « {branche.nom} » ?\n\n"
            "Cette action est irréversible.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            result = self._branche_service.delete_branche(branche.id)
            if result:
                logger.info("Branche supprimée", extra={"branche_id": branche.id, "nom": branche.nom})
                self._load_branches()
            else:
                QMessageBox.warning(self, "Non trouvée", "La branche n'existe plus.")

        except Exception as e:
            logger.exception("Erreur lors de la suppression de la branche")
            # Vérifier si c'est une erreur de contrainte FK (machines rattachées)
            error_msg = str(e)
            if "foreign key" in error_msg.lower() or "constraint" in error_msg.lower():
                QMessageBox.critical(
                    self,
                    "Suppression impossible",
                    f"Impossible de supprimer la branche « {branche.nom} »\n"
                    "car elle contient des machines rattachées.\n\n"
                    "Veuillez d'abord supprimer ou déplacer les machines concernées."
                )
            else:
                QMessageBox.critical(
                    self,
                    "Erreur",
                    f"Erreur lors de la suppression :\n{error_msg}"
                )
