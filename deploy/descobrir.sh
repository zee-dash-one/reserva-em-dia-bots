#!/usr/bin/env bash
# Lista servidor, cargos e canais vistos por um bot:  sudo deploy/descobrir.sh reservo|prepo|malice
set -euo pipefail
bot="${1:?informe reservo, prepo ou malice}"
case "$bot" in reservo|prepo|malice) ;; *) echo "bot desconhecido" >&2; exit 1 ;; esac
file="/etc/reserva-bots/$bot.env"
[ -r "$file" ] || { echo "não consigo ler $file (rode com sudo, depois de deploy/preparar.sh)" >&2; exit 1; }
root="$(cd "$(dirname "$0")/.." && pwd)"
exec docker run --rm --env-file "$file" -v "$root/bots:/app/bots:ro" -w /app -e PYTHONDONTWRITEBYTECODE=1 \
  python:3.12-slim python -m bots.descobrir
