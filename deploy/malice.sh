#!/usr/bin/env bash
# Liga o Discord na MALICE. Ordem segura: instala a trava, confere que vale e só então grava o token.
#   sudo deploy/malice.sh              instala e confere (não reinicia)
#   sudo deploy/malice.sh --reiniciar  faz o mesmo e reinicia o container dela (só com o "sim" do Hil)
#   sudo deploy/malice.sh --conferir   só confere a trava (rodar depois de atualizar a imagem dela)
#   sudo deploy/malice.sh --desligar   remove o Discord (reinicie depois)
#   sudo deploy/malice.sh --treinar    instala a skill e o texto de Discord no cérebro dela (não reinicia nada)
#   sudo deploy/malice.sh --servico    instala e liga o serviço do gateway no host (mantém o Discord online)
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "rode com sudo" >&2; exit 1; }
box="${MALICE_CONTAINER:-malice-hermes}"
home="${MALICE_HOME:-/opt/data}"
conf="${MALICE_ENV:-/etc/reserva-bots/malice.env}"
here="$(cd "$(dirname "$0")" && pwd)"
hermes=/opt/hermes/.venv/bin/hermes
inside() { docker exec -i -u hermes -w /opt/hermes -e HERMES_HOME="$home" -e PYTHONPATH=/opt/hermes "$box" "$@"; }

# cérebro dela: a skill de Discord e um bloco no SOUL.md (entre marcadores, regravado sem duplicar)
treinar() {
  tar -C "$here/../malice/skills" --exclude=__pycache__ -cf - discord-reserva-em-dia |
    inside sh -c 'mkdir -p "$HERMES_HOME/skills" && rm -rf "$HERMES_HOME/skills/discord-reserva-em-dia" && tar -C "$HERMES_HOME/skills" -xf -'
  # o texto do projeto tem uma fonte só (o FAQ do PREPO): é anexado à skill na hora de instalar, não copiado no repo
  { printf '\n## O projeto (FAQ oficial)\n\n'; sed -n '/^## O que é o Reserva em Dia/,$p' "$here/../.docs/prepo-faq.md"; } |
    inside sh -c 'cat >> "$HERMES_HOME/skills/discord-reserva-em-dia/SKILL.md"'
  # comandos dos outros bots, para ela saber orientar (também com fonte única no .docs)
  { printf '\n## Comandos dos outros bots (você não os aciona; ensine ao Hil só em canal privado)\n\n'
    sed -n '/^## Lista de comandos/,$p' "$here/../.docs/comandos-bots.md"; } |
    inside sh -c 'cat >> "$HERMES_HOME/skills/discord-reserva-em-dia/SKILL.md"'
  { printf '\n## Como o PREPO entende as pessoas (em canal público, só a parte "Para qualquer pessoa")\n\n'
    sed -n '/^## Para qualquer pessoa/,$p' "$here/../.docs/prepo-respostas.md"; } |
    inside sh -c 'cat >> "$HERMES_HOME/skills/discord-reserva-em-dia/SKILL.md"'
  inside /opt/hermes/.venv/bin/python - "$(cat "$here/../malice/soul-discord.md")" <<'PY'
import os, re, sys
path = os.path.join(os.environ["HERMES_HOME"], "SOUL.md")
text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
block = "<!-- reserva-discord:inicio -->\n" + sys.argv[1].strip() + "\n<!-- reserva-discord:fim -->\n"
text = re.sub(r"\n*<!-- reserva-discord:inicio -->.*?<!-- reserva-discord:fim -->\n?", "\n", text, flags=re.S).rstrip() + "\n\n" + block
open(path, "w", encoding="utf-8").write(text)
PY
  echo "Skill e texto de Discord instalados no cérebro dela."
}

# serviço do host: o gateway (que mantém o Discord conectado) não sobe sozinho com o container
servico() {
  install -m 644 "$here/malice-discord-gateway.service" /etc/systemd/system/malice-discord-gateway.service
  systemctl daemon-reload
  systemctl enable --now malice-discord-gateway.service
  echo "Serviço malice-discord-gateway ligado: systemctl status malice-discord-gateway"
}

conferir() { inside /opt/hermes/.venv/bin/python - < "$here/malice_conferir.py"; }
sem_discord() { inside sh -c 'f="$HERMES_HOME/.env"; [ -f "$f" ] || exit 0; grep -v "^DISCORD_" "$f" > "$f.novo" || true; chmod 600 "$f.novo"; mv "$f.novo" "$f"'; }

case "${1:-}" in
  --conferir) conferir; exit ;;
  --treinar) treinar; exit ;;
  --servico) servico; exit ;;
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
treinar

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
