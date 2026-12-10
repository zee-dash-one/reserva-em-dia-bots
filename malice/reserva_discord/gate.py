"""Trava da MALICE: numa conversa vinda do Discord, só passa direto o que é leitura reconhecida ou criação no
próprio servidor. O resto espera o botão de aprovar do Hil. De outras origens (cockpit, terminal) só se impede
mudar o Discord; o resto não muda."""

from __future__ import annotations

import os
import uuid
from dataclasses import dataclass
from typing import Callable, Optional

# sem aprovação: não alteram nada fora da conversa, ou só criam no Discord (PRD M-01, M-02)
DIRECT = frozenset({"clarify", "todo_list", "session_search", "web_search", "web_extract", "skill_view", "skills_list",
                    "react_to_message", "discord_estrutura", "discord_achar_membro", "discord_criar_categoria", "discord_criar_canal",
                    "discord_criar_cargo", "discord_ajustar_canal", "discord_publicar"})
DIRECT_ACTIONS = {
    "discord": frozenset({"fetch_messages", "search_members", "create_thread"}),
    "discord_admin": frozenset({"list_guilds", "server_info", "list_channels", "channel_info", "list_roles",
                                "member_info", "list_pins", "pin_message", "unpin_message"}),
}
# o que rodaria depois, fora desta conversa, e por isso fora da trava
NEVER = frozenset({"delegate_task", "cronjob_manage", "a2a_call", "a2a_orchestrate"})
PREVIEW = 600
# as ferramentas de Discord que já vêm no Hermes passam a funcionar em qualquer sessão quando o token existe
BUILTIN_READS = {
    "discord": frozenset({"fetch_messages", "search_members"}),
    "discord_admin": frozenset({"list_guilds", "server_info", "list_channels", "channel_info", "list_roles",
                                "member_info", "list_pins"}),
}


@dataclass(frozen=True)
class Context:
    platform: Callable[[], str]
    user: Callable[[], str]
    bypass: Callable[[], bool]        # aprovações desligadas (/yolo ou approvals.mode: off)
    allowed: Callable[[], set]


def _session(name: str) -> str:
    from gateway.session_context import get_session_env
    return get_session_env(name, "")


def _bypass() -> bool:
    from tools import approval, approval_context
    return bool(approval._yolo_active() or approval_context._get_approval_mode() == "off")


def _allowed() -> set:
    return {x.strip() for x in os.environ.get("DISCORD_ALLOWED_USERS", "").split(",") if x.strip()}


def hermes_context() -> Context:
    return Context(platform=lambda: _session("HERMES_SESSION_PLATFORM"), user=lambda: _session("HERMES_SESSION_USER_ID"),
                   bypass=_bypass, allowed=_allowed)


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
        detail = " ".join(f"{k}={v}" for k, v in args.items())[:PREVIEW]
        return {"action": "approve", "message": f"{tool}: {detail}".strip(),
                "rule_key": f"reserva:{tool}:{uuid.uuid4().hex}"}
    except Exception:  # noqa: BLE001 - sem saber a origem, não executa
        return _block("Não consegui conferir a origem da conversa; nada foi executado.")
