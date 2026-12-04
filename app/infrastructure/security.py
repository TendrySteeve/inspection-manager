"""Utilitaires de sécurité : hachage et vérification des mots de passe."""

import bcrypt
from app.domain.exceptions.auth import WeakPasswordError, InvalidUsernameError


# Constantes de politique de mot de passe
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
MIN_USERNAME_LENGTH = 3
MAX_USERNAME_LENGTH = 50
USERNAME_ALLOWED_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")


def hash_password(password: str) -> str:
    """Hache un mot de passe avec bcrypt.

    Args:
        password: Mot de passe en clair.

    Returns:
        Hash bcrypt sous forme de chaîne UTF-8 (compatible stockage DB).

    Raises:
        WeakPasswordError: Si le mot de passe ne respecte pas la politique.
    """
    validate_password(password)
    # bcrypt.genSalt() génère un salt aléatoire à chaque appel
    # bcrypt.hashpw() retourne bytes, on décode en str pour stockage
    password_bytes = password.encode("utf-8")
    hashed_bytes = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed_bytes.decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Vérifie un mot de passe contre son hash bcrypt.

    Args:
        password: Mot de passe en clair fourni par l'utilisateur.
        password_hash: Hash stocké en base.

    Returns:
        True si le mot de passe correspond, False sinon.
    """
    try:
        password_bytes = password.encode("utf-8")
        hash_bytes = password_hash.encode("utf-8")
        return bcrypt.checkpw(password_bytes, hash_bytes)
    except Exception:
        # Toute erreur de vérification = mot de passe invalide
        # (n'expose pas la différence entre hash invalide, mot de passe incorrect, etc.)
        return False


def validate_password(password: str) -> None:
    """Valide la politique de mot de passe.

    Args:
        password: Mot de passe à valider.

    Raises:
        WeakPasswordError: Si le mot de passe ne respecte pas les règles.
    """
    if not password:
        raise WeakPasswordError("Le mot de passe ne peut pas être vide")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise WeakPasswordError(f"Le mot de passe doit contenir au moins {MIN_PASSWORD_LENGTH} caractères")
    if len(password) > MAX_PASSWORD_LENGTH:
        raise WeakPasswordError(f"Le mot de passe ne peut pas dépasser {MAX_PASSWORD_LENGTH} caractères")


def validate_username(username: str) -> None:
    """Valide le format du nom d'utilisateur.

    Args:
        username: Nom d'utilisateur à valider.

    Raises:
        InvalidUsernameError: Si le nom d'utilisateur ne respecte pas les règles.
    """
    if not username or not username.strip():
        raise InvalidUsernameError("Le nom d'utilisateur ne peut pas être vide")
    username = username.strip()
    if len(username) < MIN_USERNAME_LENGTH:
        raise InvalidUsernameError(f"Le nom d'utilisateur doit contenir au moins {MIN_USERNAME_LENGTH} caractères")
    if len(username) > MAX_USERNAME_LENGTH:
        raise InvalidUsernameError(f"Le nom d'utilisateur ne peut pas dépasser {MAX_USERNAME_LENGTH} caractères")
    if not all(c in USERNAME_ALLOWED_CHARS for c in username):
        raise InvalidUsernameError(
            "Le nom d'utilisateur ne peut contenir que des lettres, chiffres, '_' et '-'"
        )
