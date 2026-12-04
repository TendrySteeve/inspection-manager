"""Exceptions métier pour la gestion des branches."""


class BrancheError(Exception):
    """Erreur de base pour la gestion des branches."""
    pass


class BrancheNotFoundError(BrancheError):
    """Branche non trouvée."""
    pass


class BrancheAlreadyExistsError(BrancheError):
    """Une branche avec ce nom existe déjà."""
    pass


class InvalidBrancheNameError(BrancheError):
    """Le nom de la branche ne respecte pas les règles de format."""
    pass


class BrancheHasMachinesError(BrancheError):
    """Impossible de supprimer : la branche contient des machines."""
    pass
