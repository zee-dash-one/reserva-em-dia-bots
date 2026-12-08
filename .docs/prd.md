---
id: reserva-em-dia-bots.prd
title: "PRD: o que o MVP entrega"
summary: "Requisitos do MVP dos bots do Discord: escopo, critérios de pronto, RF numerados, segurança e dados, arquitetura e decisões pendentes do Hil."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-07
---

# PRD: o que o MVP entrega

Consolida .docs/brainstorming.md e as tarefas .todo/01–05. Onde os dois
divergirem, este PRD vale; o brainstorming segue como registro da ideia.

## Contexto

O projeto entrega **três bots** do Discord, cada um com função distinta:

- **MALICE** — bot pessoal do Hil e administradores. Gestão privada, rascunhos, pauta, resumos, comandos de admin.
- **RESERVADO** — auxilia ADMs e Moderadores a gerir o canal. Ferramentas de moderação assistida, organização, logs, nenhum poder automático.
- **PREPO** — auxílio e interação com assinantes. Respostas a dúvidas, onboarding, conteúdo exclusivo, sem ação administrativa.

Nenhum bot executa ação administrativa automática (cargo, ban, kick, apagar/editar mensagem, permissão) nem publica sozinho. Aprovação de rascunho não publica. MVP roda com fakes até o Hil liberar apps, tokens e convites.

## Escopo do MVP

Entra:

- Configuração por ambiente com allowlists de usuários, cargos e canais (por bot).
- Autorização fail-closed e respostas efêmeras.
- **MALICE:** comandos /ajuda, /status, /rascunho, /pauta, /resumo.
- **RESERVADO:** comandos /modlog, /silenciar, /avisar, /limpar, /relatorio (ações assistidas, sem execução automática).
- **PREPO:** comandos /ajuda, /faq, /conteudo, /onboarding, /perfil (interação com assinantes).
- Rascunhos e pauta em SQLite local; aprovação só muda status.
- Uma única chamada de LLM (OpenRouter) com cota diária, cache por hash e timeout.
- Auditoria JSONL sem conteúdo sensível.
- Testes sem rede e documentação operacional/de deploy (planejada).

Fica de fora (não-objetivos):

- Bot público único, multi-servidor, DM ou atendimento a membros comuns (exceto PREPO em canal permitido).
- Moderação automática, cargos, ban/kick, apagar mensagem, permissões automáticas.
- Publicação automática de qualquer conteúdo, inclusive rascunho aprovado.
- Leitura de message_content: o resumo usa só metadados.
- Painel web, banco externo, fila, múltiplas chaves de LLM.
- Deploy real, criação dos apps no Discord ou convite dos bots.

## Critérios de pronto

1. python3 -m pytest -q verde e python3 -m compileall -q bots sem erro.
2. Allowlist vazia de usuários, cargos ou canais **aborta** a subida; token e
   chave ausentes também (por bot).
3. Nenhum segredo versionado: grep -R por token/chave fora de .env.example
   não encontra valor.
4. app.py de cada bot não conecta ao Discord ao ser importado; testes usam fakes.
5. Cota esgotada prova **zero** chamada HTTP; nenhum fallback de chave/conta.
6. Nenhum comando chama edit, delete, ban, kick, add_roles ou edição de
   permissão; toda resposta é efêmera; nenhum resumo é publicado sozinho.
7. Documentação: README.md, .docs/regras.md, .docs/arquitetura.md,
   .docs/design.md, .docs/permissoes.md, .docs/deploy.md,
   .docs/limites.md existem e não se contradizem.

## Requisitos funcionais

Numeração estável; cada RF vira teste na tarefa correspondente.

### Comuns aos três bots

- **RF-01 Configuração.** Ler .env/ambiente; converter ADMIN_USER_IDS,
  ADMIN_ROLE_IDS, ALLOWED_CHANNEL_IDS, SUMMARY_CHANNEL_IDS (conforme bot)
  em set[int]; abortar na subida se qualquer allowlist obrigatória ou credencial
  faltar; nunca imprimir valores.
- **RF-02 Autorização.** Decorator admin_only (MALICE/RESERVADO) ou assinante_only (PREPO):
  exige usuário em ADMIN_USER_IDS ou cargo em ADMIN_ROLE_IDS **e** canal em
  ALLOWED_CHANNEL_IDS (MALICE/RESERVADO); PREPO exige assinante verificado e canal permitido.
  Negação é efêmera, genérica e auditada.
- **RF-03 Intents.** Intents(guilds=True) apenas; message_content,
  members, presences e DMs desligados (exceto PREPO pode ter message_content=True se necessário para FAQ).
- **RF-10 LLM.** Um único caminho chat(messages, *, purpose) contra
  OPENROUTER_BASE_URL; model vem de OPENROUTER_MODEL; timeout de
  LLM_TIMEOUT_SECONDS; uma tentativa em erro transitório; sem fallback.
- **RF-11 Cota.** SQLite por dia (data, chamadas, tokens_in, tokens_out,
  custo), verificada antes da chamada; ao atingir limite, QuotaExhausted
  vira mensagem determinística "limite diário atingido" sem nova tentativa;
  registrar usage quando fornecido, None caso contrário, nunca inventar.
- **RF-12 Cache.** Em memória, TTL de CACHE_TTL_SECONDS, chave = hash de
  messages + modelo; nunca guardar conteúdo de mensagem de membro, token ou
  configuração privada.
