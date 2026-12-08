---
id: reserva-em-dia-bots.decisoes
title: "Decisões pendentes do Hil"
summary: "Lista única de decisões abertas do PRD, com o padrão proposto enquanto o Hil não decide."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# Decisões pendentes do Hil

## Contexto

Decisões que mudam escopo, acesso ou operação. Enquanto não decididas, o projeto
segue o **padrão proposto** — e o padrão nunca é ação irreversível. Requisito
completo em [`prd.md`](./prd.md); regras em [`regras.md`](./regras.md).

## Abertas

| # | Decisão | Padrão proposto até o Hil decidir |
| --- | --- | --- |
| 1 | Bot só de gestão ou também atende membros em canal de ajuda? | Só gestão. |
| 2 | IDs reais de administradores, cargos e canais permitidos. | Sem IDs reais; testes com fakes. Allowlist vazia aborta. |
| 3 | Token do Discord em `zvault` ou `.env` do serviço? | Nenhum token real; `.env` ignorado pelo Git. |
| 4 | Modelo OpenRouter (`OPENROUTER_MODEL`) e limite diário (chamadas e tokens). | Nomes de variável existem em `.env.example`; valores só depois da decisão. |
| 5 | Autorizar intent privilegiado `message_content`? | **Não**; resumo só com metadados. |
| 6 | Processo dedicado ou reaproveitar bot existente? | Processo dedicado (alternativa A do brainstorming). |
| 7 | Deploy em `z-server-01` com usuário de serviço dedicado confirmado? | Apenas planejado; sem deploy. |
| 8 | Quem revisa/aprova rascunhos além do autor? | Só o autor muda status no MVP. |
| 9 | Aprovação final para criar app no Discord, convidar bot e fazer deploy. | Nada disso acontece sem pedido explícito. |

## Como fechar

O Hil responde na tarefa correspondente do cockpit; a decisão vira linha fechada
aqui e ajuste no PRD. Decisão fechada não se reabre por conveniência de código.

---

<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 08/12/2026. Itens copiados do PRD; nenhuma decisão tomada por conta própria.
