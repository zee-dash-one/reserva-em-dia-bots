"""RESERVO no Discord: comandos, cartão de confirmação e execução. As regras estão em rules.py e service.py."""

from __future__ import annotations

import datetime as dt
import logging
import re
import time
from typing import Optional

import discord
from discord import app_commands

from bots.comum import rights, store
from bots.reservo import rules as r
from bots.reservo import service

log = logging.getLogger("reservo")
NOBODY = discord.AllowedMentions.none()
PURGE_MAX = 25
PURGE_SCAN = 200
BULK_AGE = dt.timedelta(days=14) - dt.timedelta(minutes=30)    # o Discord não apaga em lote o que é mais antigo
STATES = {"pending": "aguardando", "executing": "executando", "done": "feito", "failed": "falhou",
          "cancelled": "cancelado", "expired": "vencido"}


def person_of(cfg, guild, user) -> r.Person:
    """`user` pode ser Member ou User (quem já saiu do servidor não tem cargos)."""
    owner = user.id == guild.owner_id
    roles = [role.id for role in getattr(user, "roles", [])]
    top = getattr(getattr(user, "top_role", None), "position", 0)
    return r.Person(user.id, rights.level(roles, is_owner=owner, admin_roles=cfg.admin_roles, mod_roles=cfg.mod_roles),
                    top, is_bot=user.bot, is_owner=owner)


def card_embed(action: dict) -> discord.Embed:
    state = action["state"]
    color = {"done": discord.Color.green(), "failed": discord.Color.red(),
             "pending": discord.Color.gold()}.get(state, discord.Color.light_grey())
    embed = discord.Embed(title=f"#{action['id']} · {r.LABELS[action['kind']]} · {STATES[state]}", color=color)
    if action["kind"] != "purge":
        embed.add_field(name="Alvo", value=f"<@{action['target']}>")
    else:
        embed.add_field(name="Canal", value=f"<#{action['data']['channel']}>")
    if action["kind"] == "timeout":
        embed.add_field(name="Duração", value=action["data"]["duration"])
    embed.add_field(name="Proposto por", value=f"<@{action['proposer']}>")
    embed.add_field(name="Motivo", value=action["reason"], inline=False)
    if action["kind"] == "purge":
        embed.description = "\n".join(action["data"]["lines"])[:4000]
    if state == "pending":
        who = "só administrador" if r.CONFIRMERS[action["kind"]] == r.ADMIN else "moderação ou administração"
        embed.add_field(name="Quem confirma", value=f"{who} · vence <t:{int(action['expires'])}:R>", inline=False)
    else:
        if action["decider"]:
            embed.add_field(name="Decidido por", value=f"<@{action['decider']}>")
        if action["detail"]:
            embed.add_field(name="Resultado", value=action["detail"], inline=False)
    return embed


class Decision(discord.ui.DynamicItem[discord.ui.Button], template=r"reservo:(?P<verb>ok|no):(?P<id>[0-9]+)"):
    """Botão que sobrevive a reinícios: o estado está no custom_id e no banco."""

    def __init__(self, verb: str, action_id: int):
        label, style = (("Confirmar", discord.ButtonStyle.danger) if verb == "ok"
                        else ("Cancelar", discord.ButtonStyle.secondary))
        super().__init__(discord.ui.Button(label=label, style=style, custom_id=f"reservo:{verb}:{action_id}"))
        self.verb, self.action_id = verb, action_id

    @classmethod
    async def from_custom_id(cls, interaction, item, match: re.Match):
        return cls(match["verb"], int(match["id"]))

    async def callback(self, interaction: discord.Interaction):
        await interaction.client.decide(interaction, self.action_id, self.verb == "ok")


def buttons(action_id: int) -> discord.ui.View:
    view = discord.ui.View(timeout=None)
    view.add_item(Decision("ok", action_id))
    view.add_item(Decision("no", action_id))
    return view


