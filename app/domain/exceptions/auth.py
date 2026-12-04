"""Exceptions métier pour l'authentification."""


class AuthError(Exception):
    """Erreur de base pour l'authentification."""
    pass


class UserNotFoundError(AuthError):
    """Utilisateur non trouvé en base."""
    pass


class InvalidCredentialsError(AuthError):
    """Identifiants invalides (nom d'utilisateur ou mot de passe incorrect)."""
    pass


class UserAlreadyExistsError(AuthError):
    """Un utilisateur avec cet identifiant existe déjà."""
    pass


class AdminAlreadyInitializedError(AuthError):
    """Le compte administrateur a déjà été initialisé (premier lancement déjà effectué)."""
    pass


class WeakPasswordError(AuthError):
    """Le mot de passe ne respecte pas la politique de sécurité."""
    pass


class InvalidUsernameError(AuthError):
    """Le nom d'utilisateur ne respecte pas les règles de format."""
    pass
