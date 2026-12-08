# Tarefas abertas — reserva-em-dia-bots

## Como acessar

- Pasta local: `/data/git/z-one/reserva-em-dia-bots` (nome idêntico ao repo).
- Remote: `git@github.com:zee-dash-one/reserva-em-dia-bots.git` (SSH; a chave `~/.ssh/id_ed25519_github` autentica como `hilderney`).
- Repo remoto criado pelo Hil e confirmado vazio (`git ls-remote origin` sem refs). Nada foi publicado.
- Shell: bash neste servidor. Se executar no Windows/PowerShell 5, `&&` não funciona e `$` é expandido: rode linha por linha.
- Segredos: nunca em arquivo versionado. Usar `zvault` (digitação em TTY) ou `.env` ignorado pelo Git. Não imprimir valores.

## Regras de execução

1. Leia `AGENTS.md`, este README e os `.docs/` indicados antes de qualquer tarefa.
2. Registre cada comando e se deu certo ou falhou. Nunca grave senhas, tokens ou chaves.
3. Uma tarefa por arquivo. Ao concluir: marque `Status: concluída em AAAA-MM-DD`, registre o resultado no próprio arquivo, tire a linha da lista abaixo, atualize `.docs/`, faça commit se o projeto usar Git e mova o arquivo para `.todo/.done/` (não apague), corrigindo o link.
4. Não abrir PR, não fazer merge, não fazer deploy, não convidar bot e não enviar mensagem sem pedido explícito do Hil.

## Tarefas abertas

- [ ] [01 — Estrutura de agentes](./01-estrutura-agentes.md)
- [ ] [02 — Fundação, configuração e autorização](./02-fundacao-e-autorizacao.md) (depende de 01)
- [ ] [03 — Cliente OpenRouter, cota e cache](./03-llm-cota-cache.md) (depende de 02)
- [ ] [04 — Comandos, rascunhos, pautas e resumo](./04-comandos-e-fluxos.md) (depende de 02, 03)
- [ ] [05 — Testes, documentação de entrega e deploy](./05-entrega-e-deploy.md) (depende de 01–04)

## Decisões pendentes do usuário

- [ ] IDs reais de administradores, cargos autorizados e canais permitidos (o doc do Discord tem só os nomes).
- [ ] Token Discord dedicado do bot de gestão e onde guardá-lo (`zvault` recomendado).
- [ ] Chave OpenRouter, nome do modelo em `OPENROUTER_MODEL` e limite diário.
- [ ] Autorizar ou não o intent privilegiado `message_content` (o MVP propõe **não** autorizar).
- [ ] Autorização para puxar o commit `f309b9f` no `custo-zero` (doc do Discord).
- [ ] Aprovação final antes de criar app no Discord, convidar bot, enviar mensagem ou fazer deploy.

## Referências cruzadas

| Arquivo | Para que serve | Quando ler |
| --- | --- | --- |
| `README.md` | visão geral e como rodar | primeiro contato |
| `AGENTS.md` | regras para agentes e ordem de leitura | antes de qualquer tarefa |
| `.todo/README.md` | tarefas abertas (links) e decisões pendentes | antes de executar |
| `.docs/README.md` | índice da especificação | antes de decidir algo |
| `.docs/regras.md` | regras do projeto | sempre |
| `.docs/arquitetura.md` | arquitetura a seguir | ao mexer em estrutura |
| `.docs/design.md` | padrões de código e design | ao escrever código |

---
<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. O repo local está iniciado; comece pela tarefa 01.