class DiscordGateway:
    def __init__(self, cfg, guild: discord.Guild):
        self.cfg, self.guild = cfg, guild

    async def _call(self, coro):
        try:
            return await coro
        except discord.Forbidden:
            raise service.GatewayError("O Discord recusou: falta permissão ou o cargo do bot está abaixo do alvo.") from None
        except discord.NotFound:
            raise service.GatewayError("O Discord não encontrou o alvo (já saiu ou já foi feito).") from None
        except discord.HTTPException as exc:
            raise service.GatewayError(f"O Discord falhou (HTTP {exc.status}).") from None

    async def _member(self, user_id: int):
        return await self._call(self.guild.fetch_member(user_id))

    async def person(self, user_id: int) -> Optional[r.Person]:
        try:
            member = await self.guild.fetch_member(user_id)
        except discord.NotFound:
            return None
        except discord.HTTPException as exc:
            raise service.GatewayError(f"Não deu para conferir o membro (HTTP {exc.status}).") from None
        return person_of(self.cfg, self.guild, member)

    async def warn(self, user_id, reason, note):
        member = await self._member(user_id)
        try:
            await member.send(f"Aviso da moderação de {self.guild.name}: {reason}", allowed_mentions=NOBODY)
        except discord.HTTPException:
            return "Aviso registrado. O membro não recebe mensagem direta."
        return "Aviso registrado e enviado por mensagem direta."

    async def timeout(self, user_id, seconds, note):
        member = await self._member(user_id)
        await self._call(member.timeout(dt.timedelta(seconds=seconds), reason=note))
        return "Membro silenciado."

    async def untimeout(self, user_id, note):
        member = await self._member(user_id)
        await self._call(member.timeout(None, reason=note))
        return "Silêncio retirado."

    async def kick(self, user_id, note):
        await self._call(self.guild.kick(discord.Object(id=user_id), reason=note))
        return "Membro expulso."

    async def ban(self, user_id, note):
        await self._call(self.guild.ban(discord.Object(id=user_id), reason=note, delete_message_seconds=0))
        return "Membro banido."

    async def unban(self, user_id, note):
        await self._call(self.guild.unban(discord.Object(id=user_id), reason=note))
        return "Ban retirado."

    async def purge(self, channel_id, ids, note):
        channel = self.guild.get_channel_or_thread(channel_id)
        if channel is None:
            raise service.GatewayError("O canal não existe mais.")
        await self._call(channel.delete_messages([discord.Object(id=i) for i in ids], reason=note))
        return f"{len(ids)} mensagem(ns) apagada(s)."


