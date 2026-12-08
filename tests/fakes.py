"""Objetos mínimos do Discord para testar os comandos sem rede."""

from __future__ import annotations

from types import SimpleNamespace as NS


class Response:
    def __init__(self, out):
        self.out, self.done = out, False

    def is_done(self):
        return self.done

    async def send_message(self, text, **kw):
        self.done = True
        self.out.append(text)

    async def defer(self, **kw):
        self.done = True


class Channel:
    def __init__(self, cid, visible=True, history=()):
        self.id, self.visible, self.sent, self._history, self.deleted = cid, visible, [], list(history), []

    def permissions_for(self, user):
        return NS(view_channel=self.visible)

    async def send(self, content=None, **kw):
        self.sent.append({"content": content, **kw})

    def history(self, limit):
        async def gen():
            for m in self._history[:limit]:
                yield m
        return gen()


def member(uid, roles=(), top=1, bot=False):
    return NS(id=uid, roles=[NS(id=r) for r in roles], top_role=NS(position=top), bot=bot, display_name=f"u{uid}")


class Guild:
    def __init__(self, gid, channels, members=()):
        self.id, self.owner_id, self.name = gid, 999, "Reserva"
        self.channels = {c.id: c for c in channels}
        self.members = {m.id: m for m in members}

    def get_channel(self, cid):
        return self.channels.get(cid)

    get_channel_or_thread = get_channel

    def get_member(self, uid):
        return self.members.get(uid)


def interaction(guild, user, message=None):
    out: list = []
    response = Response(out)

    async def followup(text, **kw):
        out.append(text)

    return NS(guild=guild, user=user, response=response, followup=NS(send=followup), message=message, said=out)
