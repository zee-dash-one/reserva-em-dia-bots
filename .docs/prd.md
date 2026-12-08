---
id: reserva-em-dia-bots.prd
title: "PRD: o que o MVP entrega"
summary: "Requisitos do MVP dos bots do Discord: escopo, critérios de pronto, RF numerados, segurança e dados, arquitetura e decisões pendentes do Hil."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-07
---

# PRD: o que o MVP entrega

Consolida `.docs/brainstorming.md` e as tarefas `.todo/01`–`05`. Onde os dois
divergirem, este PRD vale; o brainstorming segue como registro da ideia.

## Contexto

Bot **privado** de gestão para administradores do servidor do Reserva em Dia. Ele
ajuda a produzir e organizar conteúdo (rascunhos, pauta, resumo de metadados) e
nunca executa ação administrativa nem publica sozinho. Nada foi implementado nem
publicado; o MVP roda com fakes até o Hil liberar app, token e convite.

## Escopo do MVP

Entra:

- Configuração por ambiente com allowlists de usuários, cargos e canais.
- Autorização fail-closed e respostas efêmeras.
- Comandos `/ajuda`, `/status`, `/rascunho`, `/pauta`, `/resumo`.
- Rascunhos e pauta em SQLite local; aprovação só muda status.
- Uma única chamada de LLM (OpenRouter) com cota diária, cache por hash e timeout.
- Auditoria JSONL sem conteúdo sensível.
- Testes sem rede e documentação operacional/de deploy (planejada).

Fica de fora (não-objetivos):

- Bot público, multi-servidor, DM ou atendimento a membros comuns.
- Moderação, cargos, ban/kick, apagar mensagem, permissões.
- Publicação automática de qualquer conteúdo, inclusive rascunho aprovado.
- Leitura de `message_content`: o resumo usa só metadados.
- Painel web, banco externo, fila, múltiplas chaves de LLM.
- Deploy real, criação do app no Discord ou convite do bot.

## Critérios de pronto

1. `python3 -m pytest -q` verde e `python3 -m compileall -q bots` sem erro.
2. Allowlist vazia de usuários, cargos ou canais **aborta** a subida; token e
   chave ausentes também.
3. Nenhum segredo versionado: `grep -R` por token/chave fora de `.env.example`
   não encontra valor.
4. `app.py` não conecta ao Discord ao ser importado; testes usam fakes.
5. Cota esgotada prova **zero** chamada HTTP; nenhum fallback de chave/conta.
6. Nenhum comando chama `edit`, `delete`, `ban`, `kick`, `add_roles` ou edição de
   permissão; toda resposta é efêmera; nenhum resumo é publicado sozinho.
7. Documentação: `README.md`, `.docs/regras.md`, `.docs/arquitetura.md`,
   `.docs/design.md`, `.docs/permissoes.md`, `.docs/deploy.md`,
   `.docs/limites.md` existem e não se contradizem.

## Requisitos funcionais

Numeração estável; cada RF vira teste na tarefa correspondente.

- **RF-01 Configuração.** Ler `.env`/ambiente; converter `ADMIN_USER_IDS`,
  `ADMIN_ROLE_IDS`, `ALLOWED_CHANNEL_IDS`, `SUMMARY_CHANNEL_IDS` em `set[int]`;
  abortar na subida se qualquer allowlist obrigatória ou credencial faltar; nunca
  imprimir valores.
- **RF-02 Autorização.** Decorator `admin_only`: exige usuário em
  `ADMIN_USER_IDS` ou cargo em `ADMIN_ROLE_IDS` **e** canal em
  `ALLOWED_CHANNEL_IDS`. Negação é efêmera, genérica e auditada.
- **RF-03 Intents.** `Intents(guilds=True)` apenas; `message_content`,
  `members`, `presences` e DMs desligados.
- **RF-04 `/ajuda`.** Lista comandos e regras de uso; determinístico, sem LLM.
- **RF-05 `/status`.** Estado do bot, modelo configurado (sem chave), cota do dia
  e horário; sem IDs de terceiros nem conteúdo de canal; sem LLM.
