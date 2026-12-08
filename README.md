# Reserva em Dia: bots do Discord

Bot **privado** de gestão para administradores do servidor do Reserva em Dia. Ajuda
a produzir e organizar conteúdo (rascunhos, pauta e resumo de metadados), sempre
de forma sugestiva: o bot propõe, o administrador decide.

## Para quem é

Administradores do servidor, autorizados por ID de usuário ou cargo e restritos a
canais permitidos. Não é bot público, não atende membros comuns e não responde DM.

## O que faz (MVP planejado)

- `/ajuda`, `/status`, `/rascunho`, `/pauta`, `/resumo`.
- Rascunhos e pauta em SQLite local; aprovação só muda status.
- Uma chamada de LLM (OpenRouter) com cota diária, cache por hash e timeout.
- Auditoria JSONL sem conteúdo sensível.

Não faz: moderação, cargos, ban/kick, apagar mensagem, publicação automática,
leitura de `message_content`.

## Estado atual

**Só documentação. Nada implementado, nada publicado, nenhum bot criado ou
convidado.** O código começa pela tarefa 10 do cockpit e roda com fakes até o Hil
liberar app, token e convite.

## Como rodar

Ainda não há código. Quando houver:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # preencher valores localmente; .env é ignorado pelo Git
python3 -m bots.gestao.app
```

Testes: `python3 -m pytest -q`.

## Documentação

Mapa completo em [`.docs/INDEX.md`](./.docs/INDEX.md). Comece por:

- [`.docs/brainstorming.md`](./.docs/brainstorming.md): ideia, público, alternativas, riscos.
- [`.docs/prd.md`](./.docs/prd.md): escopo do MVP, critérios de pronto e RFs.
- [`.docs/plano.md`](./.docs/plano.md): tarefas do MVP e dependências.
- [`.docs/regras.md`](./.docs/regras.md): regras de trabalho e limites do bot.
- [`.docs/arquitetura.md`](./.docs/arquitetura.md): módulos, fluxo e dados.
- [`.docs/decisoes.md`](./.docs/decisoes.md): decisões pendentes do Hil.

## Tarefas

As tarefas moram no cockpit (`http://127.0.0.1:9090`), não em arquivos. O histórico
antigo está em `.todo/.done/`.
