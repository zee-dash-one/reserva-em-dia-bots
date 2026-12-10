"""PREPO no Discord: dúvidas, boas-vindas, planos e edições. Só responde com o que está na base ou no portal."""

from __future__ import annotations

import asyncio
import datetime as dt
import logging
import re
import time
from typing import Optional

import discord
from discord import app_commands
from discord.ext import tasks

from bots.prepo import faq, portal, temas, watcher

log = logging.getLogger("prepo")
NOBODY = discord.AllowedMentions.none()
RATE, WINDOW = 5, 60                       # respostas a menção por pessoa por minuto
SAFETY = ("O Reserva em Dia não é canal de alerta oficial. Alertas da Defesa Civil: envie seu CEP por SMS para 40199. "
          "Emergência: 199 (Defesa Civil) ou 193 (Bombeiros).")
UNKNOWN = "Essa eu não sei. Veja os assuntos com `/faq` ou pergunte à moderação."
# quando ele não entende, a pessoa não pode ficar sem saída
LIFELINE = ("Se for emergência, aja com segurança e cautela: Bombeiros **193**, SAMU **192**, Defesa Civil **199**. "
            "Se estiver difícil demais, o CVV atende no **188**.")
HOW = ("Marque-me com a pergunta. Não sou uma IA: reconheço palavras, então posso não entender; tente de outro jeito. "
       "Dou dicas e indico o capítulo que aprofunda. Assunto sensível eu respondo no privado. "
       "Em emergência não espere por mim: 193, 192 ou 199.")
MEMBER_PAGES = (("Boletim mensal", "/boletim/"), ("Histórico", "/historico/"), ("Mapa de riscos", "/mapa/"))


def answer_of(topic) -> str:
    return f"**{topic.title}**\n{topic.answer}"[:1900]


def edition_text(edition) -> str:
    try:
        date = dt.date.fromisoformat(edition.date[:10]).strftime("%d/%m/%Y")
    except ValueError:
        date = "sem data"
    titles = "\n".join(f"• {t}" for t in edition.titles)
    return f"**Edição {edition.number}** ({date})\n{titles}\n{edition.link}"[:1900]


def tour(newcomer, guild) -> str:
    """Recepção de quem acabou de entrar: curta, só com o que está no FAQ."""
    def channel(name):
        found = discord.utils.get(getattr(guild, "text_channels", []), name=name)
        return found.mention if found else f"#{name}"

    return (f"Bem-vindo, {newcomer.mention}! Aqui é o Reserva em Dia. Um tour rápido:\n"
            f"• {channel('regras')}: leia primeiro\n"
            f"• {channel('como-funciona')}: o que fazemos\n"
            f"• {channel('noticias-semanais')}: a edição da semana\n"
            f"• {channel('seja-assinante')}: os planos\n"
            "Dúvida? Use `/comecar` ou `/faq`, ou me marque.\n"
            "Não somos canal de alerta oficial: Defesa Civil 199 (CEP por SMS para 40199).")