class Reservo(discord.Client):
    def __init__(self, cfg, db):
        super().__init__(intents=discord.Intents(guilds=True), allowed_mentions=NOBODY)
        self.cfg, self.db, self.actions = cfg, db, r.Actions(db)
        self.tree = app_commands.CommandTree(self)
        register(self)

    async def setup_hook(self):
        self.add_dynamic_items(Decision)
        await self.tree.sync(guild=discord.Object(id=self.cfg.guild))

    async def on_ready(self):
        log.info("RESERVO no ar")

    def gateway(self, guild):
        return DiscordGateway(self.cfg, guild)

    async def say(self, interaction, text, **kw):
        send = interaction.followup.send if interaction.response.is_done() else interaction.response.send_message
        await send(text, ephemeral=True, allowed_mentions=NOBODY, **kw)

    def actor(self, interaction) -> Optional[r.Person]:
        if interaction.guild is None or interaction.guild.id != self.cfg.guild:
            return None
        return person_of(self.cfg, interaction.guild, interaction.user)

    async def staff(self, interaction, event) -> Optional[r.Person]:
        actor = self.actor(interaction)
        if actor is None or actor.level is None:
            store.audit(self.db, now=time.time(), actor=interaction.user.id, event=event, result="negado")
            await self.say(interaction, "Este comando é só da moderação.")
            return None
        return actor

    async def propose(self, interaction, kind, target_user, reason, data):
        actor = await self.staff(interaction, "propose:" + kind)
        if actor is None:
            return
        channel = interaction.guild.get_channel(self.cfg.mod_channel)
        if channel is None:
            return await self.say(interaction, "O canal da moderação não foi encontrado. Confira a configuração.")
        target = None if target_user is None else person_of(self.cfg, interaction.guild, target_user)
        try:
            action_id = self.actions.propose(kind, actor, target, reason, data, now=time.time())
        except r.Denied as exc:
            return await self.say(interaction, str(exc))
        try:
            await channel.send(embed=card_embed(self.actions.get(action_id)), view=buttons(action_id),
                               allowed_mentions=NOBODY)
        except discord.HTTPException:
            self.actions.cancel(action_id, actor, now=time.time())
            return await self.say(interaction, "Não consegui postar o cartão no canal da moderação.")
        await self.say(interaction, f"Cartão #{action_id} enviado para <#{self.cfg.mod_channel}>. Nada muda antes da confirmação.")

    def _may_see(self, interaction, channel_id) -> bool:
        channel = interaction.guild.get_channel_or_thread(channel_id)
        return channel is not None and channel.permissions_for(interaction.user).view_channel

    async def decide(self, interaction, action_id: int, confirmed: bool):
        actor = await self.staff(interaction, "decide")
        if actor is None:
            return
        action = self.actions.get(action_id)
        if action and action["kind"] == "purge" and not self._may_see(interaction, action["data"]["channel"]):
            return await self.say(interaction, "Você não tem acesso ao canal destas mensagens.")
        await interaction.response.defer(ephemeral=True)
        try:
            if confirmed:
                await service.confirm(self.actions, action_id, actor, self.gateway(interaction.guild), now=time.time())
            else:
                self.actions.cancel(action_id, actor, now=time.time())
        except r.Denied as exc:
            return await self.say(interaction, str(exc))
        except r.NotPending as exc:
            await self._repaint(interaction, action_id)
            return await self.say(interaction, str(exc))
        await self._repaint(interaction, action_id)
        done = self.actions.get(action_id)
        await self.say(interaction, f"#{action_id}: {STATES[done['state']]}. {done['detail'] or ''}".strip())

    async def _repaint(self, interaction, action_id):
        action = self.actions.get(action_id)
        if action is None or interaction.message is None:
            return
        try:
            await interaction.message.edit(embed=card_embed(action),
                                           view=buttons(action_id) if action["state"] == "pending" else None)
        except discord.HTTPException:
            log.warning("não consegui atualizar o cartão %s", action_id)

    async def purge_preview(self, interaction, channel, quantity: int, member, reason: str):
        actor = await self.staff(interaction, "propose:purge")
        if actor is None:
            return
        if not channel.permissions_for(interaction.user).view_channel:
            return await self.say(interaction, "Você não tem acesso a esse canal.")
        await interaction.response.defer(ephemeral=True)
        gateway = self.gateway(interaction.guild)
        limit, protected, chosen = dt.datetime.now(dt.timezone.utc) - BULK_AGE, {}, []
        try:
            async for message in channel.history(limit=PURGE_SCAN):
                if len(chosen) >= quantity or message.created_at < limit:
                    break
                if message.pinned or (member is not None and message.author.id != member.id):
                    continue
                author = message.author.id
                if author not in protected:
                    person = await gateway.person(author)
                    protected[author] = bool(person and (person.level or person.is_owner))
                if not protected[author]:
                    chosen.append(message)
        except (discord.HTTPException, service.GatewayError):
            return await self.say(interaction, "Não consegui ler as mensagens desse canal. Confira a permissão do bot.")
        if not chosen:
            return await self.say(interaction, "Nenhuma mensagem para apagar (recentes, não fixadas e fora da moderação).")
        lines = [f"<@{m.author.id}> <t:{int(m.created_at.timestamp())}:t> {m.jump_url}" for m in chosen]
        await self.propose(interaction, "purge", None, reason,
                           {"channel": channel.id, "ids": [m.id for m in chosen], "lines": lines})


# sugestões do campo `motivo`; o texto livre continua valendo
REASONS = ("spam", "propaganda sem autorização", "ofensa ou desrespeito", "assunto fora do tema",
           "golpe ou link suspeito", "desinformação", "engano")


def suggest_reasons(typed: str) -> list:
    wanted = typed.strip().lower()
    return [app_commands.Choice(name=x, value=x) for x in REASONS if wanted in x]


async def reason_autocomplete(i: discord.Interaction, typed: str):
    return suggest_reasons(typed)


