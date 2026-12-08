import asyncio

import pytest

from bots.comum import store
from bots.reservo import rules as r
from bots.reservo import service

ADMIN = r.Person(1, "admin", top=50)
MOD = r.Person(2, "mod", top=40)
MEMBER = r.Person(9, None, top=10)


class Gateway:
    def __init__(self, people=None, fail=None):
        self.people = {MEMBER.id: MEMBER} if people is None else people
        self.fail, self.calls = fail, []

    async def person(self, user_id):
        return self.people.get(user_id)

    def __getattr__(self, name):
        async def call(*args):
            if self.fail:
                raise service.GatewayError(self.fail)
            self.calls.append((name, *args))
            return f"{name} feito"
        return call


@pytest.fixture
def actions(tmp_path):
    return r.Actions(store.connect(tmp_path / "r.db"))


def confirm(actions, aid, who=ADMIN, gw=None, now=1001):
    gw = gw or Gateway()
    return asyncio.run(service.confirm(actions, aid, who, gw, now=now)), gw


@pytest.mark.parametrize("kind,data,call", [
    ("warn", {}, ("warn", 9, "spam")),
    ("timeout", {"duration": "1h"}, ("timeout", 9, 3600)),
    ("kick", {}, ("kick", 9)), ("ban", {}, ("ban", 9)), ("untimeout", {}, ("untimeout", 9)),
    ("unban", {}, ("unban", 9)), ("purge", {"channel": 5, "ids": [11, 12]}, ("purge", 5, [11, 12])),
])
def test_each_action_calls_discord_once_after_confirmation(actions, kind, data, call):
    aid = actions.propose(kind, MOD, None if kind == "purge" else MEMBER, "spam", data, now=1000)
    result, gw = confirm(actions, aid)
    assert result["state"] == "done", result
    assert len(gw.calls) == 1 and gw.calls[0][:len(call)] == call
    assert f"#{aid}" in gw.calls[0][-1]                                  # motivo da auditoria do Discord


def test_discord_refusal_is_never_reported_as_done(actions):
    aid = actions.propose("kick", MOD, MEMBER, "spam", {}, now=1000)
    result, _ = confirm(actions, aid, gw=Gateway(fail="O Discord recusou"))
    assert result["state"] == "failed" and "recusou" in result["detail"]


def test_target_promoted_or_gone_between_card_and_click(actions):
    promoted = Gateway(people={9: r.Person(9, "mod", top=10)})
    aid = actions.propose("timeout", MOD, MEMBER, "spam", {"duration": "10m"}, now=1000)
    result, gw = confirm(actions, aid, gw=promoted)
    assert result["state"] == "failed" and gw.calls == []
    aid = actions.propose("kick", MOD, MEMBER, "spam", {}, now=1000)
    result, gw = confirm(actions, aid, gw=Gateway(people={}))
    assert result["state"] == "failed" and "saiu" in result["detail"] and gw.calls == []
    aid = actions.propose("ban", MOD, MEMBER, "spam", {}, now=1000)      # banir quem já saiu vale
    result, gw = confirm(actions, aid, gw=Gateway(people={}))
    assert result["state"] == "done"


def test_unexpected_error_still_closes_the_card_as_failed(actions):
    class Broken(Gateway):
        async def person(self, user_id):
            raise ValueError("boom")
    aid = actions.propose("warn", MOD, MEMBER, "spam", {}, now=1000)
    result, _ = confirm(actions, aid, gw=Broken())
    assert result["state"] == "failed"
