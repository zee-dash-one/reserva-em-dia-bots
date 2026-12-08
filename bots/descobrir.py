"""Mostra o servidor, os cargos e os canais de texto que um bot enxerga, para preencher a configuração.

Uso:  sudo deploy/descobrir.sh reservo      (lê /etc/reserva-bots/reservo.env; nunca imprime o token)
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

API = "https://discord.com/api/v10"


def http(path: str, token: str):
    request = urllib.request.Request(API + path, headers={"Authorization": "Bot " + token,
                                                          "User-Agent": "DiscordBot (reserva-bots, 1.0)"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def describe(token: str, guild_id, fetch=http) -> str:
    me = fetch("/users/@me", token)
    out = [f"Bot: {me['username']} (id do app {me['id']})"]
    guilds = fetch("/users/@me/guilds", token)
    if not guilds:
        return "\n".join(out + ["O bot não está em nenhum servidor: convide-o primeiro."])
    for guild in guilds:
        if guild_id and str(guild["id"]) != str(guild_id):
            continue
        out.append(f"\nServidor: {guild['name']}  ->  DISCORD_GUILD_ID={guild['id']}")
        out.append("Cargos (do mais alto para o mais baixo):")
        for role in sorted(fetch(f"/guilds/{guild['id']}/roles", token), key=lambda r: -r["position"]):
            out.append(f"  {role['id']}  {role['name']}")
        out.append("Canais de texto:")
        for channel in fetch(f"/guilds/{guild['id']}/channels", token):
            if channel["type"] in (0, 5):
                out.append(f"  {channel['id']}  #{channel['name']}")
    return "\n".join(out)


def main() -> int:
    token = (os.environ.get("DISCORD_TOKEN") or os.environ.get("DISCORD_BOT_TOKEN") or "").strip()
    if not token:
        print("Falta DISCORD_TOKEN no arquivo de configuração.", file=sys.stderr)
        return 2
    try:
        print(describe(token, os.environ.get("DISCORD_GUILD_ID") or None))
    except urllib.error.HTTPError as exc:
        print(f"O Discord recusou (HTTP {exc.code}). Confira o token.", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Sem resposta do Discord ({type(exc).__name__}).", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
