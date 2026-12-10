"""Plugin do Hermes: trava de aprovação para conversas do Discord e ferramentas de servidor."""

from __future__ import annotations

import json
import os

from . import admin, gate


def _handler(tools, name):
    def run(args=None, **_ignored) -> str:
        try:
            return json.dumps(getattr(tools, name)(args or {}), ensure_ascii=False)
        except Exception as exc:  # noqa: BLE001 - o erro volta para a conversa, sem derrubar o agente
            return json.dumps({"error": str(exc) or type(exc).__name__}, ensure_ascii=False)
    return run


def register(ctx) -> None:
    context = gate.hermes_context(protected=admin.protected_role)
    ctx.register_hook("pre_tool_call", lambda tool_name="", args=None, **_: gate.decide(tool_name, args or {}, context))
    tools = admin.Tools(context=context)
    for name, (description, properties, required) in admin.SPECS.items():
        ctx.register_tool(
            name=f"discord_{name}", toolset="reserva_discord", handler=_handler(tools, name),
            check_fn=lambda: bool(os.environ.get("DISCORD_BOT_TOKEN")),
            schema={"name": f"discord_{name}", "description": description,
                    "parameters": {"type": "object", "properties": properties, "required": required}})
