#!/usr/bin/env bash
# Encrypted database backup, and a restore check that proves the file can be read back.
#
#   BACKUP_PASSPHRASE_FILE=/root/backup.key scripts/backup_db.sh backup
#   BACKUP_PASSPHRASE_FILE=/root/backup.key scripts/backup_db.sh verify backups/<file>.dump.enc
#
# The database holds health information, so a backup is never written unencrypted. Erasing a
# case does not remove it from backups already made, so they are deleted after BACKUP_KEEP_DAYS
# (default 7). Keep the passphrase file somewhere other than the backups: without it they
# cannot be read.
set -euo pipefail

: "${BACKUP_PASSPHRASE_FILE:?set BACKUP_PASSPHRASE_FILE to a file holding the passphrase}"
[ -s "$BACKUP_PASSPHRASE_FILE" ] || { echo "passphrase file is missing or empty" >&2; exit 1; }

COMPOSE=${COMPOSE:-"docker compose -f docker-compose.prod.yml --env-file .env.production"}
BACKUP_DIR=${BACKUP_DIR:-backups}
BACKUP_KEEP_DAYS=${BACKUP_KEEP_DAYS:-7}
DB_USER=arogyarakshak
DB_NAME=arogyarakshak

in_db() { $COMPOSE exec -T postgres "$@"; }
cipher() { openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -pass "file:$BACKUP_PASSPHRASE_FILE" "$@"; }
# One line per table: name and exact row count.
row_counts() {
  in_db psql -U "$DB_USER" -d "$1" -At -c "SELECT table_name || ' ' || (xpath('/row/c/text()',
    query_to_xml(format('SELECT count(*) AS c FROM public.%I', table_name), false, true, '')))[1]::text
    FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
    ORDER BY table_name"
}

case "${1:-}" in
  backup)
    umask 077
    mkdir -p "$BACKUP_DIR"
    file="$BACKUP_DIR/arogya-$(date -u +%Y%m%dT%H%M%SZ).dump.enc"
    trap 'rm -f "$file.partial"' EXIT
    in_db pg_dump -U "$DB_USER" -d "$DB_NAME" -Fc | cipher -salt -out "$file.partial"
    mv "$file.partial" "$file"
    find "$BACKUP_DIR" -name 'arogya-*.dump.enc*' -mtime "+$BACKUP_KEEP_DAYS" -delete
    echo "$file"
    ;;
  verify)
    file=${2:?usage: backup_db.sh verify <file>}
    scratch="restore_check_$$"
    in_db createdb -U "$DB_USER" "$scratch"
    trap 'in_db dropdb -U "$DB_USER" --if-exists "$scratch"' EXIT
    cipher -d -in "$file" | in_db pg_restore -U "$DB_USER" -d "$scratch" --no-owner --exit-on-error
    echo "schema $(in_db psql -U "$DB_USER" -d "$scratch" -At -c 'SELECT version_num FROM alembic_version')"
    row_counts "$scratch"
    echo "restore check passed: $file"
    ;;
  counts)
    row_counts "$DB_NAME"
    ;;
  *)
    echo "usage: backup_db.sh backup | verify <file> | counts" >&2
    exit 2
    ;;
esac
