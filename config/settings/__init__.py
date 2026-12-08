"""
Configuration des réglages Django selon l'environnement.

Utilise DJANGO_SETTINGS_MODULE pour choisir :
- config.settings.dev  (défaut local)
- config.settings.prod (production)
"""

import os

ENV = os.environ.get('DJANGO_SETTINGS_MODULE', 'config.settings.dev')

if ENV == 'config.settings.prod':
    from .prod import *
else:
    from .dev import *