- **RF-13 Auditoria.** JSONL append-only em AUDIT_LOG_PATH com timestamp,
  actor_id, comando, alvo_id quando aplicável, resultado; sem conteúdo de
  mensagem, token ou configuração.

### MALICE (gestão privada)

- **RF-04 /ajuda.** Lista comandos e regras de uso; determinístico, sem LLM.
- **RF-05 /status.** Estado do bot, modelo configurado (sem chave), cota do dia
  e horário; sem IDs de terceiros nem conteúdo de canal; sem LLM.
- **RF-06 /rascunho <tipo> <texto>.** Tipos anuncio, boas-vindas, regras,
  faq, comunicado; grava em SQLite com status='rascunho', autor e
  timestamp; resposta efêmera. Polimento por LLM, se usado, mantém rascunho.
- **RF-07 /rascunho aprovar <id>.** Admin muda status para aprovado; **não
  publica**.
- **RF-08 /pauta adicionar <titulo> e /pauta lista.** Fila em SQLite,
  resposta efêmera; temas recorrentes por normalização/contagem determinística;
  LLM só agrupa, dentro da cota.
- **RF-09 /resumo [canal].** Lê no máximo N mensagens recentes apenas de
  SUMMARY_CHANNEL_IDS (subconjunto de ALLOWED_CHANNEL_IDS); resume
  metadados (quantidade, autores por ID, intervalo, anexos); efêmero; nega canal
  fora da allowlist; nunca publica.

### RESERVADO (moderação assistida)

- **RF-14 /modlog <usuario> [dias].** Lista ações de moderação registradas em
  auditoria para o usuário; resposta efêmera; só admin/moderador.
- **RF-15 /silenciar <usuario> <duracao> <motivo>.** Gera rascunho de ação
  (timeout) com detalhes; **não executa**; admin aprova via /modlog aprovar <id>.
- **RF-16 /avisar <usuario> <motivo>.** Registra aviso formal em auditoria;
  resposta efêmera ao moderador; notifica usuário por DM se permitido.
- **RF-17 /limpar <canal> <quantidade> <filtro?>.** Lista mensagens candidatas
  a remoção (filtro por usuário, palavra, anexo); **não apaga**; admin aprova.
- **RF-18 /relatorio [periodo].** Resumo de atividade de moderação: avisos,
  silêncios, limpezas, por moderador; efêmero.

### PREPO (assinantes)

- **RF-19 /faq [termo].** Busca em base de conhecimento (SQLite/JSON) e
  responde; LLM só se não houver match exato, dentro da cota.
- **RF-20 /conteudo <categoria>.** Entrega conteúdo exclusivo (links, arquivos,
  textos) por categoria; verifica assinatura ativa; resposta efêmera.
- **RF-21 /onboarding.** Fluxo guiado para novo assinante: boas-vindas, regras,
  links úteis, primeiro conteúdo; determinístico.
- **RF-22 /perfil.** Mostra status da assinatura, histórico de comandos,
  preferências; só o próprio usuário vê.

## Requisitos de segurança e de dados

- **Fail-closed:** allowlist vazia, credencial ausente ou canal não autorizado
  resultam em aborto/negação, nunca em permissão implícita (por bot).
- **Segredos só por ambiente/cofre:** .env ignorado pelo Git; .env.example
  só com chaves; token/chave via zvault ou .env do serviço; proibido gravar
  segredo em código, log, auditoria ou resposta.
- **Minimização de dados:** sem message_content (exceto PREPO se aprovado);
  auditoria sem conteúdo; resposta efêmera por padrão; IDs de autores só no
  resumo ao admin solicitante.
- **Sem poder administrativo automático:** os bots não têm código que altere
  cargos, permissões, mensagens ou membros sem aprovação humana explícita.
- **Operação:** SQLite e auditoria são dados locais; backup e retenção ficam
  documentados antes de qualquer deploy (tarefa 05).

## Arquitetura proposta

Python 3.11+, discord.py, SQLite embutido, OpenRouter por ambiente.
Estrutura por bot em bots/malice/, bots/reservado/, bots/prepo/ com
módulos compartilhados em bots/_shared/ (config, auth, llm, quota,
audit, db). Processo único por bot; deploy planejado em
z-server-01/scripts/reserva-em-dia-bots/ com usuários de serviço dedicados —
apenas planejado.

## Decisões que dependem do Hil

1. Bot só de gestão ou também atende membros em canal de ajuda? (PREPO cobre isso)
2. IDs reais de administradores, moderadores, assinantes, cargos e canais permitidos (por bot).
3. Onde guardar os tokens dos 3 bots: zvault ou .env de cada serviço?
4. Modelo OpenRouter (OPENROUTER_MODEL) e limite diário de chamadas/tokens (por bot ou global?).
5. Autorizar intent privilegiado message_content para PREPO?
6. Processo dedicado por bot ou container compartilhado?
7. Deploy em z-server-01 com usuários de serviço dedicados está confirmado?
8. Quem revisa/aprova rascunhos além do próprio autor? (MALICE)
9. Critérios para ação de moderação assistida virar execução? (RESERVADO)
10. Base de conhecimento inicial do FAQ e categorias de conteúdo exclusivo. (PREPO)
11. Aprovação final para criar apps no Discord, convidar bots e fazer deploy.

---

<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. Consolida brainstorming e .todo/01–05; decisões incertas ficam marcadas, não preenchidas com palpite. Atualizado em 08/12/2026 para arquitetura de 3 bots (MALICE, RESERVADO, PREPO).
