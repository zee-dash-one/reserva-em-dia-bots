---
id: reserva-em-dia-bots.regras
title: "Regras: limites do bot e do trabalho"
summary: "Regras de operação e de trabalho do projeto: bot privado de gestão, sem ação administrativa, segredos, intents mínimos e aprovação humana."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: stable
updated: 2026-12-08
---

# Regras: limites do bot e do trabalho

## Contexto

Regras que valem para qualquer código, doc ou tarefa deste projeto. O que estiver
aqui vence a conveniência de implementação. Detalhe de requisito fica em
[`prd.md`](./prd.md); decisão ainda aberta fica em [`decisoes.md`](./decisoes.md).

## Limites do bot

- **Privado de gestão.** Só administradores (ID de usuário ou cargo) em canais
  permitidos. Não atende membros comuns, não responde DM, não é multi-servidor.
- **Sugere, não executa.** Rascunho aprovado continua rascunho. O bot nunca
  publica, agenda, edita, apaga, dá/remove cargo, bane, expulsa ou muda permissão.
- **Intents mínimos.** `Intents(guilds=True)` apenas; `message_content`,
  `members`, `presences` e DM desligados no MVP.
- **Resposta efêmera** por padrão; nada de mensagem pública criada pelo bot.
- **Fail-closed.** Allowlist vazia, credencial ausente ou canal não autorizado
  abortam/negam. Nunca permissão implícita.

## Segredos e dados

- Token do Discord e chave do OpenRouter só por `zvault` ou `.env` do serviço
  (ignorado pelo Git). `.env.example` só com nomes de variáveis.
- Proibido gravar segredo em código, log, auditoria ou resposta.
- Sem `message_content`; auditoria JSONL sem conteúdo de mensagem; IDs de autores
  só no resumo pedido pelo admin.

## Trabalho no projeto

- Tarefas moram no cockpit; `.todo/` é histórico.
- Documentação em português em `.docs/`, um arquivo por assunto, com o cabeçalho
  de [`INDEX.md`](./INDEX.md); rodar `python3 zk build && python3 zk validate`.
- Commit em inglês. **Sem pedido do Hil, não há** push, deploy, criação de app no
  Discord, convite de bot ou envio de mensagem.
- Toda decisão que muda escopo, acesso ou operação vira tarefa (ou proposta), não
  alteração silenciosa.

---

<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 08/12/2026. Regras tiradas de `prd.md`, `brainstorming.md` e `AGENTS.md`.
