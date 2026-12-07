# Dockerfile pour Inspection Manager
# Multi-stage build pour une image de production optimisée

# =============================================================================
# Stage 1: Base - Dépendances système et Python
# =============================================================================
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Dépendances système minimales
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# =============================================================================
# Stage 2: Builder - Installation des dépendances Python
# =============================================================================
FROM base AS builder

# Dépendances de build
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copier les fichiers de dépendances
COPY requirements.txt requirements-dev.txt ./

# Installer les dépendances dans un répertoire isolé
RUN pip install --prefix=/install --no-deps -r requirements.txt

# =============================================================================
# Stage 3: Production - Image finale légère
# =============================================================================
FROM base AS production

# Copier les dépendances installées
COPY --from=builder /install /usr/local

# Créer un utilisateur non-root pour la sécurité
RUN groupadd --gid 1000 appgroup && \
    useradd --uid 1000 --gid appgroup --shell /bin/bash --create-home appuser

# Copier le code de l'application
COPY --chown=appuser:appgroup . .

# Répertoires pour les fichiers statiques et media
RUN mkdir -p /app/staticfiles /app/media && \
    chown -R appuser:appgroup /app/staticfiles /app/media

USER appuser

# Exposer le port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health/')" || exit 1

# Commande par défaut (sera surchargée par docker-compose)
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]

# =============================================================================
# Stage 4: Development - Image pour le développement local
# =============================================================================
FROM base AS development

# Dépendances de développement
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Installer toutes les dépendances (dev + prod)
COPY requirements.txt requirements-dev.txt ./
RUN pip install -r requirements-dev.txt

# Créer l'utilisateur
RUN groupadd --gid 1000 appgroup && \
    useradd --uid 1000 --gid appgroup --shell /bin/bash --create-home appuser

WORKDIR /app

# Copier le code (sera monté en volume en dev)
COPY --chown=appuser:appgroup . .

RUN mkdir -p /app/staticfiles /app/media && \
    chown -R appuser:appgroup /app/staticfiles /app/media

USER appuser

EXPOSE 8000

# En développement, on utilise runserver avec reload
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]