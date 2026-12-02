"""Configuration de la journalisation (logging)."""

import logging
import logging.handlers
from pathlib import Path
from app.config.settings import settings


def setup_logging(level: int = logging.INFO) -> None:
    """
    Configure le système de logging global.

    - Console : niveau INFO et plus
    - Fichier : niveau DEBUG et plus, rotation quotidienne
    """
    # Répertoire des logs
    log_dir = settings.data_dir / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / 'inspection_manager.log'

    # Format commun
    formatter = logging.Formatter(
        fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Handler console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Handler fichier avec rotation
    file_handler = logging.handlers.TimedRotatingFileHandler(
        log_file,
        when='midnight',
        interval=1,
        backupCount=30,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Configuration du logger racine
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    # Réduire le bruit de certaines bibliothèques
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    logging.getLogger('matplotlib').setLevel(logging.WARNING)
    logging.getLogger('PIL').setLevel(logging.WARNING)