class Prepo(discord.Client):
    def __init__(self, cfg, db):
        super().__init__(intents=discord.Intents(guilds=True, guild_messages=True), allowed_mentions=NOBODY)
        self.cfg, self.db = cfg, db
        self.base = faq.Base(cfg.faq_path)
        self.guide = temas.Guide(cfg.themes_path)
        self.portal = portal.Portal(cfg.portal_api, cfg.portal_site)
        self.tree = app_commands.CommandTree(self)
        self._asked: dict = {}
        register(self)

    async def setup_hook(self):
        await self.tree.sync(guild=discord.Object(id=self.cfg.guild))
        if self.cfg.editions_channel:
            self.watch_editions.start()

    async def on_ready(self):
        log.info("PREPO no ar")

    def is_member(self, user) -> bool:
        return bool({role.id for role in getattr(user, "roles", [])} & self.cfg.member_roles)

    async def say(self, interaction, text):
        send = interaction.followup.send if interaction.response.is_done() else interaction.response.send_message
        await send(text[:1990], ephemeral=True, allowed_mentions=NOBODY)

    def ajuda_text(self) -> str:
        return ("Eu respondo dúvidas sobre o Reserva em Dia.\n`/comecar`, `/faq`, `/planos`, `/edicao`, "
                "`/conteudo` (membros), `/meunivel`.\n\n" + HOW + "\n\n" + SAFETY)

    def comecar_text(self) -> str:
        return ("Bem-vindo ao Reserva em Dia.\n1. Leia as regras do servidor.\n"
                f"2. Faça o quiz e use a calculadora em {self.cfg.portal_site}\n"
                "3. Tire dúvidas com `/faq` ou me marcando.\n4. Veja os planos com `/planos`.\n\n" + SAFETY)

    def faq_text(self, termo: Optional[str]) -> str:
        if not termo:
            return "Assuntos:\n" + "\n".join(f"• {t.title}" for t in self.base.topics())
        return self.answer(termo)

    def answer(self, question: str) -> str:
        """Sensível, emergência e tema primeiro; depois o FAQ; por fim, o que ele sabe."""
        found = self.guide.answer(question)
        if found:
            return found[1]
        topic = self.base.search(question)
        if topic:
            return answer_of(topic)
        names = self.guide.names()
        tips = f"\nTambém sei dar dicas sobre: {', '.join(names)}." if names else ""
        return f"{UNKNOWN}{tips}\n{LIFELINE}"

    def planos_text(self) -> str:
        topic = self.base.get("Quanto custa a assinatura")
        return f"{answer_of(topic) if topic else 'Os planos estão no portal.'}\n{self.cfg.portal_site}"

    def typed_command(self, line: str) -> str:
        """`@PREPO /faq` digitado como texto. A resposta é pública: o que é pessoal ou de membro fica no menu."""
        name, _, rest = line[1:].partition(" ")
        answers = {"ajuda": self.ajuda_text, "comecar": self.comecar_text, "planos": self.planos_text,
                   "faq": lambda: self.faq_text(rest.strip() or None)}
        known = answers.get(name.lower())
        return known() if known else "Esse comando só funciona pelo menu: digite `/` e escolha na lista."

    async def cmd_ajuda(self, i):
        await self.say(i, self.ajuda_text())

    async def cmd_comecar(self, i):
        await self.say(i, self.comecar_text())

    def suggest_topics(self, typed: str) -> list:
        wanted = typed.strip().lower()
        titles = [t.title for t in self.base.topics() if wanted in t.title.lower()]
        return [app_commands.Choice(name=t[:100], value=t[:100]) for t in titles[:25]]

    async def cmd_faq(self, i, termo: Optional[str]):
        await self.say(i, self.faq_text(termo))

    async def cmd_planos(self, i):
        await self.say(i, self.planos_text())

    async def cmd_edicao(self, i):
        await i.response.defer(ephemeral=True)
        try:
            edition = await asyncio.to_thread(self.portal.latest)
        except portal.PortalDown:
            return await self.say(i, "O portal não respondeu agora. Tente de novo daqui a pouco.")
        await self.say(i, edition_text(edition) if edition else "Ainda não há edição publicada.")

    async def cmd_conteudo(self, i):
        if not self.is_member(i.user):
            return await self.say(i, "Este conteúdo é só para membros ativos. Veja `/planos`.")
        await self.say(i, "Áreas de membro (entre com o seu acesso):\n" +
                       "\n".join(f"• {name}: {self.cfg.portal_site}{path}" for name, path in MEMBER_PAGES))

    async def cmd_meunivel(self, i):
        level = "Membro" if self.is_member(i.user) else "Visitante"
        await self.say(i, f"Seu nível aqui: **{level}**.")

    def _throttled(self, user_id: int) -> bool:
        now = time.monotonic()
        recent = [t for t in self._asked.get(user_id, []) if now - t < WINDOW]
        self._asked[user_id] = recent + ([now] if len(recent) < RATE else [])
        return len(recent) >= RATE

    async def on_message(self, message):
        if message.author.bot or message.guild is None or message.guild.id != self.cfg.guild:
            return
        if getattr(message, "type", None) is discord.MessageType.new_member:
            return await self.welcome(message)
        if self.user not in message.mentions and all(m.id != self.user.id for m in message.mentions):
            return
        question = re.sub(r"<@!?[0-9]+>", " ", message.content or "").strip()
        found = self.guide.answer(question)
        kind = found[0] if found else None
        # pedido de ajuda nunca cai no limite por minuto
        if kind not in ("sensivel", "emergencia") and self._throttled(message.author.id):
            return
        text = self.typed_command(question) if question.startswith("/") else self.answer(question)
        if kind == "sensivel":
            try:                                      # no privado, para não expor a pessoa no canal
                await message.author.send(found[1][:1990], allowed_mentions=NOBODY)
                text = "Te respondi no privado."
            except discord.HTTPException:
                text = found[1]
        try:
            await message.reply(text[:1990], mention_author=False, allowed_mentions=NOBODY)
        except discord.HTTPException:
            log.warning("sem permissão para responder no canal")

    async def welcome(self, message):
        # responde ao aviso de entrada do próprio Discord: não precisa da permissão de ler a lista de membros
        try:
            await message.channel.send(tour(message.author, message.guild),
                                       allowed_mentions=discord.AllowedMentions(users=[message.author],
                                                                                everyone=False, roles=False))
        except discord.HTTPException:
            log.warning("sem permissão para dar as boas-vindas no canal")

    async def post_edition(self, edition):
        channel = self.get_channel(self.cfg.editions_channel)
        if channel is None:
            raise RuntimeError("canal de edições não encontrado")
        await channel.send("Saiu edição nova.\n" + edition_text(edition), allowed_mentions=NOBODY)

    @tasks.loop(minutes=15)
    async def watch_editions(self):
        try:
            await watcher.announce(self.db, self.portal, self.post_edition)
        except portal.PortalDown:
            log.warning("portal indisponível; tento de novo depois")
        except Exception:  # noqa: BLE001 - o vigia nunca para
            log.exception("falha ao anunciar edição")

    @watch_editions.before_loop
    async def _ready(self):
        await self.wait_until_ready()


