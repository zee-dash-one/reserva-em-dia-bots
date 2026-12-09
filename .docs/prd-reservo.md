---
id: reserva-em-dia-bots.reservo
title: "PRD do RESERVO: moderação com confirmação"
summary: "Comandos de moderação, quem confirma cada ação, travas de segurança, registro e relatório do RESERVO."
kind: plan
tags: [reserva-em-dia-bots, prd]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# PRD do RESERVO: moderação com confirmação

## Contexto

Bot de moderação para moderadores e administradores. Decisão do Hil: ele **executa** a ação, depois que uma
pessoa com direito confirma no botão. Sem IA.

## Comandos

| RF | Comando | O que faz |
| --- | --- | --- |
| R-01 | `/avisar membro motivo` | Registra o aviso e envia mensagem direta ao membro (se ele aceitar DM). |
| R-02 | `/silenciar membro duracao motivo` | Timeout de 10 min, 1 h, 1 dia ou 7 dias. |
| R-03 | `/limpar canal quantidade membro?` | Lista até 25 mensagens recentes, com menos de 14 dias (autor, hora, link), e apaga as listadas. Mensagens da moderação ficam de fora. |
| R-04 | `/expulsar membro motivo` | Remove do servidor. |
| R-05 | `/banir membro motivo` | Bane, sem apagar histórico por padrão. |
| R-06 | `/desfazer id` | Retira timeout ou ban de uma ação registrada. |
| R-07 | `/historico membro` | Avisos e ações sobre o membro. |
| R-08 | `/relatorio periodo` | Contagem por tipo e por moderador (hoje, 7 ou 30 dias). |
| R-09 | `/ajuda` | Comandos e quem pode confirmar o quê. |

Filtro de `/limpar` por palavra ou anexo fica de fora: exigiria ler o conteúdo das mensagens.

## Confirmação

- O comando cria um cartão no canal privado da moderação com **Confirmar** e **Cancelar**. Nada muda antes.
- **Moderador ou administrador** confirma aviso, timeout, apagar e desfazer timeout.
- **Só administrador** confirma expulsar, banir e desfazer ban.
- Quem propôs pode confirmar, se tiver o direito. O cartão vence em 15 minutos.
- O direito é conferido de novo no clique. Clique repetido não executa duas vezes.

## Travas

- Recusa agir sobre administradores, moderadores, bots, o próprio autor e quem está acima dele na hierarquia.
- Motivo obrigatório (vai também para o registro de auditoria do Discord).
- Se o Discord recusar (permissão ou hierarquia), o cartão mostra a falha; nada é dado como feito.
- `/limpar` apaga apenas as mensagens que apareceram na lista confirmada.

## Aceite

- Moderador não consegue confirmar expulsão ou ban.
- Cartão vencido ou cancelado não executa.
- Toda proposta, confirmação, cancelamento, negação e falha aparecem em `/historico` ou no registro.
- Testes sem rede cobrem cada linha da tabela de direitos.

## Permissões do app no Discord

`Moderate Members`, `Kick Members`, `Ban Members`, `Manage Messages`, `Read Message History`, `View Channels`,
`Send Messages`, `Embed Links`. O cargo do bot fica **acima** dos membros e **abaixo** dos administradores.
Sem `Administrator`.
