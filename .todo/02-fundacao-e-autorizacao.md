# 02 — Fundação, configuração e autorização

**Status:** pendente (depende: 01)

**Objetivo:** deixar o esqueleto Python do bot de gestão com configuração por ambiente/allowlists e autorização fail-closed, antes de qualquer comando ou LLM.

**Leia antes:** `AGENTS.md`, `.todo/README.md`, `.docs/README.md`, `.docs/regras.md`, `.docs/arquitetura.md`, `.docs/design.md`.

**Pré-requisitos:** tarefa 01 concluída. Nenhum token necessário para os testes; o bot não deve ser conectado ao Discord nesta tarefa.

**Passos:**

1. Crie `requirements.txt` com `discord.py>=2.4` e `pytest>=8`; `pyproject.toml` opcional apenas se trouxer algo concreto (não duplique configuração).
2. Crie `.gitignore` cobrindo `.env`, `*.local`, `__pycache__/`, `.pytest_cache/`, `*.db`, `*.sqlite3`, `*.log`, `.venv/`.
3. Crie `.env.example` **sem valores reais**, somente as chaves: `DISCORD_BOT_TOKEN`, `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `OPENROUTER_BASE_URL` (opcional), `DAILY_CALL_LIMIT`, `DAILY_TOKEN_LIMIT` (opcional), `LLM_TIMEOUT_SECONDS`, `CACHE_TTL_SECONDS`, `AUDIT_LOG_PATH`, `GUILD_ID`, `ALLOWED_CHANNEL_IDS`, `ADMIN_USER_IDS`, `ADMIN_ROLE_IDS`, `SUMMARY_CHANNEL_IDS`. Documente em comentário que listas são separadas por vírgula e que nenhuma pode ficar vazia na subida.
4. Crie `bots/gestao/config.py`: lê `.env` (via `python-dotenv` ou `os.environ`), converte listas de IDs para `set[int]`, valida na inicialização e **aborta** se `ADMIN_USER_IDS`, `ADMIN_ROLE_IDS` e `ALLOWED_CHANNEL_IDS` estiverem vazias ou se token/chave ausentes. Nunca imprime valores.
5. Crie `bots/gestao/auth.py` com decorator `admin_only`: exige `(interaction.user.id in ADMIN_USER_IDS ou interseção com ADMIN_ROLE_IDS)` **e** `interaction.channel_id in ALLOWED_CHANNEL_IDS`. Nega com `interaction.response.send_message(..., ephemeral=True)` genérico e registra tentativa no audit (sem conteúdo da mensagem).
6. Crie `bots/gestao/app.py` com `discord.ApplicationCommandIngest`/`commands.Bot` usando `Intents(guilds=True, guild_messages=False, message_content=False, members=False, presences=False)` e um handler de startup que valida a config. Nenhum comando registrado ainda. Nenhum `connect()` automático em import.
7. Crie `tests/conftest.py` com fakes de `Interaction` e `Member` e `tests/test_auth.py` cobrindo: admin em canal permitido passa; admin fora do canal nega; não-admin com cargo autorizado passa; não-admin sem cargo nega; allowlist vazia aborta na subida. Sem rede, sem token.
8. Rode `python3 -m pytest -q`; registre o resultado no arquivo da tarefa.

**Aceite:** `pytest` verde; `grep -R` por `DISCORD_BOT_TOKEN` / `OPENROUTER_API_KEY` fora de `.env.example` e do código de leitura não encontra valor algum; `app.py` não conecta ao Discord ao ser importado.

**Depois:** marque `Status: concluída em AAAA-MM-DD`, registre o resultado aqui, tire a linha da tarefa 02 do `.todo/README.md`, mova este arquivo para `.todo/.done/` e corrija o link.

---
<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. Segurança primeiro: fail-closed e sem segredo no repo.
