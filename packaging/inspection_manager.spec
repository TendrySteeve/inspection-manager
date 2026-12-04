# -*- coding: utf-8 -*-
"""
Configuration PyInstaller pour Inspection Manager.

Ce fichier .spec est versionné pour garantir un build reproductible.
Il configure l'application en mode GUI (sans console) pour Windows.

Usage:
    pyinstaller packaging/inspection_manager.spec

Ou depuis la racine du projet:
    pyinstaller --clean packaging/inspection_manager.spec

Options importantes:
- --noconsole / --windowed : mode GUI sans console (production)
- --console : avec console (debug/test)
- --icon : icône de l'exécutable (.ico)
- --add-data : ressources supplémentaires (format "src:dest")
- --hidden-import : modules non détectés automatiquement
"""

import sys
import os
from pathlib import Path

# Chemins du projet - calculés depuis le répertoire de travail courant
# (le .spec est exécuté depuis la racine du projet via pyinstaller packaging/inspection_manager.spec)
PROJECT_ROOT = Path.cwd()
APP_DIR = PROJECT_ROOT / "app"
MAIN_SCRIPT = PROJECT_ROOT / "main.py"
RESOURCES_DIR = APP_DIR / "presentation" / "resources"

# Vérification point d'entrée
if not MAIN_SCRIPT.exists():
    raise FileNotFoundError(f"Point d'entrée introuvable : {MAIN_SCRIPT}")

# ------------------------------------------------------------
# Analyse des dépendances cachées (hidden imports)
# ------------------------------------------------------------
# PyInstaller ne détecte pas toujours tous les imports dynamiques
# ou les sous-modules utilisés via importlib/__import__

HIDDEN_IMPORTS = [
    # PyQt6 - modules couramment manquants
    "PyQt6.QtCore",
    "PyQt6.QtGui",
    "PyQt6.QtWidgets",
    "PyQt6.QtPrintSupport",
    "PyQt6.sip",

    # SQLAlchemy - dialects et utilitaires
    "sqlalchemy.dialects.sqlite",
    "sqlalchemy.orm",
    "sqlalchemy.engine",
    "sqlalchemy.pool",
    "sqlalchemy.sql",

    # Matplotlib - backends et fonts
    "matplotlib.backends.backend_agg",
    "matplotlib.backends.backend_qt5agg",
    "matplotlib.figure",
    "matplotlib.pyplot",
    "matplotlib.font_manager",
    "matplotlib.colors",
    "matplotlib.ticker",
    "matplotlib.dates",
    "numpy",

    # OpenPyXL - styles et utilitaires
    "openpyxl.styles",
    "openpyxl.utils",
    "openpyxl.worksheet",
    "openpyxl.chart",
    "openpyxl.drawing",

    # bcrypt
    "bcrypt",

    # App modules - pour être sûr qu'ils sont inclus
    "app.config.settings",
    "app.infrastructure.paths",
    "app.infrastructure.database.base",
    "app.infrastructure.database.session",
    "app.infrastructure.database.models",
    "app.infrastructure.database.repositories",
    "app.infrastructure.logging",
    "app.infrastructure.security",
    "app.application.services.auth_service",
    "app.application.services.branche_service",
    "app.application.services.machine_service",
    "app.application.services.inspection_service",
    "app.application.services.export_service",
    "app.application.dto.auth_dto",
    "app.application.dto.branche_dto",
    "app.application.dto.machine_dto",
    "app.application.dto.inspection_dto",
    "app.domain.entities.user",
    "app.domain.entities.branche",
    "app.domain.entities.machine",
    "app.domain.entities.inspection",
    "app.domain.entities.anomalie",
    "app.domain.exceptions.auth",
    "app.domain.exceptions.branche",
    "app.domain.exceptions.machine",
    "app.domain.exceptions.inspection",
    "app.presentation.windows.main_window",
    "app.presentation.windows.login_window",
    "app.presentation.windows.init_admin_window",
    "app.presentation.windows.branche_list_window",
    "app.presentation.windows.branche_form_dialog",
    "app.presentation.windows.machine_list_window",
    "app.presentation.windows.machine_form_dialog",
    "app.presentation.windows.inspection_list_window",
    "app.presentation.windows.inspection_form_dialog",
    "app.presentation.windows.inspection_detail_dialog",
    "app.presentation.windows.dashboard_window",
    "app.presentation.models",
    "app.bootstrap",
]

# ------------------------------------------------------------
# Données additionnelles (add-data)
# Format: (source, destination_dans_package)
# ------------------------------------------------------------
# Aucune ressource externe requise pour l'instant (icônes = emoji Unicode)
# Si ajout futur d'icônes .ico, .png, fichiers .qss, etc. :
# datas = [
#     (str(RESOURCES_DIR / "icon.ico"), "resources"),
#     (str(RESOURCES_DIR / "style.qss"), "resources"),
# ]

datas = []

# ------------------------------------------------------------
# Binaires additionnels (binaries) - généralement inutile en Python pur
# ------------------------------------------------------------
binaries = []

# ------------------------------------------------------------
# Configuration de l'exécutable
# ------------------------------------------------------------
a = Analysis(
    [str(MAIN_SCRIPT)],
    pathex=[str(PROJECT_ROOT), str(APP_DIR)],
    binaries=binaries,
    datas=datas,
    hiddenimports=HIDDEN_IMPORTS,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclure modules inutiles pour réduire la taille
        # ATTENTION: Ne pas exclure les modules stdlib utilisés par les dépendances
        # unittest, argparse: requis par pyparsing (dépendance matplotlib)
        "tkinter",
        "pydoc",
        "doctest",
        "http.server",
        "xmlrpc",
        "turtle",
        "wave",
        "aifc",
        "sunau",
        "ossaudiodev",
        "spwd",
        "grp",
        "pwd",
        "termios",
        "tty",
        "pty",
        "resource",
        "syslog",
        "crypt",
        "nis",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# Filtrer les modules pour réduire la taille (optionnel)
# a = a.filter(['^app', '^PyQt6', '^sqlalchemy', '^matplotlib', '^openpyxl', '^bcrypt', '^numpy'])

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# ------------------------------------------------------------
# Exécutable principal
# ------------------------------------------------------------
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="InspectionManager",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # IMPORTANT: False = mode GUI sans console (--noconsole)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(RESOURCES_DIR / "icon.ico") if (RESOURCES_DIR / "icon.ico").exists() else None,
)

# ------------------------------------------------------------
# Dossier de distribution (optionnel, pour créer un dossier au lieu d'un seul .exe)
# ------------------------------------------------------------
# coll = COLLECT(
#     exe,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     name="InspectionManager",
# )