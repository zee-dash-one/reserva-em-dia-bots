# Reserva em Dia: bots do Discord

> **Antes de procurar nos docs: use `python3 zk find --q <termos>` (na raiz), não `grep -r`.** Depois
> `python3 zk show <id> --toc` e `python3 zk show <id> --section <âncora>`.

Projeto gerenciado pelo z-cockpit. As tarefas moram no cockpit, não em arquivos.

## Como trabalhar numa tarefa

1. Leia a tarefa: `curl -s http://127.0.0.1:9090/api/tasks/<id>` (o id vem no pedido). Contexto do projeto:
   `curl -s "http://127.0.0.1:9090/api/agent/context?project=reserva-em-dia-bots"`.
2. Trabalhe só nesta pasta. Teste antes do código quando houver código.
3. Documentação em português, em `.docs/` (um arquivo por assunto, com o cabeçalho de `.docs/INDEX.md`).
   Rode `python3 zk build && python3 zk validate` depois de mexer em `.docs/`.
4. Faça commit do que mudou (mensagem em inglês). Não faça push, deploy nem convite de bot sem pedido do Hil.
5. Para sugerir tarefas novas: `POST http://127.0.0.1:9090/api/tasks` com
   `Authorization: Bearer $(cat /etc/z-cockpit/agent-tokens/opencode.token)` e corpo
   `{"project": "reserva-em-dia-bots", "code": "10", "title": "...", "body": "objetivo e checklist", "depends_on": ["..."]}`.
   Entram como proposta; o Hil aprova.
6. Nunca grave senha, token ou chave em arquivo, log ou resposta.

O cockpit marca a tarefa como em andamento ao começar e como feita quando você termina sem erro.

## Regras deste projeto

- Bot **privado de gestão** para administradores. Não é bot público, não atende membros comuns e não responde DM.
- Sem pedido explícito do Hil, **nunca**: convidar bot, criar app no Discord, enviar mensagem, fazer deploy ou push.
- Segredos só via `zvault` ou `.env` (ignorado pelo Git). Nunca em código, log, auditoria ou resposta; `.env.example` só com nomes.
- Intents mínimos: `Intents(guilds=True)`. Sem `message_content`, `members`, `presences` ou DM no MVP.
- Nenhuma ação administrativa automática: sem cargo, ban, kick, apagar/editar mensagem ou permissão. Aprovação de rascunho não publica.
- Autorização fail-closed: allowlist vazia ou credencial ausente aborta a subida; negação é efêmera e auditada.
- Documentar em português em `.docs/`; decisão incerta fica marcada em `.docs/decisoes.md`, não preenchida com palpite.
