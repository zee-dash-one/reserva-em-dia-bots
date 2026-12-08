import asyncio
import datetime as dt
from types import SimpleNamespace as NS

import pytest

from bots.comum import config, store
from bots.reservo import bot as b
from bots.reservo import rules as r
from tests import fakes

ENV = {"DISCORD_TOKEN": "t", "DISCORD_GUILD_ID": "1", "DATA_DIR": "/tmp", "ADMIN_ROLE_IDS": "10",
       "MOD_ROLE_IDS": "20", "MOD_CHANNEL_ID": "30"}
ADMIN = fakes.member(1, [10], top=50)
MOD = fakes.member(2, [20], top=40)
PLAIN = fakes.member(9, [], top=10)


class Gateway:
    def __init__(self, people=()):
        self.calls, self.people = [], {p.id: p for p in people}

    async def person(self, uid):
        return self.people.get(uid)

    async def kick(self, uid, note):
        self.calls.append(("kick", uid))
        return "Membro expulso."


@pytest.fixture
def setup(tmp_path):
    bot = b.Reservo(config.reservo(ENV), store.connect(tmp_path / "r.db"))
    card = fakes.Channel(30)
    guild = fakes.Guild(1, [card])
    gateway = Gateway([r.Person(9, None, top=10)])
    bot.gateway = lambda g: gateway
    return NS(bot=bot, card=card, guild=guild, gateway=gateway)


def run(coro):
    return asyncio.run(coro)


def test_commands_of_the_prd_are_registered_for_the_guild(setup):
    names = {c.name for c in setup.bot.tree.get_commands(guild=b.discord.Object(id=1))}
    assert names == {"avisar", "silenciar", "limpar", "expulsar", "banir", "desfazer", "historico", "relatorio", "ajuda"}
    assert setup.bot.intents.value == b.discord.Intents(guilds=True).value


def test_a_command_only_posts_a_card_and_changes_nothing(setup):
    i = fakes.interaction(setup.guild, MOD)
    run(setup.bot.propose(i, "kick", PLAIN, "spam", {}))
    assert "Cartão #1" in i.said[0] and setup.gateway.calls == []
    sent = setup.card.sent[0]
    assert sent["embed"].title.startswith("#1 · Expulsar · aguardando")
    assert [c.custom_id for c in sent["view"].children] == ["reservo:ok:1", "reservo:no:1"]
    assert sent["allowed_mentions"].everyone is False


def test_members_and_other_servers_get_nothing(setup):
    for guild, user in ((setup.guild, PLAIN), (fakes.Guild(2, [setup.card]), ADMIN)):
        i = fakes.interaction(guild, user)
        run(setup.bot.propose(i, "kick", PLAIN, "spam", {}))
        assert "só da moderação" in i.said[0]
    assert setup.card.sent == []


def test_the_click_checks_the_right_again(setup):
    run(setup.bot.propose(fakes.interaction(setup.guild, MOD), "kick", PLAIN, "spam", {}))
    for who, expect in ((PLAIN, "só da moderação"), (MOD, "Só administrador")):
        i = fakes.interaction(setup.guild, who)
        run(setup.bot.decide(i, 1, True))
        assert expect in i.said[0] and setup.gateway.calls == []
    i = fakes.interaction(setup.guild, ADMIN)
    run(setup.bot.decide(i, 1, True))
    assert setup.gateway.calls == [("kick", 9)] and "feito" in i.said[0]
    again = fakes.interaction(setup.guild, ADMIN)
    run(setup.bot.decide(again, 1, True))
    assert "já foi decidido" in again.said[0] and len(setup.gateway.calls) == 1


def msg(mid, author, age_days=0, pinned=False):
    when = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=age_days)
    return NS(id=mid, author=NS(id=author), created_at=when, pinned=pinned, jump_url=f"https://d/{mid}")


def test_purge_lists_only_recent_unpinned_messages_of_non_staff(setup):
    history = [msg(100, 9), msg(101, 2), msg(102, 9, pinned=True), msg(103, 9), msg(104, 9, age_days=20)]
    channel = fakes.Channel(40, history=history)
    setup.guild.channels[40] = channel
    setup.gateway.people[2] = r.Person(2, "mod", top=40)
    i = fakes.interaction(setup.guild, MOD)
    run(setup.bot.purge_preview(i, channel, 25, None, "spam"))
    action = setup.bot.actions.get(1)
    assert action["data"]["ids"] == [100, 103] and len(action["data"]["lines"]) == 2


def test_nobody_purges_or_confirms_a_channel_they_cannot_see(setup):
    hidden = fakes.Channel(40, visible=False, history=[msg(100, 9)])
    setup.guild.channels[40] = hidden
    i = fakes.interaction(setup.guild, MOD)
    run(setup.bot.purge_preview(i, hidden, 5, None, "x"))
    assert "não tem acesso" in i.said[0] and setup.card.sent == []