def register(bot: Prepo) -> None:
    guild = discord.Object(id=bot.cfg.guild)

    def simple(name, description, handler):
        async def run(interaction: discord.Interaction):
            await handler(interaction)
        bot.tree.add_command(app_commands.Command(name=name, description=description, callback=run), guild=guild)

    simple("ajuda", "O que o PREPO faz", bot.cmd_ajuda)
    simple("comecar", "Roteiro para quem acabou de chegar", bot.cmd_comecar)
    simple("planos", "Planos e preços", bot.cmd_planos)
    simple("edicao", "Última edição publicada no portal", bot.cmd_edicao)
    simple("conteudo", "Conteúdo de membro", bot.cmd_conteudo)
    simple("meunivel", "Seu nível de acesso", bot.cmd_meunivel)

    @bot.tree.command(name="faq", description="Perguntas frequentes", guild=guild)
    async def faq_command(i: discord.Interaction, termo: Optional[str] = None):
        await bot.cmd_faq(i, termo)

    @faq_command.autocomplete("termo")
    async def faq_subjects(i: discord.Interaction, typed: str):
        return bot.suggest_topics(typed)

    @bot.tree.error
    async def failed(i: discord.Interaction, error: app_commands.AppCommandError):
        log.error("erro em comando: %s", type(error).__name__)
        await bot.say(i, "Algo falhou aqui. Tente de novo.")
