"""Formulaires de l'application accounts."""

from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):
    """Formulaire de connexion avec les styles de l'interface."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update(
            {
                'class': 'form-input',
                'autofocus': True,
                'autocomplete': 'username',
                'placeholder': 'Votre identifiant',
            }
        )
        self.fields['password'].widget.attrs.update(
            {
                'class': 'form-input',
                'autocomplete': 'current-password',
                'placeholder': 'Votre mot de passe',
            }
        )
