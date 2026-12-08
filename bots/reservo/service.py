"""Executa uma ação confirmada: reserva, confere de novo o alvo, chama o Discord uma vez e registra o resultado."""

from __future__ import annotations

import logging

from bots.reservo import rules as r

log = logging.getLogger("reservo")
NEEDS_MEMBER = ("warn", "timeout", "untimeout", "kick")


class GatewayError(Exception):
    """O Discord recusou ou falhou; a mensagem vai para o cartão."""


async def confirm(actions: r.Actions, action_id: int, actor: r.Person, gateway, *, now: float) -> dict:
    action = actions.claim(action_id, actor, now=now)
    kind, target, data = action["kind"], action["target"], action["data"]
    note = f"RESERVO #{action_id} por {actor.id}: {action['reason']}"[:500]
    try:
        if kind in NEEDS_MEMBER or kind == "ban":
            person = await gateway.person(target)
            if person is None and kind in NEEDS_MEMBER:
                raise GatewayError("O membro saiu do servidor.")
            if person is not None and kind != "untimeout":
                r.check_target(actor, person)
        if kind == "warn":
            detail = await gateway.warn(target, action["reason"], note)
        elif kind == "timeout":
            detail = await gateway.timeout(target, r.DURATIONS[data["duration"]], note)
        elif kind == "purge":
            detail = await gateway.purge(data["channel"], data["ids"], note)
        else:                                   # kick, ban, untimeout, unban
            detail = await getattr(gateway, kind)(target, note)
    except (GatewayError, r.Denied) as exc:
        actions.finish(action_id, False, str(exc), now=now)
    except Exception:  # noqa: BLE001 - o cartão nunca fica preso em execução
        log.exception("falha ao executar a ação %s", action_id)
        actions.finish(action_id, False, "Falha inesperada; confira no Discord antes de repetir.", now=now)
    else:
        actions.finish(action_id, True, detail, now=now)
    return actions.get(action_id)
