#!/usr/bin/env python3
"""
Point d'entrée principal de l'application Inspection Manager.

Usage:
    python main.py
"""

from app.bootstrap import run_application


if __name__ == '__main__':
    sys_exit_code = run_application()
    raise SystemExit(sys_exit_code)