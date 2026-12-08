"""Anuncia cada edição nova uma única vez. A marca é gravada antes do envio e devolvida se o envio falhar."""

from __future__ import annotations

import asyncio

from bots.comum import store

MARK = "ultima_edicao_anunciada"


async def announce(db, portal, send) -> None:
    listing = await asyncio.to_thread(portal.listing)
    last = store.get_mark(db, MARK)
    if last is None:                                   # primeira olhada: o que já existe não é novidade
        store.set_mark(db, MARK, str(listing[-1][0] if listing else 0))
        return
    for number, date in listing:
        previous = int(store.get_mark(db, MARK))
        if number <= previous:
            continue
        edition = await asyncio.to_thread(portal.edition, number, date)
        store.set_mark(db, MARK, str(number))
        try:
            await send(edition)
        except Exception:
            store.set_mark(db, MARK, str(previous))
            raise
