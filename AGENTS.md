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

## Documentação dos bots e a MALICE

Mudou comando, comportamento ou documento de qualquer bot: atualize o `.docs/` (é a base de conhecimento que o
cockpit mostra aos agentes) e rode `sudo deploy/malice.sh --treinar`, para a MALICE aprender. O Hil autorizou esse
treino como padrão em 10/12/2026: ele não reinicia nada. Documento novo que ela deva saber entra no `treinar()`.

## Regras deste projeto

Três bots: **MALICE** (só o Hil), **RESERVO** (moderação com confirmação) e **PREPO** (dúvidas e boas-vindas).
Leia `.docs/prd.md` e `.docs/regras.md` antes de mudar código.

- Sem pedido explícito do Hil, **nunca**: convidar bot, criar app no Discord, enviar mensagem, subir container,
  reiniciar a MALICE, implantar ou fazer push.
- Segredos só em `/etc/reserva-bots/<bot>.env`. Nunca em código, log, registro ou resposta; `.env.example` só com nomes.
- Sem intents privilegiados no RESERVO e no PREPO. Nenhuma punição sem confirmação humana.
- Falha fechada: configuração ou credencial ausente impede a subida; dúvida de direito nega.
- Documentar em português em `.docs/`; decisão incerta vai para `.docs/decisoes.md`, não vira palpite.
