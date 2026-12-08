# 01 — Estrutura de agentes

**Status:** pendente (depende: nenhuma)

**Objetivo:** criar `AGENTS.md` e o `.docs/` deste projeto a partir das decisões já aprovadas, sem inventar regras novas. O `.todo/README.md` já existe e não deve ser reescrito.

**Leia antes:** este arquivo, `.todo/README.md`. O `AGENTS.md` ainda não existe — esta tarefa o cria.

**Pré-requisitos:** repo local em `/data/git/z-one/reserva-em-dia-bots` com remote SSH configurado. Nenhuma credencial é necessária.

**Passos:**

1. Crie `AGENTS.md` na raiz, curto, com: ordem de leitura (`AGENTS.md` → `.todo/README.md` → `.docs/README.md` → tarefa); idioma português para documentação e inglês para commits/branches/PRs; proibição de segredos versionados (usar `.env` + `.env.example`, `zvault`); proibição de abrir PR, fazer merge, deploy, convidar bot ou enviar mensagem sem pedido do Hil; e a tabela de referências cruzadas com os sete arquivos do `.todo/README.md`.
2. Crie `.docs/README.md` com o índice dos quatro documentos abaixo.
3. Crie `.docs/regras.md` com as restrições do MVP: bot **privado**, apenas administradores; allowlists configuráveis de IDs de usuários, IDs de cargos e IDs de canais; falha fechada se alguma allowlist estiver vazia; nada de atribuir cargo, banir, expulsar, apagar mensagem, alterar permissão ou publicar automaticamente; rascunho só vira aprovado por comando explícito de admin; sem conteúdo sensível em resposta pública; segredos apenas por ambiente/cofre.
4. Crie `.docs/arquitetura.md` com a decisão registrada em 07/12/2026: Python 3.11+, `discord.py`, SQLite embutido, OpenRouter por `OPENROUTER_MODEL` (nome nunca fixo no código), intents mínimos (somente `guilds`; **sem** `message_content` no MVP), resumo de metadados dos canais autorizados, cache por hash de prompt com TTL, cota diário em SQLite e parada de chamadas ao esgotar. Registre como `[a confirmar com o usuário]`: token, IDs reais, modelo, limite diário e intent `message_content`. Registre também que o deploy será em `z-server-01/scripts/reserva-em-dia-bots/` com usuário de serviço dedicado — apenas planejado, não executado.
5. Crie `.docs/design.md` com padrões: módulos em `bots/gestao/`, nomes em snake_case, testes em `tests/` com `pytest`, fakes para Discord e LLM (sem rede), UTF-8 sem BOM, responses efêmeras por padrão.
6. Crie `README.md` com visão geral, estado "em implementação, nada no ar", comandos previstos (`/ajuda`, `/status`, `/rascunho`, `/pauta`, `/resumo`), como rodar os testes e uma seção **Para agentes** apontando para `AGENTS.md`, `.todo/README.md` e `.docs/README.md`, com a mesma tabela de referências cruzadas.
7. Ao concluir, siga a regra "Depois" abaixo.

**Aceite:** os cinco arquivos existem; as três tabelas de referências cruzadas (`README.md`, `AGENTS.md`, `.todo/README.md`) listam os mesmos sete caminhos; nenhum segredo ou valor de token aparece em arquivo algum; pendências do usuário marcadas como tal.

**Depois:** marque `Status: concluída em AAAA-MM-DD`, registre o resultado aqui, tire a linha da tarefa 01 do `.todo/README.md`, mova este arquivo para `.todo/.done/` e corrija o link.

---
<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. Decisões incertas ficam marcadas; não complete com palpite.
