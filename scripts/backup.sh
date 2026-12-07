#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
target="backups/$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$target"
docker compose exec -T db sh -c 'pg_dump -Fc -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$target/database.dump"
docker compose exec -T backend tar -czf - -C /app uploads > "$target/uploads.tar.gz"
sha256sum "$target"/* > "$target/SHA256SUMS"
echo "Backup saved: $target"
