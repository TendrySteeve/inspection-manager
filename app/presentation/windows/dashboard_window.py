"""Fenêtre du tableau de bord avec indicateurs et graphiques."""

import logging
from datetime import date, datetime, timedelta
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QScrollArea,
    QGridLayout,
    QSizePolicy,
    QComboBox,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import QApplication

from app.application.services import InspectionService
from app.infrastructure.database.session import get_session
from app.domain.entities.inspection import CriticiteLevel

# Matplotlib pour les graphiques
import matplotlib
matplotlib.use('Agg')  # Backend non-interactif
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import numpy as np


logger = logging.getLogger(__name__)


class StatCard(QFrame):
    """Carte d'affichage d'un indicateur clé."""

    def __init__(self, title: str, value: str, subtitle: str = "", icon: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("statCard")
        self.setFixedHeight(120)
        self.setStyleSheet("""
            #statCard {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 16px;
            }
            #statCard:hover {
                border-color: #1976d2;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        # Icône
        if icon:
            icon_label = QLabel(icon)
            icon_label.setFont(QFont("Segoe UI Emoji", 32))
            icon_label.setFixedSize(64, 64)
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_label.setStyleSheet("background-color: #e3f2fd; border-radius: 8px;")
            layout.addWidget(icon_label)

        # Texte
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setObjectName("statTitle")
        title_label.setFont(QFont("Segoe UI", 10))
        title_label.setStyleSheet("color: #666;")
        text_layout.addWidget(title_label)

        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        value_label.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        value_label.setStyleSheet("color: #1976d2;")
        text_layout.addWidget(value_label)

        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("statSubtitle")
            subtitle_label.setFont(QFont("Segoe UI", 9))
            subtitle_label.setStyleSheet("color: #888;")
            text_layout.addWidget(subtitle_label)

        text_layout.addStretch()
        layout.addLayout(text_layout)
        layout.addStretch()


class ChartWidget(QFrame):
    """Widget conteneur pour un graphique Matplotlib."""

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setObjectName("chartWidget")
        self.setMinimumHeight(300)
        self.setStyleSheet("""
            #chartWidget {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Titre
        title_label = QLabel(title)
        title_label.setObjectName("chartTitle")
        title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #333;")
        layout.addWidget(title_label)

        # Canvas Matplotlib
        self.figure = Figure(figsize=(6, 4), dpi=100)
        self.figure.patch.set_facecolor('white')
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.canvas, 1)

    def draw_chart(self, draw_func):
        """Dessine le graphique en utilisant la fonction fournie."""
        self.figure.clear()
        draw_func(self.figure)
        self.canvas.draw()


class DashboardWindow(QWidget):
    """Fenêtre du tableau de bord avec indicateurs et graphiques."""

    def __init__(self, inspection_service: InspectionService = None, parent=None):
        super().__init__(parent)
        self._inspection_service = inspection_service or InspectionService(session_factory=get_session)
        self._setup_ui()
        self._load_data()

    def _setup_ui(self) -> None:
        """Configure l'interface utilisateur."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # --- En-tête ---
        header_layout = QHBoxLayout()

        title = QLabel("Tableau de bord")
        title.setObjectName("windowTitle")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        header_layout.addWidget(title)

        header_layout.addStretch()

        # Sélecteur de période
        period_layout = QHBoxLayout()
        period_label = QLabel("Période :")
        period_label.setFont(QFont("Segoe UI", 10))
        period_layout.addWidget(period_label)

        self.period_combo = QComboBox()
        self.period_combo.setFixedWidth(180)
        self.period_combo.addItems([
            "Aujourd'hui",
            "7 derniers jours",
            "30 derniers jours",
            "90 derniers jours",
            "Depuis le début"
        ])
        self.period_combo.setCurrentIndex(2)  # 30 derniers jours par défaut
        self.period_combo.currentIndexChanged.connect(self._on_period_changed)
        period_layout.addWidget(self.period_combo)

        header_layout.addLayout(period_layout)

        # Bouton actualiser
        self.refresh_button = QPushButton("🔄 Actualiser")
        self.refresh_button.setObjectName("secondaryButton")
        self.refresh_button.clicked.connect(self._load_data)
        header_layout.addWidget(self.refresh_button)

        main_layout.addLayout(header_layout)

        # --- Zone scrollable ---
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet("background-color: transparent;")
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(20)
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area, 1)

        # --- Cartes d'indicateurs ---
        self._setup_stat_cards(scroll_layout)

        # --- Graphiques ---
        self._setup_charts(scroll_layout)

    def _setup_stat_cards(self, layout: QVBoxLayout) -> None:
        """Configure les cartes d'indicateurs."""
        cards_frame = QFrame()
        cards_frame.setStyleSheet("background-color: transparent;")
        cards_layout = QGridLayout(cards_frame)
        cards_layout.setSpacing(16)

        # Les cartes seront créées dynamiquement dans _load_data
        self.stat_cards = {}
        self.stat_card_widgets = {}

        indicators = [
            ("total_inspections", "Total inspections", "📋"),
            ("total_anomalies", "Total anomalies", "⚠️"),
            ("critical_anomalies", "Anomalies critiques", "🔴"),
            ("avg_time", "Temps moyen estimé", "⏱️"),
        ]

        for i, (key, title, icon) in enumerate(indicators):
            card = StatCard(title, "—", icon=icon)
            self.stat_card_widgets[key] = card
            cards_layout.addWidget(card, 0, i)

        layout.addWidget(cards_frame)

    def _setup_charts(self, layout: QVBoxLayout) -> None:
        """Configure les graphiques."""
        # Première ligne de graphiques
        charts_row1 = QHBoxLayout()
        charts_row1.setSpacing(16)

        self.chart_criticite = ChartWidget("Répartition des anomalies par criticité")
        charts_row1.addWidget(self.chart_criticite, 1)

        self.chart_branches = ChartWidget("Inspections par branche")
        charts_row1.addWidget(self.chart_branches, 1)

        layout.addLayout(charts_row1)

        # Deuxième ligne de graphiques
        charts_row2 = QHBoxLayout()
        charts_row2.setSpacing(16)

        self.chart_machines = ChartWidget("Top machines par anomalies")
        charts_row2.addWidget(self.chart_machines, 1)

        self.chart_evolution = ChartWidget("Évolution des inspections (30 jours)")
        charts_row2.addWidget(self.chart_evolution, 1)

        layout.addLayout(charts_row2)

    def _on_period_changed(self) -> None:
        """Gère le changement de période."""
        self._load_data()

    def _get_period_dates(self) -> tuple[date | None, date | None]:
        """Retourne les dates de début et fin selon la période sélectionnée."""
        today = date.today()
        index = self.period_combo.currentIndex()

        if index == 0:  # Aujourd'hui
            return today, today
        elif index == 1:  # 7 derniers jours
            return today - timedelta(days=6), today
        elif index == 2:  # 30 derniers jours
            return today - timedelta(days=29), today
        elif index == 3:  # 90 derniers jours
            return today - timedelta(days=89), today
        else:  # Depuis le début
            return None, None

    def _load_data(self) -> None:
        """Charge les données du tableau de bord."""
        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("⏳ Chargement...")
        QApplication.processEvents()

        try:
            date_debut, date_fin = self._get_period_dates()

            # Récupérer les statistiques
            stats = self._get_dashboard_stats(date_debut, date_fin)

            # Mettre à jour les cartes
            self._update_stat_cards(stats)

            # Mettre à jour les graphiques
            self._update_charts(stats)

            self.refresh_button.setEnabled(True)
            self.refresh_button.setText("🔄 Actualiser")

        except Exception as e:
            logger.exception("Erreur lors du chargement du tableau de bord")
            self.refresh_button.setEnabled(True)
            self.refresh_button.setText("🔄 Actualiser")

    def _get_dashboard_stats(self, date_debut: date | None, date_fin: date | None) -> dict:
        """Récupère toutes les statistiques pour le tableau de bord."""
        stats = {}

        # Total inspections
        stats['total_inspections'] = self._inspection_service.count_inspections()

        # Total anomalies
        anomalies_stats = self._inspection_service.get_anomalies_stats()
        stats['total_anomalies'] = sum(anomalies_stats.values())
        stats['anomalies_by_criticite'] = anomalies_stats

        # Anomalies critiques
        stats['critical_anomalies'] = anomalies_stats.get("Critique", 0)

        # Temps moyen estimé
        # On doit calculer via une requête personnalisée
        from sqlalchemy import func
        from app.infrastructure.database.models import InspectionModel
        from app.infrastructure.database.session import get_session
        with get_session() as session:
            avg_time = session.query(func.avg(InspectionModel.temps_estime_minutes)).filter(
                InspectionModel.temps_estime_minutes.isnot(None)
            ).scalar()
            stats['avg_time'] = round(avg_time) if avg_time else 0

        # Inspections par branche
        stats['inspections_by_branche'] = self._inspection_service.get_inspections_stats_by_branche()

        # Top machines par anomalies
        stats['top_machines'] = self._inspection_service.get_top_machines_by_anomalies(10)

        # Évolution sur 30 jours (pour le graphique)
        stats['evolution_30d'] = self._get_evolution_30d()

        return stats

    def _get_evolution_30d(self) -> dict:
        """Récupère l'évolution des inspections sur 30 jours."""
        from sqlalchemy import func
        from app.infrastructure.database.models import InspectionModel
        from app.infrastructure.database.session import get_session
        today = date.today()
        start_date = today - timedelta(days=29)

        with get_session() as session:
            results = session.query(
                func.date(InspectionModel.date_inspection),
                func.count(InspectionModel.id)
            ).filter(
                InspectionModel.date_inspection >= start_date,
                InspectionModel.date_inspection <= today
            ).group_by(
                func.date(InspectionModel.date_inspection)
            ).all()

        # Créer un dict avec toutes les dates (0 si pas d'inspection)
        evolution = {}
        current = start_date
        while current <= today:
            evolution[current] = 0
            current += timedelta(days=1)

        for d, count in results:
            if d in evolution:
                evolution[d] = count

        return evolution

    def _update_stat_cards(self, stats: dict) -> None:
        """Met à jour les cartes d'indicateurs."""
        self.stat_card_widgets['total_inspections'].findChild(QLabel, "statValue").setText(str(stats['total_inspections']))
        self.stat_card_widgets['total_anomalies'].findChild(QLabel, "statValue").setText(str(stats['total_anomalies']))
        self.stat_card_widgets['critical_anomalies'].findChild(QLabel, "statValue").setText(str(stats['critical_anomalies']))

        avg_time = stats['avg_time']
        if avg_time > 0:
            if avg_time >= 60:
                h = avg_time // 60
                m = avg_time % 60
                time_str = f"{h}h{m:02d}min" if m > 0 else f"{h}h"
            else:
                time_str = f"{avg_time}min"
        else:
            time_str = "—"
        self.stat_card_widgets['avg_time'].findChild(QLabel, "statValue").setText(time_str)

    def _update_charts(self, stats: dict) -> None:
        """Met à jour les graphiques."""

        # 1. Répartition des anomalies par criticité (pie chart)
        def draw_criticite(fig):
            ax = fig.add_subplot(111)
            data = stats['anomalies_by_criticite']
            if not data:
                ax.text(0.5, 0.5, 'Aucune donnée', ha='center', va='center', transform=ax.transAxes, fontsize=12, color='#888')
                return

            colors = {
                'Critique': '#d32f2f',
                'Majeur': '#f57c00',
                'Mineur': '#388e3c',
                'Information': '#1976d2',
            }
            labels = []
            values = []
            chart_colors = []
            for c in ['Critique', 'Majeur', 'Mineur', 'Information']:
                if data.get(c, 0) > 0:
                    labels.append(c)
                    values.append(data[c])
                    chart_colors.append(colors.get(c, '#999'))

            wedges, texts, autotexts = ax.pie(
                values,
                labels=labels,
                autopct='%1.1f%%',
                colors=chart_colors,
                startangle=90,
                textprops={'fontsize': 10}
            )
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')

        self.chart_criticite.draw_chart(draw_criticite)

        # 2. Inspections par branche (bar chart horizontal)
        def draw_branches(fig):
            ax = fig.add_subplot(111)
            data = stats['inspections_by_branche']
            if not data:
                ax.text(0.5, 0.5, 'Aucune donnée', ha='center', va='center', transform=ax.transAxes, fontsize=12, color='#888')
                return

            branches = list(data.keys())
            counts = list(data.values())
            y_pos = np.arange(len(branches))

            bars = ax.barh(y_pos, counts, color='#1976d2', edgecolor='#1565c0', height=0.6)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(branches, fontsize=10)
            ax.set_xlabel('Nombre d\'inspections', fontsize=10)
            ax.invert_yaxis()  # Plus grand en haut

            # Valeurs sur les barres
            for bar, count in zip(bars, counts):
                ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                        str(count), va='center', fontsize=9)

            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

        self.chart_branches.draw_chart(draw_branches)

        # 3. Top machines par anomalies (bar chart horizontal)
        def draw_machines(fig):
            ax = fig.add_subplot(111)
            data = stats['top_machines']
            if not data:
                ax.text(0.5, 0.5, 'Aucune donnée', ha='center', va='center', transform=ax.transAxes, fontsize=12, color='#888')
                return

            machines = [d['machine'] for d in data]
            counts = [d['anomalies'] for d in data]
            y_pos = np.arange(len(machines))

            bars = ax.barh(y_pos, counts, color='#f57c00', edgecolor='#e65100', height=0.6)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(machines, fontsize=10)
            ax.set_xlabel('Nombre d\'anomalies', fontsize=10)
            ax.invert_yaxis()

            for bar, count in zip(bars, counts):
                ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                        str(count), va='center', fontsize=9)

            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

        self.chart_machines.draw_chart(draw_machines)

        # 4. Évolution des inspections sur 30 jours (line chart)
        def draw_evolution(fig):
            ax = fig.add_subplot(111)
            data = stats['evolution_30d']
            if not data or all(v == 0 for v in data.values()):
                ax.text(0.5, 0.5, 'Aucune donnée', ha='center', va='center', transform=ax.transAxes, fontsize=12, color='#888')
                return

            dates = list(data.keys())
            counts = list(data.values())

            ax.plot(dates, counts, marker='o', color='#1976d2', linewidth=2, markersize=4)
            ax.fill_between(dates, counts, alpha=0.1, color='#1976d2')

            ax.set_xlabel('Date', fontsize=10)
            ax.set_ylabel('Inspections', fontsize=10)

            # Format dates sur l'axe X
            ax.xaxis.set_major_locator(plt.MaxNLocator(6))
            fig.autofmt_xdate(rotation=45)

            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.grid(True, alpha=0.3, axis='y')

        self.chart_evolution.draw_chart(draw_evolution)
