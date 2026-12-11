"""Ferramentas de servidor que a MALICE não tinha: canais, categorias, cargos, permissões e publicação."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

API = "https://discord.com/api/v10"
SNOWFLAKE = re.compile(r"^[0-9]{1,20}$")
TEXT, VOICE, CATEGORY = 0, 2, 4
MANAGE_CHANNEL = 1 << 4
PERMISSIONS = {"ver": 1 << 10, "enviar": 1 << 11, "apagar_mensagens": 1 << 13, "ler_historico": 1 << 16,
               "entrar_voz": 1 << 20, "falar": 1 << 21, "criar_topicos": 1 << 35, "enviar_em_topicos": 1 << 38}


def http(method: str, path: str, body=None):
    request = urllib.request.Request(
        API + path, method=method, data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bot " + os.environ["DISCORD_BOT_TOKEN"], "Content-Type": "application/json",
                 "User-Agent": "DiscordBot (reserva-malice, 1.0)"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"o Discord recusou (HTTP {exc.code})") from None
    return json.loads(raw) if raw else {}


def _id(value) -> str:
    if not SNOWFLAKE.match(str(value or "")):
        raise ValueError("ID inválido: use o número do canal ou cargo (veja discord_estrutura)")
    return str(value)


def _text(value, limit: int) -> str:
    value = str(value or "").strip()
    if not 0 < len(value) <= limit:
        raise ValueError(f"texto vazio ou com mais de {limit} caracteres")
    return value


def _bits(names) -> int:
    unknown = [n for n in names or [] if n not in PERMISSIONS]
    if unknown:
        raise ValueError(f"permissão fora da lista: {', '.join(map(str, unknown))} (aceitas: {', '.join(PERMISSIONS)})")
    total = 0
    for name in names or []:
        total |= PERMISSIONS[name]
    return total


STAFF = {"admin", "mod", "reservo", "prepo", "malice"}
# administrar, expulsar, banir, gerir canais, servidor, mensagens, apelidos, cargos, webhooks, membros em espera
POWERS = sum(1 << bit for bit in (1, 2, 3, 4, 5, 13, 27, 28, 29, 40))


def protected_role(role_id: str, *, rest=http, guild=None) -> bool:
    """Cargo de equipe, de bot ou com poder de gestão. Cargo desconhecido conta como protegido."""
    roles = rest("GET", f"/guilds/{_id(guild or os.environ.get('DISCORD_GUILD_ID'))}/roles")
    role = next((r for r in roles if r["id"] == role_id), None)
    return (role is None or bool(role.get("managed")) or role["name"].lower() in STAFF
            or bool(int(role.get("permissions") or 0) & POWERS))


class Tools:
    def __init__(self, *, rest=http, guild=None, context=None):
        from . import gate
        self.rest, self._guild, self.context = rest, guild, context or gate.hermes_context()

    def _server(self) -> str:
        """Só numa conversa do Discord com o Hil: o cockpit e outros canais não administram o servidor."""
        if self.context.platform() != "discord" or self.context.user() not in self.context.allowed():
            raise PermissionError("estas ferramentas só funcionam numa conversa do Discord com o Hil")
        return _id(self._guild or os.environ.get("DISCORD_GUILD_ID"))

    def liberar(self, a):
        """Só chega aqui depois do botão: a trava pede aprovação para esta ferramenta."""
        from . import gate
        self._server()
        minutes = gate.minutes_of(a.get("minutos"))
        self.context.window.open(minutes)
        return {"liberado": True, "minutos": minutes}

    def encerrar_liberacao(self, a):
        self._server()
        self.context.window.close()
        return {"liberado": False}

    def estrutura(self, a):
        guild = self._server()
        channels = sorted(self.rest("GET", f"/guilds/{guild}/channels"), key=lambda c: c.get("position", 0))
        roles = sorted(self.rest("GET", f"/guilds/{guild}/roles"), key=lambda r: -r.get("position", 0))
        item = lambda c: {"id": c["id"], "nome": c["name"], "tipo": {TEXT: "texto", VOICE: "voz"}.get(c["type"], c["type"])}
        categories = [{"id": c["id"], "nome": c["name"], "canais": [item(x) for x in channels if x.get("parent_id") == c["id"]]}
                      for c in channels if c["type"] == CATEGORY]
        loose = [item(c) for c in channels if c["type"] != CATEGORY and not c.get("parent_id")]
        return {"categorias": categories, "sem_categoria": loose,
                "cargos": [{"id": r["id"], "nome": r["name"]} for r in roles],
                "aviso": "Só vem o que você enxerga: canal privado sem o seu cargo não aparece, mas pode existir."}

    def achar_membro(self, a):
        guild = self._server()
        nome = _text(a.get("nome"), 100).lstrip("@")
        found = self.rest("GET", f"/guilds/{guild}/members/search?query={urllib.parse.quote(nome)}&limit=10")
        return {"membros": [{"id": m["user"]["id"], "usuario": m["user"]["username"],
                             "nome": m.get("nick") or m["user"].get("global_name") or m["user"]["username"],
                             "cargos": m.get("roles", [])} for m in found]}

    def criar_categoria(self, a):
        guild = self._server()
        return self.rest("POST", f"/guilds/{guild}/channels", {"name": _text(a.get("nome"), 100), "type": CATEGORY})

    def criar_canal(self, a):
        guild = self._server()
        body = {"name": _text(a.get("nome"), 100), "type": VOICE if a.get("tipo") == "voz" else TEXT}
        if a.get("categoria"):
            body["parent_id"] = _id(a["categoria"])
        if a.get("topico"):
            body["topic"] = _text(a["topico"], 1024)
        if a.get("somente_cargo"):                      # privado: todos deixam de ver, o cargo passa a ver
            # o próprio bot também precisa ver o canal: sem isso ela perde o acesso e não consegue mais ajustá-lo nem apagá-lo
            me = _id(self.rest("GET", "/users/@me")["id"])
            own = PERMISSIONS["ver"] | PERMISSIONS["enviar"] | PERMISSIONS["ler_historico"] | MANAGE_CHANNEL
            body["permission_overwrites"] = [
                {"id": guild, "type": 0, "deny": str(PERMISSIONS["ver"])},
                {"id": _id(a["somente_cargo"]), "type": 0, "allow": str(PERMISSIONS["ver"])},
                {"id": me, "type": 1, "allow": str(own)}]
        return self.rest("POST", f"/guilds/{guild}/channels", body)

    def criar_cargo(self, a):
        guild = self._server()
        return self.rest("POST", f"/guilds/{guild}/roles",
                         {"name": _text(a.get("nome"), 100), "permissions": "0", "mentionable": False})

    def ajustar_canal(self, a):
        self._server()
        body = {}
        if a.get("nome"):
            body["name"] = _text(a["nome"], 100)
        if a.get("topico"):
            body["topic"] = _text(a["topico"], 1024)
        if a.get("categoria"):
            body["parent_id"] = _id(a["categoria"])
        if not body:
            raise ValueError("diga o que mudar: nome, topico ou categoria")
        return self.rest("PATCH", f"/channels/{_id(a.get('canal'))}", body)

    def _post(self, a, parse):
        self._server()
        return self.rest("POST", f"/channels/{_id(a.get('canal'))}/messages",
                         {"content": _text(a.get("texto"), 2000), "allowed_mentions": {"parse": parse}})

    def publicar(self, a):
        if not a.get("mencionar"):
            return self._post(a, [])
        self._server()
        who = _id(a["mencionar"])
        return self.rest("POST", f"/channels/{_id(a.get('canal'))}/messages",
                         {"content": _text(f"<@{who}> {a.get('texto') or ''}", 2000),
                          "allowed_mentions": {"parse": [], "users": [who]}})

    def publicar_para_todos(self, a):
        return self._post(a, ["everyone"])

    def permissao_canal(self, a):
        self._server()
        return self.rest("PUT", f"/channels/{_id(a.get('canal'))}/permissions/{_id(a.get('cargo'))}",
                         {"type": 0, "allow": str(_bits(a.get("permitir"))), "deny": str(_bits(a.get("negar")))})

    def apagar_canal(self, a):
        self._server()
        return self.rest("DELETE", f"/channels/{_id(a.get('canal'))}")

    def apagar_cargo(self, a):
        guild = self._server()
        return self.rest("DELETE", f"/guilds/{guild}/roles/{_id(a.get('cargo'))}")


S = {"type": "string"}
LIST = {"type": "array", "items": {"type": "string", "enum": list(PERMISSIONS)}}
SPECS = {
    "liberar": ("Godmode: quando o Hil disser 'ative Godmode por N minutos' ou pedir para liberar ações por um tempo: por 1 a 90 minutos, dar e tirar cargo e mudar "
                "permissão de canal deixam de pedir botão. Pede aprovação.", {"minutos": {"type": "integer"}}, ["minutos"]),
    "encerrar_liberacao": ("Desativa o Godmode (encerra já a liberação por tempo).", {}, []),
    "estrutura": ("Lista categorias, canais e cargos do servidor com os IDs.", {}, []),
    "achar_membro": ("Acha um membro pelo nome (o do @, apelido ou usuário) e devolve o ID e os cargos. Use antes "
                     "de dar ou tirar cargo; nunca peça o ID ao Hil sem tentar aqui.", {"nome": S}, ["nome"]),
    "criar_categoria": ("Cria uma categoria.", {"nome": S}, ["nome"]),
    "criar_canal": ("Cria um canal. somente_cargo (ID) deixa o canal privado para esse cargo.",
                    {"nome": S, "tipo": {"type": "string", "enum": ["texto", "voz"]}, "categoria": S, "topico": S,
                     "somente_cargo": S}, ["nome"]),
    "criar_cargo": ("Cria um cargo sem nenhuma permissão.", {"nome": S}, ["nome"]),
    "ajustar_canal": ("Muda nome, tópico ou categoria de um canal.",
                      {"canal": S, "nome": S, "topico": S, "categoria": S}, ["canal"]),
    "publicar": ("Publica uma mensagem num canal. Só marca alguém se vier em mencionar (ID do membro).",
                 {"canal": S, "texto": S, "mencionar": S}, ["canal", "texto"]),
    "publicar_para_todos": ("Publica mencionando @everyone. Pede aprovação.", {"canal": S, "texto": S}, ["canal", "texto"]),
    "permissao_canal": ("Define o que um cargo pode num canal. Pede aprovação.",
                        {"canal": S, "cargo": S, "permitir": LIST, "negar": LIST}, ["canal", "cargo"]),
    "apagar_canal": ("Apaga um canal. Pede aprovação.", {"canal": S}, ["canal"]),
    "apagar_cargo": ("Apaga um cargo. Pede aprovação.", {"cargo": S}, ["cargo"]),
}
