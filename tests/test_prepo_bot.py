import asyncio
from types import SimpleNamespace as NS

import pytest

from bots.comum import config, store
from bots.prepo import bot as b
from bots.prepo import portal
from tests import fakes

ENV = {"DISCORD_TOKEN": "t", "DISCORD_GUILD_ID": "1", "DATA_DIR": "/tmp", "MEMBER_ROLE_IDS": "50,51",
       "EDITIONS_CHANNEL_ID": "60"}
VISITOR = fakes.member(7)
MEMBER = fakes.member(8, [51])


@pytest.fixture
def setup(tmp_path):
    bot = b.Prepo(config.prepo(ENV), store.connect(tmp_path / "p.db"))
    channel = fakes.Channel(60)
    return NS(bot=bot, guild=fakes.Guild(1, [channel]), channel=channel)


def run(coro):
    return asyncio.run(coro)


def ask(setup, name, user=VISITOR, *args):
    i = fakes.interaction(setup.guild, user)
    run(getattr(setup.bot, name)(i, *args))
    return i.said[0]


def test_commands_and_intents_of_the_prd(setup):
    names = {c.name for c in setup.bot.tree.get_commands(guild=b.discord.Object(id=1))}
    assert names == {"ajuda", "comecar", "faq", "planos", "edicao", "conteudo", "meunivel"}
    intents = setup.bot.intents
    assert intents.guild_messages and not intents.message_content and not intents.members and not intents.presences


def test_help_and_start_say_it_is_not_an_alert_channel(setup):
    for name in ("cmd_ajuda", "cmd_comecar"):
        assert "40199" in ask(setup, name)


def test_faq_lists_subjects_answers_and_admits_ignorance(setup):
    assert "Quem é membro" in ask(setup, "cmd_faq", VISITOR, None)
    assert "R$ 14,90" in ask(setup, "cmd_faq", VISITOR, "assinatura")
    assert "não sei" in ask(setup, "cmd_faq", VISITOR, "capital da frança").lower()
    assert "R$ 247" in ask(setup, "cmd_planos")


def test_member_content_is_only_for_members(setup):
    assert "só para membros" in ask(setup, "cmd_conteudo") and "/boletim" not in ask(setup, "cmd_conteudo")
    assert "/boletim/" in ask(setup, "cmd_conteudo", MEMBER)
    assert "Visitante" in ask(setup, "cmd_meunivel") and "Membro" in ask(setup, "cmd_meunivel", MEMBER)


def test_edition_says_when_there_is_none_or_the_portal_is_down(setup):
    setup.bot.portal = NS(latest=lambda: None)
    assert "Ainda não há edição" in ask(setup, "cmd_edicao")
    def down():
        raise portal.PortalDown("x")
    setup.bot.portal = NS(latest=down)
    assert "não respondeu" in ask(setup, "cmd_edicao")
    setup.bot.portal = NS(latest=lambda: portal.Edition(2, "2026-12-05", ["Manchete"], "https://s/edicao/2"))
    text = ask(setup, "cmd_edicao")
    assert "Edição 2" in text and "05/12/2026" in text and "Manchete" in text and "https://s/edicao/2" in text


def message(setup, content, author=VISITOR, mentions_bot=True, guild=None):
    replies = []
    async def reply(text, **kw):
        replies.append((text, kw))
    me = NS(id=555)
    setup.bot._connection.user = me
    msg = NS(guild=guild or setup.guild, author=author, content=content, mentions=[me] if mentions_bot else [], reply=reply)
    run(setup.bot.on_message(msg))
    return replies


def test_mention_answers_and_never_pings(setup):
    replies = message(setup, "<@555> quanto custa assinar?")
    assert "R$ 149" in replies[0][0] and replies[0][1]["mention_author"] is False
    assert "não sei" in message(setup, "<@555> qual o sentido da vida?")[0][0].lower()


def test_silent_without_a_direct_mention_for_bots_and_other_servers(setup):
    assert message(setup, "quanto custa?", mentions_bot=False) == []
    assert message(setup, "<@555> planos", author=fakes.member(3, bot=True)) == []
    assert message(setup, "<@555> planos", guild=fakes.Guild(2, [])) == []


def test_one_person_cannot_make_the_bot_flood_the_channel(setup):
    answers = [bool(message(setup, "<@555> planos")) for _ in range(8)]
    assert answers.count(True) == 5
    assert message(setup, "<@555> planos", author=MEMBER)


def test_announcement_goes_to_the_editions_channel_without_pings(setup):
    setup.bot.get_channel = lambda cid: setup.channel if cid == 60 else None
    run(setup.bot.post_edition(portal.Edition(1, "2026-12-08", ["A @everyone"], "https://s/edicao/1")))
    sent = setup.channel.sent[0]
    assert "Edição 1" in sent["content"] and sent["allowed_mentions"].everyone is False


def test_startup_syncs_commands_and_starts_the_edition_watcher(setup, monkeypatch):
    synced, looks = [], []

    async def sync(**kw):
        synced.append(kw["guild"].id)

    async def announce(db, portal_client, send):
        looks.append(send)

    async def ready():
        return None

    monkeypatch.setattr(b.watcher, "announce", announce)
    setup.bot.tree.sync = sync
    setup.bot.wait_until_ready = ready

    async def go():
        await setup.bot.setup_hook()
        assert setup.bot.watch_editions.is_running()
        for _ in range(5):
            await asyncio.sleep(0)
        setup.bot.watch_editions.cancel()

    run(go())
    assert synced == [1] and looks == [setup.bot.post_edition]
