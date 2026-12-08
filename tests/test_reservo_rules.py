import pytest

from bots.comum import store
from bots.reservo import rules as r

ADMIN = r.Person(1, "admin", top=50)
MOD = r.Person(2, "mod", top=40)
MEMBER = r.Person(9, None, top=10)


@pytest.fixture
def actions(tmp_path):
    return r.Actions(store.connect(tmp_path / "r.db"))


def propose(actions, kind="warn", actor=MOD, target=MEMBER, reason="spam", now=1000.0, **data):
    return actions.propose(kind, actor, target, reason, data, now=now)


@pytest.mark.parametrize("target,word", [
    (r.Person(2, "mod", top=40), "você"), (r.Person(3, None, top=10, is_bot=True), "bot"),
    (r.Person(4, "admin", top=45), "moderação"), (r.Person(5, "mod", top=30), "moderação"),
    (r.Person(6, None, top=40), "hierarquia"), (r.Person(7, None, top=1, is_owner=True), "dono"),
])
def test_protected_targets_are_refused(actions, target, word):
    with pytest.raises(r.Denied, match=word):
        propose(actions, target=target)


def test_only_moderation_proposes_and_a_reason_is_required(actions):
    with pytest.raises(r.Denied):
        propose(actions, actor=MEMBER, target=r.Person(8, None, top=1))
    for reason in ("", "   ", "x" * 401):
        with pytest.raises(r.Denied):
            propose(actions, reason=reason)


@pytest.mark.parametrize("kind,mod_may", [("warn", True), ("timeout", True), ("purge", True), ("untimeout", True),
                                          ("kick", False), ("ban", False), ("unban", False)])
def test_who_may_confirm_each_action(actions, kind, mod_may):
    aid = propose(actions, kind=kind)
    if not mod_may:
        with pytest.raises(r.Denied, match="administrador"):
            actions.claim(aid, MOD, now=1001)
        assert actions.get(aid)["state"] == "pending"
        assert actions.claim(aid, ADMIN, now=1002)["kind"] == kind
    else:
        assert actions.claim(aid, MOD, now=1001)["kind"] == kind


def test_a_card_runs_once_and_expires_in_fifteen_minutes(actions):
    first = propose(actions)
    actions.claim(first, MOD, now=1001)
    with pytest.raises(r.NotPending):
        actions.claim(first, ADMIN, now=1002)
    second = propose(actions)
    with pytest.raises(r.NotPending, match="venceu"):
        actions.claim(second, MOD, now=1000 + 901)
    assert actions.get(second)["state"] == "expired"


def test_cancel_blocks_execution_and_members_cannot_cancel(actions):
    aid = propose(actions)
    with pytest.raises(r.Denied):
        actions.cancel(aid, MEMBER, now=1001)
    actions.cancel(aid, MOD, now=1001)
    with pytest.raises(r.NotPending):
        actions.claim(aid, MOD, now=1002)


def test_history_report_and_undo(actions):
    ban = propose(actions, kind="ban", actor=ADMIN)
    actions.claim(ban, ADMIN, now=1001)
    actions.finish(ban, True, "banido", now=1002)
    failed = propose(actions, kind="warn")
    actions.claim(failed, MOD, now=1003)
    actions.finish(failed, False, "DM fechada", now=1004)
    assert [a["state"] for a in actions.history(MEMBER.id)] == ["failed", "done"]
    assert actions.report(since=0) == {"por_tipo": {"ban": 1}, "por_moderador": {ADMIN.id: 1}}
    assert actions.reversal(ban) == ("unban", MEMBER.id)
    with pytest.raises(r.Denied):
        actions.reversal(failed)
