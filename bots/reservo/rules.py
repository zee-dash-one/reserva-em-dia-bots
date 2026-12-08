"""Regras de moderação do RESERVO, sem Discord: quem propõe, quem confirma, sobre quem, uma única vez."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from typing import Optional

from bots.comum import store

TTL = 15 * 60
REASON_MAX = 400
ANY = frozenset({"admin", "mod"})
ADMIN = frozenset({"admin"})
CONFIRMERS = {"warn": ANY, "timeout": ANY, "purge": ANY, "untimeout": ANY, "kick": ADMIN, "ban": ADMIN, "unban": ADMIN}
DURATIONS = {"10m": 600, "1h": 3600, "1d": 86400, "7d": 7 * 86400}
LABELS = {"warn": "Aviso", "timeout": "Silenciar", "purge": "Apagar mensagens", "kick": "Expulsar",
          "ban": "Banir", "untimeout": "Retirar silêncio", "unban": "Retirar ban"}
REVERSE = {"timeout": "untimeout", "ban": "unban"}


class Denied(Exception):
    """A pessoa não pode; a mensagem é segura para mostrar a ela."""


class NotPending(Exception):
    """O cartão já foi decidido ou venceu."""


@dataclass(frozen=True)
class Person:
    id: int
    level: Optional[str]          # "admin" | "mod" | None
    top: int                      # posição do cargo mais alto
    is_bot: bool = False
    is_owner: bool = False        # dono do servidor


def check_target(actor: Person, target: Person) -> None:
    if target.id == actor.id:
        raise Denied("Não dá para aplicar a ação em você.")
    if target.is_owner:
        raise Denied("O dono do servidor não pode ser alvo.")
    if target.is_bot:
        raise Denied("Ações não valem para bots.")
    if target.level:
        raise Denied("Quem é da moderação ou administração não pode ser alvo.")
    if not actor.is_owner and target.top >= actor.top:
        raise Denied("O membro está no mesmo nível ou acima de você na hierarquia.")


class Actions:
    def __init__(self, db: sqlite3.Connection):
        self.db = db

    def propose(self, kind: str, actor: Person, target: Optional[Person], reason: str, data: dict, *, now: float) -> int:
        if actor.level not in ANY:
            self._log(now, actor.id, "propose:" + kind, "negado")
            raise Denied("Só a moderação usa este comando.")
        reason = " ".join((reason or "").split())
        if not 0 < len(reason) <= REASON_MAX:
            raise Denied(f"Informe o motivo (até {REASON_MAX} caracteres).")
        if target is not None:
            try:
                check_target(actor, target)
            except Denied:
                self._log(now, actor.id, "propose:" + kind, "alvo protegido")
                raise
        cur = self.db.execute(
            "INSERT INTO actions (kind, target, proposer, reason, data, created, expires) VALUES (?,?,?,?,?,?,?)",
            (kind, target.id if target else 0, actor.id, reason, json.dumps(data), now, now + TTL))
        self._log(now, actor.id, "propose:" + kind, "ok", cur.lastrowid)
        return cur.lastrowid

    def get(self, action_id: int) -> Optional[dict]:
        row = self.db.execute("SELECT * FROM actions WHERE id = ?", (action_id,)).fetchone()
        return None if row is None else {**dict(row), "data": json.loads(row["data"])}

    def _pending(self, action_id: int, actor: Person, now: float, event: str) -> dict:
        action = self.get(action_id)
        if action is None or action["state"] != "pending":
            raise NotPending("Este cartão já foi decidido.")
        if now > action["expires"]:
            self.db.execute("UPDATE actions SET state = 'expired' WHERE id = ? AND state = 'pending'", (action_id,))
            self._log(now, actor.id, event, "vencido", action_id)
            raise NotPending("Este cartão venceu. Proponha de novo.")
        return action

    def claim(self, action_id: int, actor: Person, *, now: float) -> dict:
        """Reserva a execução. O UPDATE condicional garante que dois cliques não executem duas vezes."""
        action = self._pending(action_id, actor, now, "confirm")
        allowed = CONFIRMERS[action["kind"]]
        if actor.level not in allowed:
            self._log(now, actor.id, "confirm", "negado", action_id)
            raise Denied("Só administrador confirma esta ação." if allowed == ADMIN
                         else "Só a moderação confirma esta ação.")
        cur = self.db.execute("UPDATE actions SET state = 'executing', decider = ?, decided = ? "
                              "WHERE id = ? AND state = 'pending'", (actor.id, now, action_id))
        if cur.rowcount != 1:
            raise NotPending("Este cartão já foi decidido.")
        self._log(now, actor.id, "confirm", "ok", action_id)
        return self.get(action_id)

    def cancel(self, action_id: int, actor: Person, *, now: float) -> None:
        self._pending(action_id, actor, now, "cancel")
        if actor.level not in ANY:
            self._log(now, actor.id, "cancel", "negado", action_id)
            raise Denied("Só a moderação cancela.")
        self.db.execute("UPDATE actions SET state = 'cancelled', decider = ?, decided = ? WHERE id = ? "
                        "AND state = 'pending'", (actor.id, now, action_id))
        self._log(now, actor.id, "cancel", "ok", action_id)

    def refuse(self, action_id: int, detail: str, *, now: float) -> None:
        """A situação mudou entre confirmar e executar (o alvo virou moderador, saiu etc.)."""
        self.finish(action_id, False, detail, now=now)

    def finish(self, action_id: int, ok: bool, detail: str, *, now: float) -> None:
        self.db.execute("UPDATE actions SET state = ?, detail = ? WHERE id = ? AND state = 'executing'",
                        ("done" if ok else "failed", detail[:500], action_id))
        action = self.get(action_id)
        self._log(now, action["decider"] or 0, "execute:" + action["kind"], "ok" if ok else "falhou", action_id)

    def history(self, target_id: int, limit: int = 15) -> list:
        rows = self.db.execute("SELECT id FROM actions WHERE target = ? ORDER BY id DESC LIMIT ?",
                               (target_id, limit)).fetchall()
        return [self.get(r["id"]) for r in rows]

    def report(self, *, since: float) -> dict:
        out = {"por_tipo": {}, "por_moderador": {}}
        for r in self.db.execute("SELECT kind, decider FROM actions WHERE state = 'done' AND decided >= ?", (since,)):
            out["por_tipo"][r["kind"]] = out["por_tipo"].get(r["kind"], 0) + 1
            out["por_moderador"][r["decider"]] = out["por_moderador"].get(r["decider"], 0) + 1
        return out

    def reversal(self, action_id: int) -> tuple:
        action = self.get(action_id)
        if action is None or action["state"] != "done" or action["kind"] not in REVERSE:
            raise Denied("Só dá para desfazer um silêncio ou ban que foi executado.")
        return REVERSE[action["kind"]], action["target"]

    def _log(self, now: float, actor: int, event: str, result: str, action_id: Optional[int] = None) -> None:
        store.audit(self.db, now=now, actor=actor, event=event, result=result, action_id=action_id)
