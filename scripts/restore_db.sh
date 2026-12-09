#!/bin/bash
# Script de restauration PostgreSQL pour Inspection Manager
# Usage: ./scripts/restore_db.sh <backup_file>

set -euo pipefail

if [[ $# -ne 1 ]]; then
    echo "Usage: $0 <fichier_sauvegarde.sql>"
    echo "Exemple: $0 /backups/inspection_manager_20240115_120000.sql"
    exit 1
fi

BACKUP_FILE="$1"

# Configuration par défaut
POSTGRES_HOST="${POSTGRES_HOST:-db}"
POSTGRES_PORT="${POSTGRES_PORT:-5432}"
POSTGRES_DB="${POSTGRES_DB:-inspection_manager}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-postgres}"

# Vérifier que le fichier existe
if [[ ! -f "${BACKUP_FILE}" ]]; then
    echo "❌ Erreur : fichier de sauvegarde introuvable : ${BACKUP_FILE}"
    exit 1
fi

echo "=== Restauration PostgreSQL ==="
echo "Date: $(date)"
echo "Base de données: ${POSTGRES_DB}"
echo "Hôte: ${POSTGRES_HOST}:${POSTGRES_PORT}"
echo "Fichier de sauvegarde: ${BACKUP_FILE}"
echo ""

# Demander confirmation
read -p "⚠️  Cette opération va ÉCRASER la base de données actuelle. Continuer ? (oui/non) " -r
if [[ ! $REPLY =~ ^[Oo][Uu][Ii]$ ]]; then
    echo "Annulé."
    exit 0
fi

export PGPASSWORD="${POSTGRES_PASSWORD}"

# Arrêter les connexions actives à la base de données
echo "Arrêt des connexions actives..."
psql \
    --host="${POSTGRES_HOST}" \
    --port="${POSTGRES_PORT}" \
    --username="${POSTGRES_USER}" \
    --dbname="postgres" \
    --command="SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '${POSTGRES_DB}' AND pid <> pg_backend_pid();" \
    --quiet

# Restaurer la base de données
echo "Restauration en cours..."
pg_restore \
    --host="${POSTGRES_HOST}" \
    --port="${POSTGRES_PORT}" \
    --username="${POSTGRES_USER}" \
    --dbname="${POSTGRES_DB}" \
    --verbose \
    --no-password \
    --clean \
    --if-exists \
    --no-owner \
    --no-privileges \
    "${BACKUP_FILE}"

echo ""
echo "✅ Restauration terminée avec succès !"