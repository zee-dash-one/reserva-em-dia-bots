"""Configuração por ambiente. Falha fechada: o que falta é listado pelo NOME; valores nunca são mostrados."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Optional

ROOT = Path(__file__).resolve().parents[2]


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Reservo:
    guild: int
    data_dir: str
    admin_roles: frozenset
    mod_roles: frozenset
    mod_channel: int
    token: str = field(repr=False)


@dataclass(frozen=True)
class Prepo:
    guild: int
    data_dir: str
    member_roles: frozenset
    editions_channel: Optional[int]
    portal_api: str
    portal_site: str
    faq_path: str
    themes_path: str
    token: str = field(repr=False)


def _read(env: Mapping[str, str], required: tuple, ids: tuple, lists: tuple) -> dict:
    out: dict = {}
    problems: list = []
    for name in required:
        value = (env.get(name) or "").strip()
        if not value:
            problems.append(f"{name} (vazio)")
            continue
        try:
            if name in ids:
                out[name] = int(value)
            elif name in lists:
                out[name] = frozenset(int(x) for x in value.split(",") if x.strip())
                if not out[name]:
                    problems.append(f"{name} (vazio)")
            else:
                out[name] = value
        except ValueError:
            problems.append(f"{name} (esperado número de ID)")
    if problems:
        raise ConfigError("configuração incompleta: " + ", ".join(problems))
    return out


def reservo(env: Mapping[str, str]) -> Reservo:
    v = _read(env, ("DISCORD_TOKEN", "DISCORD_GUILD_ID", "DATA_DIR", "ADMIN_ROLE_IDS", "MOD_ROLE_IDS", "MOD_CHANNEL_ID"),
              ids=("DISCORD_GUILD_ID", "MOD_CHANNEL_ID"), lists=("ADMIN_ROLE_IDS", "MOD_ROLE_IDS"))
    return Reservo(token=v["DISCORD_TOKEN"], guild=v["DISCORD_GUILD_ID"], data_dir=v["DATA_DIR"],
                   admin_roles=v["ADMIN_ROLE_IDS"], mod_roles=v["MOD_ROLE_IDS"], mod_channel=v["MOD_CHANNEL_ID"])


def prepo(env: Mapping[str, str]) -> Prepo:
    v = _read(env, ("DISCORD_TOKEN", "DISCORD_GUILD_ID", "DATA_DIR", "MEMBER_ROLE_IDS"),
              ids=("DISCORD_GUILD_ID",), lists=("MEMBER_ROLE_IDS",))
    channel = (env.get("EDITIONS_CHANNEL_ID") or "").strip()
    if channel and not channel.isdigit():
        raise ConfigError("configuração incompleta: EDITIONS_CHANNEL_ID (esperado número de ID)")
    return Prepo(token=v["DISCORD_TOKEN"], guild=v["DISCORD_GUILD_ID"], data_dir=v["DATA_DIR"],
                 member_roles=v["MEMBER_ROLE_IDS"], editions_channel=int(channel) if channel else None,
                 portal_api=(env.get("PORTAL_API") or "https://reserva-em-dia-api.reserva-em-dia.workers.dev").rstrip("/"),
                 portal_site=(env.get("PORTAL_SITE") or "https://reserva-em-dia.pages.dev").rstrip("/"),
                 faq_path=env.get("FAQ_PATH") or str(ROOT / ".docs" / "prepo-faq.md"),
                 themes_path=env.get("THEMES_PATH") or str(
                     ROOT.parent / "custo-zero/produtos/reserva-em-dia/produto/prepo/temas.md"))
