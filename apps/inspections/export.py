"""
Service d'export Excel pour les inspections.
Utilise OpenPyXL pour générer des fichiers .xlsx structurés.
"""

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from apps.inspections.selectors import inspection_list

# Couleurs pour la mise en forme conditionnelle selon la criticité
# Format AARRGGBB (alpha + RGB) pour openpyxl
CRITICALITY_FILLS = {
    'LOW': PatternFill(
        start_color='FFC6EFCE', end_color='FFC6EFCE', fill_type='solid'
    ),  # Vert clair
    'MEDIUM': PatternFill(
        start_color='FFFFEB9C', end_color='FFFFEB9C', fill_type='solid'
    ),  # Jaune clair
    'HIGH': PatternFill(
        start_color='FFFFC7CE', end_color='FFFFC7CE', fill_type='solid'
    ),  # Rouge clair
    'CRITICAL': PatternFill(
        start_color='FFFF0000', end_color='FFFF0000', fill_type='solid'
    ),  # Rouge foncé
}

CRITICALITY_FONTS = {
    'LOW': Font(color='FF006100', bold=True),
    'MEDIUM': Font(color='FF9C6500', bold=True),
    'HIGH': Font(color='FF9C0006', bold=True),
    'CRITICAL': Font(color='FFFFFFFF', bold=True),
}

# Styles communs
HEADER_FONT = Font(bold=True, color='FFFFFFFF')
HEADER_FILL = PatternFill(start_color='FF2F5496', end_color='FF2F5496', fill_type='solid')
HEADER_ALIGNMENT = Alignment(horizontal='center', vertical='center', wrap_text=True)
THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin'),
)
DATA_ALIGNMENT = Alignment(vertical='center', wrap_text=True)


def sanitize_cell_value(value: str) -> str:
    """
    Neutralise l'injection de formules Excel.
    Toute valeur texte commençant par =, +, -, @ est préfixée par une apostrophe.
    """
    if value is None:
        return ''
    value_str = str(value)
    if value_str and value_str[0] in ('=', '+', '-', '@'):
        return "'" + value_str
    return value_str


def apply_header_style(ws, num_cols: int):
    """Applique le style aux en-têtes (ligne 1)."""
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = HEADER_ALIGNMENT
        cell.border = THIN_BORDER


def apply_data_styles(ws, num_rows: int, num_cols: int):
    """Applique les styles aux données (lignes 2+)."""
    for row in range(2, num_rows + 1):
        for col in range(1, num_cols + 1):
            cell = ws.cell(row=row, column=col)
            cell.border = THIN_BORDER
            cell.alignment = DATA_ALIGNMENT


def apply_criticality_conditional_formatting(ws, criticality_col: int, num_rows: int):
    """
    Applique la mise en forme conditionnelle sur la colonne criticité.
    Note: cette fonction n'est plus utilisée car le formatage est appliqué
    directement lors de l'écriture des données pour avoir accès à la clé de criticité.
    """
    pass


def auto_fit_columns(ws, min_width: int = 10, max_width: int = 50):
    """Ajuste automatiquement la largeur des colonnes."""
    for col in ws.columns:
        max_length = 0
        column_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except Exception:
                pass
        adjusted_width = min(max(max_length + 2, min_width), max_width)
        ws.column_dimensions[column_letter].width = adjusted_width


def freeze_header_row(ws):
    """Gèle la première ligne (en-têtes)."""
    ws.freeze_panes = 'A2'


def add_auto_filter(ws, num_rows: int, num_cols: int):
    """Ajoute des filtres automatiques sur les en-têtes."""
    if num_rows > 1:
        last_col_letter = get_column_letter(num_cols)
        ws.auto_filter.ref = f'A1:{last_col_letter}{num_rows}'


