---
id: reserva-em-dia-bots.regras
title: "Regras: limites dos bots e do trabalho"
summary: "Regras que valem para código, docs e tarefas: confirmação humana, segredos, intents, aprovação para implantar."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: stable
updated: 2026-12-08
---

# Regras: limites dos bots e do trabalho

## Contexto

Estas regras vencem a conveniência de implementação. Requisitos em [prd.md](./prd.md).

## Limites dos bots

- **Nenhuma punição sem confirmação humana** (RESERVO); nada por detecção automática.
- **MALICE só atende o Hil**; comando no servidor sempre confirmado em conversa do Discord.
- **PREPO não modera** e não inventa resposta.
- **Intents:** sem o privilegiado de conteúdo de mensagem, de membros ou de presença no RESERVO e no PREPO.
- **Falha fechada:** configuração ou credencial ausente impede a subida; dúvida de direito nega.

## Segredos e dados

- Tokens só em `/etc/reserva-bots/`; `.env.example` só com nomes.
- Nunca em código, log, registro ou resposta. Registro sem texto de mensagens de membros.

## Trabalho no projeto

- Tarefas moram no cockpit; `.todo/` é histórico.
- Teste antes do código. Documentação em `.docs/`; rodar `python3 zk build && python3 zk validate`.
- Agentes fazem commit; **push, implantação, convite de bot, mensagem no servidor e reinício só com pedido do Hil**.

---

<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Revisto por Claude, 08/12/2026.
