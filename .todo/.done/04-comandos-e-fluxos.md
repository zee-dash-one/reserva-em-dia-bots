# 04 — Comandos, rascunhos, pautas e resumo

**Status:** pendente (depende: 02, 03)

**Objetivo:** implementar os comandos do MVP e os fluxos que só **sugerem** — nunca executam ação administrativa nem publicam sem aprovação humana.

**Leia antes:** `AGENTS.md`, `.todo/README.md`, `.docs/README.md`, `.docs/regras.md`, `.docs/arquitetura.md`, `.docs/design.md`.

**Pré-requisitos:** tarefas 02 e 03 concluídas. Nenhum comando deve ser registrado em servidor real nesta tarefa.

**Passos:**

1. `/ajuda` e `/status`: determinísticos, sem LLM. `/status` mostra apenas estado do bot, modelo configurado **sem chave**, cota do dia e horário — nunca IDs de membros além do solicitante, nem conteúdo de canal.
2. `/rascunho <tipo> <texto>`: tipos `anuncio`, `boas-vindas`, `regras`, `faq`, `comunicado`. Resposta **ephemeral** ao admin; grava rascunho em SQLite com `status='rascunho'`, autor e timestamp. Se usar LLM para polir, o texto continua rascunho. `/rascunho aprovar <id>` só muda o status, mediante admin_only; não publica nada.
3. `/pauta adicionar <titulo>` e `/pauta lista`: fila em SQLite, resposta efêmeral. Sinalização de temas recorrentes por normalização e contagem de termos (determinístico); LLM só para agrupar, dentro da cota.
4. `/resumo [canal]`: lê no máximo N mensagens recentes **apenas** de `SUMMARY_CHANNEL_IDS`, que devem estar dentro de `ALLOWED_CHANNEL_IDS`. Sem `message_content`, resume **metadados** (quantidade, autores por ID, intervalo de horário, anexos) e devolve efêmero ao admin. Se o canal não estiver na allowlist, nega. Nunca publica o resumo sozinho.
5. `bots/gestao/audit.py`: JSONL append-only em `AUDIT_LOG_PATH`, com `timestamp`, `actor_id`, `comando`, `alvo_id` quando aplicável, `resultado`. Sem conteúdo de mensagem, sem token, sem configuração.
6. `bots/gestao/commands.py`: registra os comandos no `app.py` da tarefa 02, todos protegidos por `admin_only`.
7. Crie `tests/test_commands.py` com fakes: comando negado fora do canal, rascunho não publicado após aprovação, pauta recorrente detectada, resumo negado para canal fora da allowlist, audit sem conteúdo sensível.
8. Rode `python3 -m pytest -q` e registre.

**Aceite:** `pytest` verde; nenhum comando chama `edit`, `delete`, `ban`, `kick`, `add_roles` ou edição de permissões; nenhuma resposta pública não efêmera; nenhum resumo automático.

**Depois:** marque `Status: concluída em AAAA-MM-DD`, registre o resultado aqui, tire a linha da tarefa 04 do `.todo/README.md`, mova este arquivo para `.todo/.done/` e corrija o link.

---
<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. A LLM sugere; quem decide é o administrador.
