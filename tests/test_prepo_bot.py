import asyncio
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from bots.comum import config, store
from bots.prepo import bot as b
from bots.prepo import portal, temas
from tests import fakes

ENV = {"DISCORD_TOKEN": "t", "DISCORD_GUILD_ID": "1", "DATA_DIR": "/tmp", "MEMBER_ROLE_IDS": "50,51",
       "EDITIONS_CHANNEL_ID": "60"}
THEMES = Path(__file__).resolve().parents[2] / "custo-zero/produtos/reserva-em-dia/produto/prepo/temas.md"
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


def joined(setup, *, bot=False, guild=None, kind=None):
    """A mensagem de sistema "Fulano entrou", como o Discord a entrega."""
    channel = setup.channel
    setup.guild.text_channels = [NS(name="regras", mention="<#2>"), NS(name="como-funciona", mention="<#3>")]
    author = NS(id=77, bot=bot, mention="<@77>")
    return NS(type=kind or b.discord.MessageType.new_member, author=author, guild=guild or setup.guild,
              channel=channel, mentions=[], content="")


def test_newcomer_gets_a_short_tour_that_pings_only_them(setup):
    run(setup.bot.on_message(joined(setup)))
    (sent,) = setup.channel.sent
    text = sent["content"]
    assert text.startswith("Bem-vindo, <@77>") and "<#2>" in text and "<#3>" in text
    assert "#seja-assinante" in text            # canal que não achou vira texto, sem quebrar
    assert "40199" in text and "/comecar" in text and len(text) < 700
    assert sent["allowed_mentions"].users and not sent["allowed_mentions"].everyone


def test_no_tour_for_bots_or_other_servers(setup):
    run(setup.bot.on_message(joined(setup, bot=True)))
    run(setup.bot.on_message(joined(setup, guild=fakes.Guild(2, []))))
    assert setup.channel.sent == []


def typed(setup, text):
    """`@PREPO /algo` digitado como mensagem: o Discord não trata como comando de barra."""
    said = []

    async def reply(content, **kw):
        said.append(content)

    me = NS(id=999)
    setup.bot._connection.user = me
    message = NS(type=b.discord.MessageType.default, author=NS(id=len(text) + 100, bot=False), guild=setup.guild,
                 channel=setup.channel, mentions=[me], content=f"<@999> {text}", reply=reply)
    run(setup.bot.on_message(message))
    return said[0]


def test_slash_commands_typed_after_a_mention_still_answer(setup):
    assert "/comecar" in typed(setup, "/ajuda") and "40199" in typed(setup, " /comecar")
    assert typed(setup, "/faq").startswith("Assuntos:")
    assert "portal" in typed(setup, "/planos").lower() or "http" in typed(setup, "/planos")
    assert "menu" in typed(setup, "/conteudo")          # conteúdo de membro nunca sai em resposta pública


def test_faq_term_suggests_the_subjects(setup):
    cmd = setup.bot.tree.get_command("faq", guild=b.discord.Object(id=1))
    assert cmd._params["termo"].autocomplete
    every = [c.value for c in setup.bot.suggest_topics("")]
    assert "Quanto custa a assinatura" in every and len(every) <= 25
    assert [c.value for c in setup.bot.suggest_topics("CUSTA")] == ["Quanto custa a assinatura"]


def said_to(setup, text, *, dm_open=True, uid=500):
    """Menção ao PREPO: devolve (respostas no canal, mensagens diretas)."""
    public, private = [], []

    async def reply(content, **kw):
        public.append(content)

    async def send(content, **kw):
        if not dm_open:
            raise b.discord.HTTPException(NS(status=403, reason="Forbidden"), "dm fechada")
        private.append(content)

    me = NS(id=999)
    setup.bot._connection.user = me
    message = NS(type=b.discord.MessageType.default, author=NS(id=uid, bot=False, send=send), guild=setup.guild,
                 channel=setup.channel, mentions=[me], content=f"<@999> {text}", reply=reply)
    run(setup.bot.on_message(message))
    return public, private


def with_themes(setup):
    if not THEMES.exists():
        pytest.skip("custo-zero não está ao lado deste repositório")
    setup.bot.guide = temas.Guide(THEMES)


def test_a_themed_question_gets_tip_and_chapter_in_the_channel(setup):
    with_themes(setup)
    public, private = said_to(setup, "o que faço se alagar minha rua?")
    assert "capítulos 5" in public[0] and private == []


def test_sensitive_goes_by_direct_message_without_exposing_the_person(setup):
    with_themes(setup)
    public, private = said_to(setup, "não aguento mais")
    assert "188" in private[0] and public == ["Te respondi no privado."]


def test_sensitive_answers_in_the_channel_when_dm_is_closed(setup):
    with_themes(setup)
    public, _ = said_to(setup, "penso em suicídio", dm_open=False)
    assert "188" in public[0]


def test_help_is_never_dropped_by_the_rate_limit(setup):
    with_themes(setup)
    for _ in range(b.RATE + 1):
        said_to(setup, "bom dia")
    public, _ = said_to(setup, "a água está entrando em casa")
    assert "193" in public[0]


def test_unknown_lists_the_themes_and_faq_command_uses_them(setup):
    with_themes(setup)
    public, _ = said_to(setup, "qual a capital da França?", uid=501)
    assert "Alagamento" in public[0] and "Golpe" in public[0]
    assert "capítulo 9" in setup.bot.faq_text("fiquei sem luz")