- **RF-06 `/rascunho <tipo> <texto>`.** Tipos `anuncio`, `boas-vindas`, `regras`,
  `faq`, `comunicado`; grava em SQLite com `status='rascunho'`, autor e
  timestamp; resposta efêmera. Polimento por LLM, se usado, mantém rascunho.
- **RF-07 `/rascunho aprovar <id>`.** Admin muda `status` para aprovado; **não
  publica**.
- **RF-08 `/pauta adicionar <titulo>` e `/pauta lista`.** Fila em SQLite,
  resposta efêmera; temas recorrentes por normalização/contagem determinística;
  LLM só agrupa, dentro da cota.
- **RF-09 `/resumo [canal]`.** Lê no máximo N mensagens recentes apenas de
  `SUMMARY_CHANNEL_IDS` (subconjunto de `ALLOWED_CHANNEL_IDS`); resume
  metadados (quantidade, autores por ID, intervalo, anexos); efêmero; nega canal
  fora da allowlist; nunca publica.
- **RF-10 LLM.** Um único caminho `chat(messages, *, purpose)` contra
  `OPENROUTER_BASE_URL`; `model` vem de `OPENROUTER_MODEL`; `timeout` de
  `LLM_TIMEOUT_SECONDS`; uma tentativa em erro transitório; sem fallback.
- **RF-11 Cota.** SQLite por dia (`data`, `chamadas`, `tokens_in`, `tokens_out`,
  `custo`), verificada antes da chamada; ao atingir limite, `QuotaExhausted`
  vira mensagem determinística "limite diário atingido" sem nova tentativa;
  registrar `usage` quando fornecido, `None` caso contrário, nunca inventar.
- **RF-12 Cache.** Em memória, TTL de `CACHE_TTL_SECONDS`, chave = hash de
  messages + modelo; nunca guardar conteúdo de mensagem de membro, token ou
  configuração privada.
- **RF-13 Auditoria.** JSONL append-only em `AUDIT_LOG_PATH` com `timestamp`,
  `actor_id`, `comando`, `alvo_id` quando aplicável, `resultado`; sem conteúdo de
  mensagem, token ou configuração.

## Requisitos de segurança e de dados

- **Fail-closed:** allowlist vazia, credencial ausente ou canal não autorizado
  resultam em aborto/negação, nunca em permissão implícita.
- **Segredos só por ambiente/cofre:** `.env` ignorado pelo Git; `.env.example`
  só com chaves; token/chave via `zvault` ou `.env` do serviço; proibido gravar
  segredo em código, log, auditoria ou resposta.
- **Minimização de dados:** sem `message_content`; auditoria sem conteúdo;
  resposta efêmera por padrão; IDs de autores só no resumo ao admin solicitante.
- **Sem poder administrativo:** o bot não tem código que altere cargos,
  permissões, mensagens ou membros.
- **Operação:** SQLite e auditoria são dados locais; backup e retenção ficam
  documentados antes de qualquer deploy (tarefa 05).

## Arquitetura proposta

Python 3.11+, `discord.py`, SQLite embutido, OpenRouter por ambiente, módulos em
`bots/gestao/` (`config`, `auth`, `app`, `llm`, `quota`, `audit`, `commands`).
Processo único; deploy planejado em `z-server-01/scripts/reserva-em-dia-bots/`
com usuário de serviço dedicado — apenas planejado.

## Decisões que dependem do Hil

1. Bot só de gestão ou também atende membros em canal de ajuda?
2. IDs reais de administradores, cargos e canais permitidos.
3. Onde guardar o token do Discord: `zvault` ou `.env` do serviço?
4. Modelo OpenRouter (`OPENROUTER_MODEL`) e limite diário de chamadas/tokens.
5. Autorizar intent privilegiado `message_content`? O MVP propõe **não**.
6. Processo dedicado ou reaproveitar bot existente?
7. Deploy em `z-server-01` com usuário de serviço dedicado está confirmado?
8. Quem revisa/aprova rascunhos além do próprio autor?
9. Aprovação final para criar app no Discord, convidar bot e fazer deploy.

---

<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. Consolida brainstorming e `.todo/01`–`05`; decisões incertas ficam marcadas, não preenchidas com palpite.
