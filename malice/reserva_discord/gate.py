"""Trava da MALICE: numa conversa vinda do Discord, só passa direto o que é leitura reconhecida ou criação no
próprio servidor. O resto espera o botão de aprovar do Hil. De outras origens (cockpit, terminal) só se impede
mudar o Discord; o resto não muda."""

from __future__ import annotations

import os
import time
import uuid
from dataclasses import dataclass, field
from typing import Callable, Optional

# sem aprovação: não alteram nada fora da conversa, ou só criam no Discord (PRD M-01, M-02)
DIRECT = frozenset({"clarify", "todo_list", "session_search", "web_search", "web_extract", "skill_view", "skills_list",
                    "react_to_message", "discord_estrutura", "discord_achar_membro", "discord_criar_categoria", "discord_criar_canal",
                    "discord_criar_cargo", "discord_ajustar_canal", "discord_publicar", "discord_encerrar_liberacao"})
DIRECT_ACTIONS = {
    "discord": frozenset({"fetch_messages", "search_members", "create_thread"}),
    "discord_admin": frozenset({"list_guilds", "server_info", "list_channels", "channel_info", "list_roles",
                                "member_info", "list_pins", "pin_message", "unpin_message"}),
}
# o que rodaria depois, fora desta conversa, e por isso fora da trava
NEVER = frozenset({"delegate_task", "cronjob_manage", "a2a_call", "a2a_orchestrate"})
PREVIEW = 600
MAX_MINUTES = 90
# as ferramentas de Discord que já vêm no Hermes passam a funcionar em qualquer sessão quando o token existe
BUILTIN_READS = {
    "discord": frozenset({"fetch_messages", "search_members"}),
    "discord_admin": frozenset({"list_guilds", "server_info", "list_channels", "channel_info", "list_roles",
                                "member_info", "list_pins"}),
}


class Window:
    """Liberação por tempo. Só em memória: reiniciar o gateway fecha."""

    def __init__(self, clock=time.monotonic):
        self.clock, self._until = clock, 0.0

    def open(self, minutes: int) -> None:
        self._until = self.clock() + minutes * 60

    def close(self) -> None:
        self._until = 0.0

    def active(self) -> bool:
        return self.clock() < self._until


def minutes_of(value) -> int:
    text = str(value).strip()
    if not text.isdigit() or not 1 <= int(text) <= MAX_MINUTES:
        raise ValueError(f"o tempo vai de 1 a {MAX_MINUTES} minutos")
    return int(text)


def _reversible(tool: str, args: dict, context) -> bool:
    """Só dar e tirar cargo e permissão de canal, e nunca em cargo de equipe ou de bot."""
    try:
        guild = context.guild()
        if tool == "discord_admin" and args.get("action") in ("add_role", "remove_role"):
            return str(args.get("guild_id")) == guild and not context.protected(str(args.get("role_id")))
        if tool != "discord_permissao_canal":
            return False
        role = str(args.get("cargo"))
        if role == guild:                       # @everyone: dar "ver" abre o canal e o histórico para todos
            return "ver" not in (args.get("permitir") or [])
        return not context.protected(role)
    except Exception:  # noqa: BLE001 - sem conseguir conferir o cargo, pede o botão
        return False


@dataclass(frozen=True)
class Context:
    platform: Callable[[], str]
    user: Callable[[], str]
    bypass: Callable[[], bool]        # aprovações desligadas (/yolo ou approvals.mode: off)
    allowed: Callable[[], set]
    window: Window = field(default_factory=Window)
    protected: Callable[[str], bool] = lambda role: True
    guild: Callable[[], str] = lambda: os.environ.get("DISCORD_GUILD_ID", "")


def _session(name: str) -> str:
    from gateway.session_context import get_session_env
    return get_session_env(name, "")


def _bypass() -> bool:
    from tools import approval, approval_context
    return bool(approval._yolo_active() or approval_context._get_approval_mode() == "off")


def _allowed() -> set:
    return {x.strip() for x in os.environ.get("DISCORD_ALLOWED_USERS", "").split(",") if x.strip()}


def hermes_context(**extra) -> Context:
    return Context(platform=lambda: _session("HERMES_SESSION_PLATFORM"), user=lambda: _session("HERMES_SESSION_USER_ID"),
                   bypass=_bypass, allowed=_allowed, **extra)


def _block(message: str) -> dict:
    return {"action": "block", "message": message}


def decide(tool: str, args: dict, context: Context) -> Optional[dict]:
    """None = segue; {"action": "approve"|"block"} no formato do hook `pre_tool_call` do Hermes."""
    try:
        if context.platform() != "discord":
            if tool in BUILTIN_READS and args.get("action") not in BUILTIN_READS[tool]:
                return _block("Mudanças no Discord só por uma conversa do Hil no próprio Discord.")
            return None
        if context.user() not in context.allowed():
            return _block("Só o Hil usa a MALICE no Discord.")
        if tool in NEVER:
            return _block(f"{tool} não é permitido em conversa do Discord: rodaria fora da confirmação.")
        if tool in DIRECT or args.get("action") in DIRECT_ACTIONS.get(tool, ()):
            return None
        if context.bypass():
            return _block("As aprovações estão desligadas; pelo Discord isso não executa. Religue-as.")
        key = f"reserva:{tool}:{uuid.uuid4().hex}"
        if tool == "discord_liberar":
            try:
                minutes = minutes_of(args.get("minutos"))
            except ValueError as exc:
                return _block(str(exc))
            return {"action": "approve", "rule_key": key, "message":
                    f"Godmode por {minutes} min. Sem botão: dar e tirar cargo e mudar permissão de canal (menos Mod, "
                    "Admin e bots). Apagar, @everyone e comandos no servidor continuam pedindo."}
        if context.window.active() and _reversible(tool, args, context):
            return None
        detail = " ".join(f"{k}={v}" for k, v in args.items())[:PREVIEW]
        return {"action": "approve", "message": f"{tool}: {detail}".strip(),
                "rule_key": key}
    except Exception:  # noqa: BLE001 - sem saber a origem, não executa
        return _block("Não consegui conferir a origem da conversa; nada foi executado.")
