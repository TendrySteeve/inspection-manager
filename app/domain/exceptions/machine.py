"""Exceptions métier pour la gestion des machines."""


class MachineError(Exception):
    """Erreur de base pour la gestion des machines."""
    pass


class MachineNotFoundError(MachineError):
    """Machine non trouvée."""
    pass


class MachineAlreadyExistsError(MachineError):
    """Une machine avec ce nom existe déjà dans cette branche."""
    pass


class InvalidMachineNameError(MachineError):
    """Le nom de la machine ne respecte pas les règles de format."""
    pass


class InvalidBrancheReferenceError(MachineError):
    """La branche de rattachement n'existe pas."""
    pass


class MachineHasInspectionsError(MachineError):
    """Impossible de supprimer : la machine a des inspections associées."""
    pass
