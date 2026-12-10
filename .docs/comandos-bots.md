---
id: reserva-em-dia-bots.comandos
title: "Comandos do PREPO e do RESERVO no Discord"
summary: "Lista dos comandos de barra dos dois bots, com exemplos e quem confirma cada ação."
kind: reference
tags: [reserva-em-dia-bots, discord, comandos]
parent: reserva-em-dia-bots
status: stable
updated: 2026-12-10
---

# Comandos do PREPO e do RESERVO

## Contexto

São comandos de barra: digite `/` no Discord e escolha. Só uma pessoa os usa; um bot (a MALICE inclusive) não
consegue acioná-los. As respostas dos comandos aparecem só para quem digitou. A fonte é o código em `bots/`.

## Lista de comandos

### PREPO (qualquer pessoa)

| Comando | O que faz |
| --- | --- |
| `/ajuda` | o que o PREPO faz e como ele entende as perguntas |
| `/comecar` | roteiro de quem acabou de chegar |
| `/faq` · `/faq termo:preço` | lista os assuntos ou responde um |
| `/planos` | planos e preços |
| `/edicao` | última edição publicada |
| `/conteudo` | áreas de membro (só Preparado e Resiliente) |
| `/meunivel` | seu nível de acesso |
| `@PREPO quanto custa?` | pergunta direta no canal (a resposta é pública) |

### RESERVO (moderação)

| Comando | Exemplo | Quem confirma |
| --- | --- | --- |
| `/avisar` | `membro:@Fulano motivo:propaganda` | moderação ou administração |
| `/silenciar` | `membro:@Fulano duracao:1h motivo:spam` (10m, 1h, 1d, 7d) | moderação ou administração |
| `/limpar` | `canal:#geral quantidade:10 motivo:spam` (membro é opcional) | moderação ou administração |
| `/desfazer` | `id:12 motivo:engano` (o id sai em `/historico`) | silêncio: moderação; ban: só administrador |
| `/expulsar` | `membro:@Fulano motivo:...` | só administrador |
| `/banir` | `usuario:@Fulano motivo:...` | só administrador |
| `/historico` | `usuario:@Fulano` | consulta |
| `/relatorio` | `periodo:7 dias` (hoje, 7 ou 30 dias) | consulta |
| `/ajuda` | comandos e quem confirma | consulta |

As ações abrem um cartão de confirmação no `#moderacao`; nada acontece antes do botão.
