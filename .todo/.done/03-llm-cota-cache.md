# 03 — Cliente OpenRouter, cota e cache

**Status:** pendente (depende: 02)

**Objetivo:** criar o único caminho de chamada à LLM, com modelo por variável de ambiente, limites diários, timeout, cache e registro de uso — sem nome de modelo fixo no código e sem múltiplas chaves.

**Leia antes:** `AGENTS.md`, `.todo/README.md`, `.docs/README.md`, `.docs/regras.md`, `.docs/arquitetura.md`, `.docs/design.md`.

**Pré-requisitos:** tarefa 02 concluída. Não é preciso chave real: use um stub HTTP nos testes. Nenhuma chamada externa nesta tarefa.

**Passos:**

1. Crie `bots/gestao/llm.py`: `chat(messages, *, purpose)` usando `urllib.request` ou `httpx` contra `OPENROUTER_BASE_URL` (padrão `https://openrouter.ai/api/v1`), `Authorization: Bearer <OPENROUTER_API_KEY>` lido do ambiente, `model=os.environ["OPENROUTER_MODEL"]`, `timeout=LLM_TIMEOUT_SECONDS`. Uma tentativa em erro transitório; **nenhum** fallback de conta/chave alternativa.
2. Crie `bots/gestao/quota.py`: SQLite com tabela de uso por dia (`data`, `chamadas`, `tokens_in`, `tokens_out`, `custo`) e verificação **antes** de cada chamada. Se `chamadas >= DAILY_CALL_LIMIT` ou `tokens >= DAILY_TOKEN_LIMIT`, levante `QuotaExhausted` e não chame a API. Registre `usage.prompt_tokens`, `usage.completion_tokens` e `usage.cost` quando a API fornecer; se não fornecer, registre `None` e nunca invente valor.
3. Crie cache em memória com TTL (`CACHE_TTL_SECONDS`) indexado por hash dos messages + modelo; nunca guarde conteúdo de mensagem de membro, token ou configuração privada no cache.
4. Garanta que `QuotaExhausted` vire uma mensagem determinística ao administrador ("limite diário atingido"), sem nova tentativa de chamada.
5. Crie `tests/test_llm.py` com stub de resposta: modelo sai do env (trocar env troca o modelo enviado), timeout é aplicado, `usage` é contado, cota esgotada **não** dispara HTTP, cache evita segunda chamada, erro 429 não gera retry com outra chave.
6. Rode `python3 -m pytest -q` e registre.

**Aceite:** `pytest` verde; nenhuma string de modelo gratuito fixada no código; nenhum valor de chave em log ou arquivo; teste de cota prova zero chamadas HTTP após o limite.

**Depois:** marque `Status: concluída em AAAA-MM-DD`, registre o resultado aqui, tire a linha da tarefa 03 do `.todo/README.md`, mova este arquivo para `.todo/.done/` e corrija o link.

---
<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. Cota é limite, não obstáculo: para, não contorna.
