#!/usr/bin/env bash
# Cria as pastas e os arquivos de configuração vazios. Não sobrescreve o que já existe. Rodar com sudo.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "rode com sudo" >&2; exit 1; }

install -d -m 0755 -o root -g root /etc/reserva-bots
install -d -m 0750 -o 10001 -g 10001 /opt/data/reserva-bots /opt/data/reserva-bots/reservo /opt/data/reserva-bots/prepo
chmod 0755 /opt/data/reserva-bots

novo() { # arquivo, conteúdo pela entrada padrão
  if [ -e "$1" ]; then echo "mantido: $1"; cat >/dev/null; else (umask 027; cat >"$1"); echo "criado:  $1"; fi
}

novo /etc/reserva-bots/reservo.env <<'FIM'
# RESERVO. Preencha depois do "=" , sem aspas.
DISCORD_TOKEN=
DISCORD_GUILD_ID=
# IDs de cargos, separados por vírgula
ADMIN_ROLE_IDS=
MOD_ROLE_IDS=
# canal privado onde saem os cartões de confirmação
MOD_CHANNEL_ID=
FIM
novo /etc/reserva-bots/prepo.env <<'FIM'
# PREPO. Preencha depois do "=" , sem aspas.
DISCORD_TOKEN=
DISCORD_GUILD_ID=
# cargos de membro (Essencial, Completo), separados por vírgula
MEMBER_ROLE_IDS=
# canal para avisar edição nova (vazio = não avisa)
EDITIONS_CHANNEL_ID=
FIM
novo /etc/reserva-bots/malice.env <<'FIM'
# MALICE no Discord. Preencha depois do "=" , sem aspas.
DISCORD_BOT_TOKEN=
DISCORD_GUILD_ID=
# SOMENTE o seu ID de usuário
DISCORD_ALLOWED_USERS=
# canal privado dela (vazio = só mensagem direta)
DISCORD_HOME_CHANNEL=
FIM
echo "Edite com: sudo nano /etc/reserva-bots/<bot>.env"
