---
id: reserva-em-dia-bots.licoes-discord
title: "Armadilhas dos bots no Discord e na MALICE"
summary: "Problemas já vistos em produção com MALICE, PREPO e RESERVO no Discord, a causa e como resolver. Leia antes de diagnosticar bot mudo ou sem permissão."
kind: guide
tags: [reserva-em-dia-bots, malice, discord, operacao]
parent: reserva-em-dia-bots
status: stable
updated: 2026-12-10
---

# Armadilhas dos bots no Discord

## Contexto

Aprendido ao colocar os três bots no ar (09 e 10/12/2026). Passo a passo de instalação está em `deploy.md`.

## MALICE

| Sintoma | Causa e solução |
| --- | --- |
| Offline com o container no ar | o gateway não sobe sozinho: serviço `malice-discord-gateway.service` no host |
| Não lista canais nem mexe no servidor | ligar os toolsets `discord` e `discord_admin` |
| Manda raciocínio, áudio ou abre tópico | `show_reasoning`, `voice.auto_tts` e `discord.auto_thread` em `false` |
| Ignora a mensagem | marcaram o cargo MALICE junto com outra pessoa: marcar o usuário |
| "Prompt expired" depois de aprovar | o texto aparece mesmo com o botão aceito; conferir o resultado no servidor |
| Diz que um canal não existe | canal privado sem o cargo dela não aparece |
| Perde o acesso ao canal privado que criou | a criação precisa liberar o próprio bot |
| Mudou o plugin e nada mudou | copiar para `/opt/data/plugins` e reiniciar o serviço do gateway |

A separação entre canal público e privado nas respostas dela é **só instrução**, não trava: já vazou detalhe interno
num canal público.

## PREPO e RESERVO

| Sintoma | Causa e solução |
| --- | --- |
| `PermissionError` ao ler `.docs` | o container roda como uid 10001: `group_add` no compose |
| Não escreve em `#boas-vindas` | o canal nega envio a todos: liberar o bot no canal |
| Responde com o código antigo | o container não foi recriado depois da mudança |
