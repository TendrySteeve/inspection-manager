"""Service d'exportation Excel des inspections."""

import logging
from datetime import date, datetime
from typing import Optional
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill, numbers
from openpyxl.utils import get_column_letter

from app.application.services import InspectionService
from app.application.dto.inspection_dto import InspectionListResponse
from app.infrastructure.database.session import get_session


def _sanitize_cell_value(value):
    """
    Protège contre l'injection de formules Excel.

    Si une chaîne commence par =, +, -, ou @, on la préfixe par une apostrophe
    pour forcer son interprétation comme texte.
    """
    if isinstance(value, str) and value:
        if value[0] in ('=', '+', '-', '@'):
            return "'" + value
    return value


logger = logging.getLogger(__name__)


class ExportService:
    """Service pour l'exportation des inspections vers Excel."""

    def __init__(self, inspection_service: InspectionService = None):
        self._inspection_service = inspection_service or InspectionService(session_factory=get_session)

    def export_inspections(
        self,
        file_path: str,
        machine_id: Optional[int] = None,
        branche_id: Optional[int] = None,
        date_debut: Optional[date] = None,
        date_fin: Optional[date] = None,
        criticite: Optional[str] = None,
        include_filters_info: bool = True
    ) -> dict:
        """
        Exporte les inspections vers un fichier Excel.

        Args:
            file_path: Chemin du fichier de destination (.xlsx)
            machine_id: Filtre par machine
            branche_id: Filtre par branche
            date_debut: Date de début incluse
            date_fin: Date de fin incluse
            criticite: Filtre par criticité d'anomalie
            include_filters_info: Inclure les infos des filtres appliqués

        Returns:
            Dict avec 'success': bool, 'count': int, 'message': str
        """
        try:
            # Récupérer les données (sans pagination, toutes les pages)
            all_inspections = []
            page = 1
            page_size = 1000

            while True:
                response = self._inspection_service.list_inspections(
                    machine_id=machine_id,
                    branche_id=branche_id,
                    date_debut=date_debut,
                    date_fin=date_fin,
                    criticite=criticite,
                    page=page,
                    page_size=page_size
                )
                all_inspections.extend(response.inspections)
                if len(response.inspections) < page_size:
                    break
                page += 1

            # Créer le classeur
            wb = Workbook()
            ws = wb.active
            ws.title = "Inspections"

            # Styles
            header_font = Font(name='Calibri', bold=True, size=11, color='FFFFFF')
            header_fill = PatternFill(start_color='1976D2', end_color='1976D2', fill_type='solid')
            header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            data_alignment = Alignment(vertical='center', wrap_text=True)
            date_style = numbers.FORMAT_DATE_DDMMYY
            time_style = 'HH:MM'

            # Couleurs criticité
            criticite_fills = {
                'Critique': PatternFill(start_color='FFCDD2', end_color='FFCDD2', fill_type='solid'),
                'Majeur': PatternFill(start_color='FFE0B2', end_color='FFE0B2', fill_type='solid'),
                'Mineur': PatternFill(start_color='C8E6C9', end_color='C8E6C9', fill_type='solid'),
                'Information': PatternFill(start_color='BBDEFB', end_color='BBDEFB', fill_type='solid'),
            }

            # --- En-têtes des colonnes ---
            headers = [
                "Date", "Heure", "Branche", "Machine",
                "Anomalies", "Criticité max", "Nb anomalies",
                "Temps estimé (min)", "Commentaire"
            ]

            # Écrire les infos de filtres si demandé
            current_row = 1
            if include_filters_info:
                filter_info = self._build_filter_info(machine_id, branche_id, date_debut, date_fin, criticite)
                if filter_info:
                    ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=len(headers))
                    cell = ws.cell(row=current_row, column=1, value=f"Filtres appliqués : {filter_info}")
                    cell.font = Font(name='Calibri', italic=True, size=10, color='666666')
                    current_row += 1
                    ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=len(headers))
                    cell = ws.cell(row=current_row, column=1, value=f"Exporté le : {datetime.now().strftime('%d/%m/%Y à %H:%M')}")
                    cell.font = Font(name='Calibri', italic=True, size=10, color='666666')
                    current_row += 2

            # Écrire les en-têtes
            header_row = current_row
            for col_idx, header in enumerate(headers, 1):
                cell = ws.cell(row=header_row, column=col_idx, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border

            # --- Données ---
            data_row = header_row + 1

            for inspection in all_inspections:
                # Préparer les anomalies
                anomalies_text = ""
                criticite_max = ""
                nb_anomalies = len(inspection.anomalies) if inspection.anomalies else 0

                if inspection.anomalies:
                    # Trier par criticité (Critique > Majeur > Mineur > Information)
                    criticite_order = {'Critique': 4, 'Majeur': 3, 'Mineur': 2, 'Information': 1}
                    sorted_anomalies = sorted(
                        inspection.anomalies,
                        key=lambda a: criticite_order.get(a.criticite, 0),
                        reverse=True
                    )

                    anomalies_parts = []
                    for a in sorted_anomalies:
                        anomalies_parts.append(f"[{a.criticite}] {a.description}")

                    anomalies_text = "\n".join(anomalies_parts)
                    criticite_max = sorted_anomalies[0].criticite if sorted_anomalies else ""

                # Temps estimé
                temps_estime = inspection.temps_estime_minutes if inspection.temps_estime_minutes else ""

                # Commentaire
                commentaire = inspection.commentaire if inspection.commentaire else ""

                # Écrire la ligne
                row_data = [
                    inspection.date_inspection,
                    inspection.heure_inspection,
                    inspection.branche_nom or "",
                    inspection.machine_nom or "",
                    anomalies_text,
                    criticite_max,
                    nb_anomalies,
                    temps_estime,
                    commentaire,
                ]

                for col_idx, value in enumerate(row_data, 1):
                    # Protéger contre l'injection de formules
                    safe_value = _sanitize_cell_value(value)
                    cell = ws.cell(row=data_row, column=col_idx, value=safe_value)
                    cell.border = thin_border
                    cell.alignment = data_alignment

                    # Format date/heure
                    if col_idx == 1 and isinstance(value, date):
                        cell.number_format = date_style
                    elif col_idx == 2 and hasattr(value, 'strftime'):
                        cell.number_format = time_style

                    # Colorer selon criticité max
                    if col_idx == 6 and value in criticite_fills:
                        cell.fill = criticite_fills[value]

                data_row += 1

            # --- Ajuster les largeurs de colonnes ---
            column_widths = [12, 10, 20, 25, 50, 15, 12, 15, 40]
            for i, width in enumerate(column_widths, 1):
                ws.column_dimensions[get_column_letter(i)].width = width

            # --- Activer les filtres automatiques ---
            ws.auto_filter.ref = f"A{header_row}:{get_column_letter(len(headers))}{data_row - 1}"

            # --- Geler la ligne d'en-tête ---
            ws.freeze_panes = f"A{header_row + 1}"

            # Sauvegarder
            wb.save(file_path)

            logger.info(
                "Export Excel réussi",
                extra={
                    "file_path": file_path,
                    "count": len(all_inspections),
                    "filters": {
                        "machine_id": machine_id,
                        "branche_id": branche_id,
                        "date_debut": str(date_debut) if date_debut else None,
                        "date_fin": str(date_fin) if date_fin else None,
                        "criticite": criticite,
                    }
                }
            )

            return {
                'success': True,
                'count': len(all_inspections),
                'message': f"Export réussi : {len(all_inspections)} inspection(s) exportée(s)"
            }

        except Exception as e:
            logger.exception("Erreur lors de l'export Excel")
            return {
                'success': False,
                'count': 0,
                'message': f"Erreur lors de l'export : {str(e)}"
            }

    def _build_filter_info(
        self,
        machine_id: Optional[int],
        branche_id: Optional[int],
        date_debut: Optional[date],
        date_fin: Optional[date],
        criticite: Optional[str]
    ) -> str:
        """Construit la chaîne de description des filtres."""
        parts = []

        if machine_id:
            # Récupérer le nom de la machine
            from app.application.services import MachineService
            machine_service = MachineService(session_factory=get_session)
            machine = machine_service.get_machine(machine_id)
            if machine:
                parts.append(f"Machine = {machine.nom}")

        if branche_id:
            from app.application.services import BrancheService
            branche_service = BrancheService(session_factory=get_session)
            branche = branche_service.get_branche(branche_id)
            if branche:
                parts.append(f"Branche = {branche.nom}")

        if date_debut:
            parts.append(f"Du {date_debut.strftime('%d/%m/%Y')}")
        if date_fin:
            parts.append(f"Au {date_fin.strftime('%d/%m/%Y')}")

        if criticite:
            parts.append(f"Criticité = {criticite}")

        return " | ".join(parts) if parts else "Aucun filtre (export complet)"