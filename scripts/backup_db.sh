#!/bin/bash
# Script de sauvegarde PostgreSQL pour Inspection Manager
# Usage: ./scripts/backup_db.sh [output_file]

set -euo pipefail

# Configuration par défaut
POSTGRES_HOST="${POSTGRES_HOST:-db}"
POSTGRES_PORT="${POSTGRES_PORT:-5432}"
POSTGRES_DB="${POSTGRES_DB:-inspection_manager}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-postgres}"

# Fichier de sortie
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUTPUT_FILE="${1:-/backups/inspection_manager_${TIMESTAMP}.sql}"

# Répertoire de sauvegarde
BACKUP_DIR=$(dirname "${OUTPUT_FILE}")
mkdir -p "${BACKUP_DIR}"

echo "=== Sauvegarde PostgreSQL ==="
echo "Date: $(date)"
echo "Base de données: ${POSTGRES_DB}"
echo "Hôte: ${POSTGRES_HOST}:${POSTGRES_PORT}"
echo "Fichier de sortie: ${OUTPUT_FILE}"
echo ""

# Export de la base de données
export PGPASSWORD="${POSTGRES_PASSWORD}"

pg_dump \
    --host="${POSTGRES_HOST}" \
    --port="${POSTGRES_PORT}" \
    --username="${POSTGRES_USER}" \
    --dbname="${POSTGRES_DB}" \
    --verbose \
    --no-password \
    --format=custom \
    --compress=9 \
    --file="${OUTPUT_FILE}"

# Vérifier que le fichier a été créé et n'est pas vide
if [[ -f "${OUTPUT_FILE}" && -s "${OUTPUT_FILE}" ]]; then
    FILE_SIZE=$(du -h "${OUTPUT_FILE}" | cut -f1)
    echo ""
    echo "✅ Sauvegarde réussie !"
    echo "Taille: ${FILE_SIZE}"
    echo "Fichier: ${OUTPUT_FILE}"
else
    echo ""
    echo "❌ Erreur : le fichier de sauvegarde est vide ou n'a pas été créé"
    exit 1
fi

# Nettoyage : supprimer les sauvegardes de plus de 30 jours (optionnel)
# find "${BACKUP_DIR}" -name "inspection_manager_*.sql" -mtime +30 -delete
# echo "Anciennes sauvegardes nettoyées (> 30 jours)"