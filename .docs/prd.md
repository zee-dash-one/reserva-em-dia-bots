---
id: reserva-em-dia-bots.prd
title: "PRD: os três bots e o que é comum a eles"
summary: "Visão dos três bots (MALICE, RESERVO, PREPO), regras comuns, fora de escopo e critérios de pronto. Cada bot tem o seu PRD."
kind: plan
tags: [reserva-em-dia-bots, prd]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# PRD: os três bots e o que é comum a eles

## Contexto

O servidor do Reserva em Dia no Discord terá três bots, definidos pelo Hil em 08/12/2026. Este documento traz o
que vale para todos; o detalhe de cada um está no PRD próprio.

| Bot | Para quem | Faz | PRD |
| --- | --- | --- | --- |
| MALICE | só o Hil | a própria assistente, dentro do Discord: entende o servidor, gerencia e cria | [prd-malice.md](./prd-malice.md) |
| RESERVO | moderadores e administradores | moderação que executa depois de confirmação em botão | [prd-reservo.md](./prd-reservo.md) |
| PREPO | todos; extra para membros | dúvidas, boas-vindas, planos, edições do portal | [prd-prepo.md](./prd-prepo.md) |

Quem entra no servidor: **qualquer pessoa**. Salas e conteúdo exclusivos são de membro ativo (cargo no Discord).

## Regras comuns

- **Sem IA em RESERVO e PREPO** na primeira versão. A MALICE usa a IA que já usa hoje.
- **Nada acontece sozinho contra um membro:** toda punição nasce de um comando e de uma confirmação humana.
- **Falha fechada:** token ou configuração obrigatória ausente impede o bot de subir.
- **Segredos** só nos arquivos protegidos do servidor, fora do Git; nunca em log ou resposta.
- **Privacidade:** sem o intent privilegiado de conteúdo de mensagem. O PREPO recebe o texto só das mensagens que o
  mencionam; para isso usa o intent comum de mensagens do servidor.
- **Registro:** toda ação e toda negação são gravadas, sem texto de mensagens de membros.
- **Não é alerta oficial:** onde houver risco, citar SMS 40199 (Defesa Civil), 199 e 193. Tom calmo.

## Fora desta versão

IA no RESERVO e no PREPO; cobrança e liberação automática de assinante (a Hotmart é a fase P5 do portal; até lá o
Hil dá o cargo à mão); moderação automática por palavra ou comportamento; mais de um servidor; painel web próprio.
Rascunhos, pauta e resumo, previstos antes para um bot de gestão, passam a ser pedidos à MALICE.

## Critérios de pronto

1. `python3 -m pytest -q` verde, sem rede.
2. Cada bot recusa subir sem a própria configuração obrigatória.
3. Nenhum segredo versionado.
4. RESERVO: nenhuma ação sem confirmação de quem tem o direito de confirmá-la.
5. MALICE: só o ID do Hil é atendido, e comando no servidor pede confirmação.
6. Os três respondem no servidor real, conferidos com o Hil.
