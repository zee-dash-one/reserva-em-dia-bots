---
id: reserva-em-dia-bots.plano
title: "Plano de tarefas do MVP"
summary: "Lista única de tarefas do MVP no cockpit, convertida de `.todo/01`–`05`, com dependências e requisitos cobertos."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: stable
updated: 2026-12-07
---

# Plano de tarefas do MVP

## Contexto

O cockpit (`http://127.0.0.1:9090`) é a única lista de tarefas do projeto.
`.todo/` foi convertido para lá; o histórico está em `.todo/.done/`.

## Tarefas

Cada tarefa cabe em uma execução curta (≈15 min), com objetivo, checklist e
critério de aceite no corpo, e depende das anteriores:

| Código | Tarefa | Depende de | Entrega | RFs |
| --- | --- | --- | --- | --- |
| 10 | Estrutura do projeto e testes rodando | — | `AGENTS.md`, `.docs/` (regras, arquitetura, design), `README.md`, `requirements.txt`, `.gitignore`, `pytest` verde | — |
| 11 | Fundação, configuração e autorização | 10 | `config.py`, `auth.py`, `app.py`, fakes e `tests/test_auth.py` | RF-01, RF-02, RF-03 |
| 12 | Cliente OpenRouter, cota e cache | 11 | `llm.py`, `quota.py`, cache com TTL, `tests/test_llm.py` | RF-10, RF-11, RF-12 |
| 13 | Comandos, rascunhos, pautas e resumo | 11, 12 | `audit.py`, `commands.py`, `tests/test_commands.py` | RF-04–RF-09, RF-13 |
| 14 | Testes, documentação de entrega e deploy | 10–13 | `README.md` final, `.docs/permissoes.md`, `.docs/deploy.md`, `.docs/limites.md` | Critérios de pronto |

## Ordem e corte

- 10 é a primeira tarefa de construção: estrutura e `pytest` verde antes de
  qualquer código de bot.
- 11 vem antes de 12 porque cota, cache e auditoria dependem de configuração e
  autorização funcionando.
- 13 depende de 11 e 12: comandos usam `admin_only`, LLM, cota e auditoria.
- 14 fecha a entrega e não executa deploy, convite de bot nem envio de mensagem.

## Fora do plano

Deploy real, criação do app no Discord, convite do bot e qualquer publicação
dependem de decisão do Hil (`.docs/prd.md`, seção "Decisões que dependem do
Hil"). Não viram tarefa enquanto não forem aprovados.

---

<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. Tarefas copiadas de `.todo/01`–`05`; nenhuma ideia nova.
