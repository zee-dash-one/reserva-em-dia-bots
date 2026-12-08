---
id: reserva-em-dia-bots.arquitetura
title: "Arquitetura: módulos, fluxo e dados"
summary: "Arquitetura proposta do MVP: Python 3.11+ e discord.py, módulos em bots/gestao/, SQLite, OpenRouter por ambiente e auditoria JSONL."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# Arquitetura: módulos, fluxo e dados

## Contexto

Proposta registrada no [`prd.md`](./prd.md). Nada implementado; os nomes abaixo
guiam as tarefas 11–14. Detalhe de requisito fica no PRD; regra de operação em
[`regras.md`](./regras.md).

## Stack

- Python 3.11+, `discord.py`.
- SQLite embutido para rascunhos, pauta, cota e (opcional) cache.
- OpenRouter via HTTP, modelo por `OPENROUTER_MODEL`.
- Processo único; sem fila, banco externo, painel web ou múltiplas chaves.

## Módulos (`bots/gestao/`)

| Módulo | Responsabilidade |
| --- | --- |
| `config` | Lê ambiente, converte allowlists em `set[int]`, aborta se faltar credencial ou allowlist. Nunca imprime valores. |
| `auth` | Decorator `admin_only`: usuário ou cargo autorizado **e** canal permitido. Negação efêmera, genérica e auditada. |
| `app` | Sobe o cliente com `Intents(guilds=True)`; não conecta ao ser importado. |
| `llm` | Caminho único `chat(messages, *, purpose)` com timeout e uma tentativa em erro transitório. |
| `quota` | Conta chamadas/tokens por dia em SQLite; `QuotaExhausted` vira mensagem determinística. |
| `audit` | JSONL append-only: `timestamp`, `actor_id`, `comando`, `alvo_id`, `resultado`. |
| `commands` | `/ajuda`, `/status`, `/rascunho`, `/pauta`, `/resumo`; todas as respostas efêmeras. |

## Fluxo de um comando

1. Interação chega; `admin_only` valida usuário/cargo e canal.
2. `commands` executa a lógica determinística (SQLite) e, se precisar de LLM,
   consulta `quota` e `cache` antes de chamar `llm`.
3. Resultado volta como resposta efêmera; `audit` grava a linha sem conteúdo.
4. Negação, cota esgotada ou erro seguem o mesmo caminho de auditoria, sem nova
   tentativa e sem fallback.

## Dados locais

- SQLite: rascunhos (`status='rascunho'`/`aprovado`), pauta, cota por dia.
- Auditoria: arquivo JSONL append-only em `AUDIT_LOG_PATH`.
- Cache: em memória, TTL, chave = hash de messages + modelo; nunca guarda conteúdo
  de mensagem de membro, token ou configuração privada.
- Backup e retenção: a documentar antes de qualquer deploy (tarefa 14).

## Fora da arquitetura

Publicação automática, moderação, leitura de `message_content`, banco externo,
fila, múltiplas chaves de LLM, deploy real. Deploy planejado em
`z-server-01/scripts/reserva-em-dia-bots/` com usuário de serviço dedicado —
apenas planejado, depende do Hil.

---

<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 08/12/2026. Copiado do PRD; nenhuma decisão nova.
