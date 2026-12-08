---
id: reserva-em-dia-bots.plano
title: "Plano de construção dos três bots"
summary: "Ordem das tarefas dos três bots, o que cada uma entrega e onde o Hil precisa agir."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# Plano de construção dos três bots

## Contexto

As tarefas moram no cockpit com estes códigos. Cada uma começa por teste e termina com commit.

## Tarefas

| Código | Entrega | Depende de |
| --- | --- | --- |
| 20 | Base comum: configuração, direitos, registro, banco, testes | — |
| 21 | RESERVO: regras de ação, confirmação, travas e histórico | 20 |
| 22 | RESERVO: comandos, botões e execução no Discord | 21 |
| 23 | PREPO: base de perguntas, portal e vigia de edições | 20 |
| 24 | PREPO: comandos, menção e níveis | 23 |
| 25 | Ferramenta de descoberta, arquivos de configuração, containers e guia | 22, 24 |
| 26 | MALICE: plugin de aprovação para conversas do Discord | — |
| 27 | MALICE: ferramentas de canal, categoria, cargo e permissões | 26 |
| 28 | Implantação e teste no servidor real com o Hil | 25, 27 |

## Estado

Em 08/12/2026: tarefas 20 a 27 feitas e testadas sem rede. Falta a 28, com o Hil: ver [deploy.md](./deploy.md).

## Onde o Hil age

Antes da 28: preencher os tokens, conferir o FAQ, convidar os bots com as permissões dos PRDs, posicionar os
cargos e dar o "sim" para containers e para o reinício da MALICE.
