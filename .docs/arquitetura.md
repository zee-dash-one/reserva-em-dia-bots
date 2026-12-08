---
id: reserva-em-dia-bots.arquitetura
title: "Arquitetura: como os três bots são feitos"
summary: "Caminhos considerados, módulos de RESERVO e PREPO, ligação da MALICE, configuração, dados e implantação."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# Arquitetura: como os três bots são feitos

## Contexto

Escolhas técnicas feitas pelo Claude em 08/12/2026, a partir das decisões do Hil. Podem ser corrigidas antes da
construção.

## Caminhos considerados

| Caminho | Ganho e custo |
| --- | --- |
| **Dois bots próprios e a MALICE pelo Hermes (escolhido)** | Cada um no que faz bem; moderação em código previsível. Duas tecnologias para manter. |
| Três bots próprios | Uma tecnologia só; a MALICE perderia memória e ferramentas, contra a decisão do Hil. |
| Três personas do Hermes | Pouco código; moderação e respostas dependeriam de IA, contra "sem IA no começo". |

## RESERVO e PREPO

Python 3.12 e `discord.py`, um processo e um container por bot, SQLite próprio.

| Pasta | Responsabilidade |
| --- | --- |
| `bots/comum/` | configuração, direitos por cargo, registro, banco |
| `bots/reservo/` | ações pendentes, regras de confirmação, execução, comandos |
| `bots/prepo/` | base de perguntas, cliente do portal, vigia de edições, comandos |
| `bots/descobrir.py` | lista canais e cargos do servidor para preencher a configuração |

A regra de negócio não importa o `discord.py`: é testada sem rede; os comandos só ligam a interface à regra.

## MALICE

- Discord ligado na MALICE que já existe (container `malice-hermes`), com o token do app dela.
- Lista de permitidos: só o ID do Hil.
- Plugin `malice/reserva_discord`, com duas partes: (1) em conversa do Discord, tudo que não é leitura reconhecida
  nem criação no próprio servidor espera o botão de aprovar (inclusive ler arquivos e gravar memória); delegação e
  agendamento são bloqueados; com aprovações desligadas, bloqueia; (2) ferramentas de canal, categoria, cargo,
  permissões e publicação, que ela não tinha.
- Reiniciar o container dela exige o "sim" do Hil na hora.

## Configuração e segredos

Um arquivo por bot em `/etc/reserva-bots/<bot>.env`, modo `0640`, dono `root`, fora do Git; o Hil preenche os
tokens pelo terminal. IDs de canais e cargos são preenchidos com a saída de `bots/descobrir.py`.

## Dados e operação

Volume por bot em `/opt/data/reserva-bots/<bot>/` com o banco e o registro. Containers sem privilégios, sistema
de arquivos somente leitura, sem portas abertas (o bot só faz conexões para fora). Implantação por
`docker compose`, só com o "sim" do Hil. Backup do volume junto do backup do servidor.

## Riscos

| Risco | Proteção |
| --- | --- |
| Conta do Hil invadida no Discord alcança a MALICE | aprovação para tudo que toca o servidor; ativar 2FA na conta |
| Token de bot vazado | arquivo fora do Git, permissões mínimas, trocar no portal do Discord |
| Moderação errada | confirmação, travas de hierarquia, `/desfazer`, registro |
| Texto de membro tentando dar ordem à MALICE | ela não atende membros; o que lê do servidor é dado, não ordem |
