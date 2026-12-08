"""Nível de uma pessoa a partir dos cargos. Dúvida nega: sem cargo conhecido, nível None."""

from __future__ import annotations

from typing import Iterable, Optional


def level(role_ids: Iterable[int], *, is_owner: bool, admin_roles, mod_roles) -> Optional[str]:
    roles = set(role_ids)
    if is_owner or roles & set(admin_roles):
        return "admin"
    return "mod" if roles & set(mod_roles) else None
