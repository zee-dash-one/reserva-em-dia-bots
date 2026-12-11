---
id: reserva-em-dia-bots.malice
title: "PRD da MALICE no Discord"
summary: "A própria MALICE (Hermes) no Discord: só o Hil, o que faz no servidor, confirmação antes de comandar o z-server-01."
kind: plan
tags: [reserva-em-dia-bots, prd]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# PRD da MALICE no Discord

## Contexto

A MALICE já roda no `z-server-01` (Hermes, container `malice-hermes`). Aqui ela ganha o Discord, com a mesma
memória e as mesmas ferramentas. Decisão do Hil: ela ajuda a **entender o canal, gerenciar e criar coisas**.

## Quem usa

- Só o ID de usuário do Hil, em DM ou num canal privado definido na configuração.
- Qualquer outra pessoa, e qualquer outro bot, é ignorado. Sem resposta pública.

## O que faz

| RF | Requisito |
| --- | --- |
| M-01 | Explica o servidor: canais, categorias, cargos, permissões e quem tem o quê. |
| M-02 | Cria e ajusta categoria, canal, cargo e permissões, e publica e fixa mensagens, quando o Hil pede. |
| M-03 | Apagar canal ou cargo, ou publicar para todos com menção geral, pede confirmação em botão. |
| M-06 | "Ative Godmode por N minutos": a pedido do Hil e com um botão, libera por 1 a 90 minutos dar e tirar cargo e mudar permissão de canal. Apagar, @everyone, comandos, cargos de equipe e de bot e abrir canal para todos continuam pedindo. Reiniciar o gateway encerra a liberação. |
| M-04 | Ajuda a escrever regras, boas-vindas, anúncios, pauta e publicações do Reserva em Dia. |
| M-05 | Registra tarefas no cockpit quando o Hil pede para construir algo. |

## Confirmação para o servidor

Duas faixas, decisão do Hil:

1. **Discord:** age direto (fora o que M-03 cita).
2. **z-server-01:** em conversa vinda do Discord, **toda** execução de comando, de código ou gravação de arquivo
   espera o botão de aprovar do Hil. Sem resposta no prazo, não executa.

A regra vale pela origem da conversa (Discord), não pela frase pedida. Nos outros usos dela (cockpit, terminal)
nada muda, exceto que mudanças no Discord ficam bloqueadas fora de uma conversa no próprio Discord.

## Treinamento e operação

- A skill `discord-reserva-em-dia` (`malice/skills/`) ensina as ferramentas, o que pede botão e 12 casos de uso
  (estrutura, canal privado, cargo, permissões, regras e boas-vindas, anúncio, membros, resumo de canal).
- Um bloco no `SOUL.md` dela manda ler a skill e começar por `discord_estrutura`. `deploy/malice.sh --treinar` reinstala os dois.
- Respostas no Discord: curtas, sem "Reasoning" e sem áudio.
- O gateway que mantém o Discord conectado roda como serviço do host (`malice-discord-gateway`), porque o container não o sobe sozinho.

## Aceite

- Mensagem de outra conta não recebe resposta nem executa nada.
- Pedido que rode qualquer comando no servidor mostra o botão; negar impede a execução.
- Criar um canal de teste e apagá-lo (com confirmação) funciona.
- A tarefa pedida aparece no cockpit.