def create_inspections_workbook(filters: dict | None = None) -> Workbook:
    """
    Crée un classeur Excel avec les inspections filtrées.

    Args:
        filters: Dictionnaire de filtres (même format que inspection_list)

    Returns:
        Workbook OpenPyXL prêt à être sauvegardé
    """
    wb = Workbook()
    ws = wb.active
    ws.title = 'Inspections'

    # Récupérer les inspections
    inspections = inspection_list(filters).select_related('machine__branch', 'created_by')

    # Définir les colonnes
    columns = [
        ('machine', 'Machine'),
        ('machine_reference', 'Référence machine'),
        ('branch', 'Branche'),
        ('inspection_date', 'Date inspection'),
        ('inspection_time', 'Heure inspection'),
        ('anomaly', 'Anomalie'),
        ('criticality', 'Criticité'),
        ('estimated_intervention_minutes', 'Temps estimé (min)'),
        ('comment', 'Commentaire'),
        ('created_by', 'Créé par'),
        ('created_at', 'Créé le'),
    ]

    # Écrire les en-têtes
    for col_idx, (_, header) in enumerate(columns, 1):
        ws.cell(row=1, column=col_idx, value=header)

    apply_header_style(ws, len(columns))

    # Écrire les données
    criticality_col_idx = 7  # Colonne "Criticité" (index 7)

    for row_idx, inspection in enumerate(inspections, 2):
        ws.cell(row=row_idx, column=1, value=sanitize_cell_value(inspection.machine.name))
        ws.cell(row=row_idx, column=2, value=sanitize_cell_value(inspection.machine.reference))
        ws.cell(row=row_idx, column=3, value=sanitize_cell_value(inspection.machine.branch.name))
        ws.cell(row=row_idx, column=4, value=inspection.inspection_date)
        ws.cell(row=row_idx, column=5, value=inspection.inspection_time)
        ws.cell(row=row_idx, column=6, value=sanitize_cell_value(inspection.anomaly))
        ws.cell(
            row=row_idx,
            column=7,
            value=inspection.get_criticality_display() if inspection.criticality else '',
        )
        ws.cell(row=row_idx, column=8, value=inspection.estimated_intervention_minutes)
        ws.cell(row=row_idx, column=9, value=sanitize_cell_value(inspection.comment))
        ws.cell(row=row_idx, column=10, value=sanitize_cell_value(inspection.created_by.username))
        # created_at peut être timezone-aware, il faut le rendre naive pour openpyxl
        created_at = inspection.created_at
        if created_at and hasattr(created_at, 'tzinfo') and created_at.tzinfo is not None:
            created_at = created_at.replace(tzinfo=None)
        ws.cell(row=row_idx, column=11, value=created_at)

        # Format de date pour les colonnes date/heure
        ws.cell(row=row_idx, column=4).number_format = 'DD/MM/YYYY'
        ws.cell(row=row_idx, column=5).number_format = 'HH:MM'
        ws.cell(row=row_idx, column=11).number_format = 'DD/MM/YYYY HH:MM'

        # Mise en forme conditionnelle sur la criticité (appliquée directement ici
        # pour avoir accès à inspection.criticality qui contient la clé 'LOW', 'MEDIUM', etc.)
        if inspection.criticality:
            criticality_cell = ws.cell(row=row_idx, column=criticality_col_idx)
            if inspection.criticality in CRITICALITY_FILLS:
                criticality_cell.fill = CRITICALITY_FILLS[inspection.criticality]
                criticality_cell.font = CRITICALITY_FONTS[inspection.criticality]
                criticality_cell.alignment = Alignment(
                    horizontal='center', vertical='center', wrap_text=True
                )

    num_rows = ws.max_row
    num_cols = len(columns)

    # Appliquer les styles aux données
    apply_data_styles(ws, num_rows, num_cols)

    # Ajustement des colonnes
    auto_fit_columns(ws)

    # Geler la ligne d'en-tête
    freeze_header_row(ws)

    # Filtres automatiques
    add_auto_filter(ws, num_rows, num_cols)

    return wb


def export_inspections_to_excel(filters: dict | None = None) -> bytes:
    """
    Exporte les inspections vers un fichier Excel en bytes.

    Args:
        filters: Dictionnaire de filtres optionnels

    Returns:
        Contenu du fichier Excel en bytes
    """
    wb = create_inspections_workbook(filters)
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
