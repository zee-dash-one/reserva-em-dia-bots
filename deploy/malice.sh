#!/usr/bin/env bash
# Liga o Discord na MALICE. Ordem segura: instala a trava, confere que vale e só então grava o token.
#   sudo deploy/malice.sh              instala e confere (não reinicia)
#   sudo deploy/malice.sh --reiniciar  faz o mesmo e reinicia o container dela (só com o "sim" do Hil)
#   sudo deploy/malice.sh --conferir   só confere a trava (rodar depois de atualizar a imagem dela)
#   sudo deploy/malice.sh --desligar   remove o Discord (reinicie depois)
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "rode com sudo" >&2; exit 1; }
box="${MALICE_CONTAINER:-malice-hermes}"
home="${MALICE_HOME:-/opt/data}"
conf="${MALICE_ENV:-/etc/reserva-bots/malice.env}"
here="$(cd "$(dirname "$0")" && pwd)"
hermes=/opt/hermes/.venv/bin/hermes
inside() { docker exec -i -u hermes -w /opt/hermes -e HERMES_HOME="$home" -e PYTHONPATH=/opt/hermes "$box" "$@"; }

conferir() { inside /opt/hermes/.venv/bin/python - < "$here/malice_conferir.py"; }
sem_discord() { inside sh -c 'f="$HERMES_HOME/.env"; [ -f "$f" ] || exit 0; grep -v "^DISCORD_" "$f" > "$f.novo" || true; chmod 600 "$f.novo"; mv "$f.novo" "$f"'; }

case "${1:-}" in
  --conferir) conferir; exit ;;
  --desligar) sem_discord; echo "Discord removido. Reinicie: docker restart $box"; exit ;;
  ""|--reiniciar) ;;
  *) echo "opção desconhecida" >&2; exit 1 ;;
esac

valor() { sed -n "s/^$1=//p" "$conf" | head -1 | tr -d '[:space:]'; }
token="$(valor DISCORD_BOT_TOKEN)"; guild="$(valor DISCORD_GUILD_ID)"
user="$(valor DISCORD_ALLOWED_USERS)"; channel="$(valor DISCORD_HOME_CHANNEL)"
[ -n "$token" ] || { echo "falta DISCORD_BOT_TOKEN em $conf" >&2; exit 1; }
[[ "$guild" =~ ^[0-9]+$ ]] || { echo "falta DISCORD_GUILD_ID em $conf" >&2; exit 1; }
[[ "$user" =~ ^[0-9]+$ ]] || { echo "DISCORD_ALLOWED_USERS precisa ser UM ID: o seu" >&2; exit 1; }
[ -z "$channel" ] || [[ "$channel" =~ ^[0-9]+$ ]] || { echo "DISCORD_HOME_CHANNEL precisa ser um ID" >&2; exit 1; }

tar -C "$here/../malice" --exclude=__pycache__ -cf - reserva_discord |
  inside sh -c 'mkdir -p "$HERMES_HOME/plugins" && rm -rf "$HERMES_HOME/plugins/reserva_discord" && tar -C "$HERMES_HOME/plugins" -xf -'
inside "$hermes" plugins enable reserva_discord </dev/null
conferir

# o token vai pela entrada padrão, nunca como argumento de comando
sem_discord
{
  printf 'DISCORD_BOT_TOKEN=%s\nDISCORD_GUILD_ID=%s\nDISCORD_ALLOWED_USERS=%s\n' "$token" "$guild" "$user"
  # no canal dela, responde sem precisar de @menção; mensagem direta continua valendo
  [ -z "$channel" ] || printf 'DISCORD_HOME_CHANNEL=%s\nDISCORD_ALLOWED_CHANNELS=%s\nDISCORD_FREE_RESPONSE_CHANNELS=%s\n' "$channel" "$channel" "$channel"
} | inside sh -c 'umask 077; cat >> "$HERMES_HOME/.env"'
echo "Configuração gravada."
conferir

if [ "${1:-}" = "--reiniciar" ]; then docker restart "$box" >/dev/null; echo "MALICE reiniciada."; else
  echo "Para valer: docker restart $box"; fi
