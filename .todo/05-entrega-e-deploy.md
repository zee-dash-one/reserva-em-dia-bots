# 05 — Testes, documentação de entrega e deploy

**Status:** pendente (depende: 01–04)

**Objetivo:** fechar a entrega com documentação operacional e o planejamento de deploy — **sem executar deploy, convidar bot nem enviar mensagem**.

**Leia antes:** `AGENTS.md`, `.todo/README.md`, `.docs/README.md`, `.docs/arquitetura.md`, `.docs/design.md`, `README.md`.

**Pré-requisitos:** tarefas 01–04 concluídas; decisões pendentes do usuário respondidas antes de qualquer passo de deploy real.

**Passos:**

1. Rode `python3 -m pytest -q` e `python3 -m compileall -q bots` e registre os resultados no arquivo da tarefa.
2. Complete `README.md` com: instalação (`python3 -m venv .venv`, `pip install -r requirements.txt`), cópia de `.env.example` para `.env`, comandos disponíveis, como trocar o modelo (alterar apenas `OPENROUTER_MODEL`), limites conhecidos (sem ações administrativas, sem leitura de conteúdo de mensagens no MVP, sem webhook Hotmart, cota de modelo gratuito sujeita a disponibilidade) e estado "nada publicado".
3. Crie `.docs/permissoes.md` listando e justificando: escopos OAuth2 `bot` + `applications.commands`; permissões **Ver canais** (receber interações nos canais permitidos), **Enviar mensagens** (respostas efêmeras), **Usar comandos de aplicação** (slash commands) e **Ler histórico de mensagens** (opcional, só para `/resumo` nos canais autorizados); intents `guilds` apenas, sem `message_content`, sem `members`, sem presenças, sem DMs. Declare explicitamente o que **não** é pedido: Administrador, Gerenciar Cargos/Canais/Mensagens, Banir/Expulsar.
4. Crie `.docs/deploy.md` com o plano: service systemd em `z-server-01/scripts/reserva-em-dia-bots/`, usuário de serviço dedicado, `.env` fora do Git ou segredos via `zvault`, logs em arquivo privado, rollback por parar o service. Marque `[a confirmar com o usuário]` o host, o usuário e a aprovação final.
5. Crie `.docs/limites.md` com: cota diária para chamadas e tokens, cache, timeout, erros 429 sem troca de conta/chave, e o que fica de fora do MVP.
6. Se o Hil pedir explicitamente, faça commit e push da estrutura para `origin/main`. **Sem pedido, não faça push.**
7. Ao concluir, siga a regra "Depois" abaixo.

**Aceite:** documentos existem e não contradizem `.docs/arquitetura.md`; `README.md` traz a seção "Para agentes" com as referências cruzadas; nenhum deploy, convite ou mensagem foi executado; nenhum segredo aparece em arquivo versionado.

**Depois:** marque `Status: concluída em AAAA-MM-DD`, registre o resultado aqui, tire a linha da tarefa 05 do `.todo/README.md`, mova este arquivo para `.todo/.done/` e corrija o link.

---
<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. Documentar o deploy não é fazer o deploy.
