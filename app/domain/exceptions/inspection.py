"""Exceptions métier pour les inspections et anomalies."""


class InspectionError(Exception):
    """Erreur de base pour les inspections."""
    pass


class InspectionNotFoundError(InspectionError):
    """Inspection introuvable."""
    pass


class InspectionAlreadyExistsError(InspectionError):
    """Inspection déjà existante (même machine, même date/heure)."""
    pass


class InvalidInspectionDataError(InspectionError):
    """Données d'inspection invalides."""
    pass


class InvalidInspectionDateError(InvalidInspectionDataError):
    """Date ou heure d'inspection invalide."""
    pass


class InvalidTempsEstimeError(InvalidInspectionDataError):
    """Temps estimé invalide."""
    pass


class MachineBrancheMismatchError(InspectionError):
    """La machine n'appartient pas à la branche indiquée."""
    pass


class AnomalieError(Exception):
    """Erreur de base pour les anomalies."""
    pass


class AnomalieNotFoundError(AnomalieError):
    """Anomalie introuvable."""
    pass


class InvalidAnomalieDataError(AnomalieError):
    """Données d'anomalie invalides."""
    pass


class InvalidCriticiteError(InvalidAnomalieDataError):
    """Niveau de criticité invalide."""
    pass