def register(bot: Reservo) -> None:
    guild = discord.Object(id=bot.cfg.guild)
    command = lambda name, description: bot.tree.command(name=name, description=description, guild=guild)

    @command("avisar", "Registra um aviso e envia ao membro")
    async def avisar(i: discord.Interaction, membro: discord.Member, motivo: str):
        await bot.propose(i, "warn", membro, motivo, {})

    @command("silenciar", "Impede o membro de falar por um período")
    @app_commands.choices(duracao=[app_commands.Choice(name=k, value=k) for k in r.DURATIONS])
    async def silenciar(i: discord.Interaction, membro: discord.Member, duracao: app_commands.Choice[str], motivo: str):
        await bot.propose(i, "timeout", membro, motivo, {"duration": duracao.value})

    @command("limpar", "Lista mensagens recentes e apaga as listadas após confirmação")
    async def limpar(i: discord.Interaction, canal: discord.TextChannel, quantidade: app_commands.Range[int, 1, PURGE_MAX],
                     motivo: str, membro: Optional[discord.Member] = None):
        await bot.purge_preview(i, canal, quantidade, membro, motivo)

    @command("expulsar", "Remove o membro do servidor (confirmação de administrador)")
    async def expulsar(i: discord.Interaction, membro: discord.Member, motivo: str):
        await bot.propose(i, "kick", membro, motivo, {})

    @command("banir", "Bane a pessoa (confirmação de administrador)")
    async def banir(i: discord.Interaction, usuario: discord.User, motivo: str):
        await bot.propose(i, "ban", usuario, motivo, {})

    @command("desfazer", "Retira o silêncio ou o ban de uma ação registrada")
    async def desfazer(i: discord.Interaction, id: int, motivo: str):
        actor = await bot.staff(i, "propose:undo")
        if actor is None:
            return
        try:
            kind, target = bot.actions.reversal(id)
        except r.Denied as exc:
            return await bot.say(i, str(exc))
        try:
            user = await i.client.fetch_user(target)
        except discord.HTTPException:
            return await bot.say(i, "Não encontrei a pessoa no Discord.")
        member = i.guild.get_member(target)
        await bot.propose(i, kind, member or user, motivo, {"undoes": id})

    @command("historico", "Avisos e ações sobre uma pessoa")
    async def historico(i: discord.Interaction, usuario: discord.User):
        if await bot.staff(i, "historico") is None:
            return
        rows = bot.actions.history(usuario.id)
        text = "\n".join(f"#{a['id']} <t:{int(a['created'])}:d> {r.LABELS[a['kind']]} · {STATES[a['state']]} · "
                         f"{a['reason'][:80]}" for a in rows) or "Nada registrado."
        await bot.say(i, f"Histórico de <@{usuario.id}>\n{text}"[:1990])

    @command("relatorio", "Contagem de ações executadas")
    @app_commands.choices(periodo=[app_commands.Choice(name=n, value=v) for n, v in (("hoje", 1), ("7 dias", 7), ("30 dias", 30))])
    async def relatorio(i: discord.Interaction, periodo: app_commands.Choice[int]):
        if await bot.staff(i, "relatorio") is None:
            return
        data = bot.actions.report(since=time.time() - periodo.value * 86400)
        kinds = "\n".join(f"{r.LABELS[k]}: {n}" for k, n in sorted(data["por_tipo"].items())) or "Nenhuma ação."
        mods = "\n".join(f"<@{m}>: {n}" for m, n in sorted(data["por_moderador"].items(), key=lambda x: -x[1]))
        await bot.say(i, f"Últimas ações ({periodo.name})\n{kinds}\n\n{mods}".strip()[:1990])

    for cmd in (avisar, silenciar, limpar, expulsar, banir, desfazer):
        cmd.autocomplete("motivo")(reason_autocomplete)

    @command("ajuda", "Comandos do RESERVO e quem confirma o quê")
    async def ajuda(i: discord.Interaction):
        await bot.say(i, "RESERVO, moderação com confirmação.\n"
                         "/avisar, /silenciar, /limpar, /desfazer (silêncio): moderação ou administração confirma.\n"
                         "/expulsar, /banir, /desfazer (ban): só administrador confirma.\n"
                         "/historico e /relatorio consultam. Cartões vencem em 15 minutos.")

    @bot.tree.error
    async def failed(i: discord.Interaction, error: app_commands.AppCommandError):
        log.error("erro em comando: %s", type(error).__name__)
        await bot.say(i, "Algo falhou aqui. Nada foi executado.")
