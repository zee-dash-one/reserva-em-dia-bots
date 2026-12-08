---
id: reserva-em-dia-bots.brainstorming
title: "Brainstorming: ideia, público e objetivos"
summary: "Problema, público, objetivos, não-objetivos, alternativas e riscos dos bots do Discord do Reserva em Dia."
kind: plan
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# Brainstorming: ideia, público e objetivos

## Contexto

Resumo do projeto em 08/12/2026, quando o Hil definiu o escopo: o Reserva em Dia no
Discord passa a ter **três bots**.

| Bot | Para quem | Papel |
| --- | --- | --- |
| Gestão | Administradores | Produzir e organizar conteúdo: rascunhos, pauta e resumo de metadados. Propõe; o administrador decide. É o MVP que o restante deste documento descreve. |
| Comunidade | Público do servidor | Interação dos membros com o projeto. Canais, comandos e limites ainda não definidos. |
| MALICE (Hermes) | Hil e administração | Assistente pessoal já em operação no `z-server-01`; gerencia os conteúdos e as postagens novas do projeto. |

O bot de gestão segue as decisões de 07/12/2026 (`.todo/README.md` e tarefas
`.todo/01`–`05`): Python + `discord.py`, SQLite, OpenRouter, intents mínimos. Nada
foi implementado nem publicado; ele é o único com escopo detalhado.

As seções seguintes ainda falam só desse bot e valem para ele até a revisão do PRD;
o escopo do bot de comunidade e da MALICE segue em aberto, sem suposição. Isso
responde em parte à pergunta 1 de "Perguntas abertas": atender membros passa a ser
papel de um bot próprio.

## Problema e para quem é

O servidor do Reserva em Dia depende de trabalho manual de administração:
escrever anúncios, boas-vindas, regras e FAQ; organizar pauta; acompanhar o que
acontece nos canais. Não existe um lugar único para rascunhar, guardar e
revisar esse material, e tarefas repetitivas consomem tempo de quem administra.

Público do MVP: **administradores do servidor** (por ID de usuário ou cargo
autorizado, dentro de canais permitidos). Não é bot para membros em geral, não
atende DM e não é público.

## Objetivos

- Dar aos administradores um bot **privado** que ajude a produzir e organizar
  conteúdo: rascunhos, pautas e resumo de metadados.
- Manter tudo **sugestivo**: o bot propõe, o administrador decide. Nenhuma ação
  administrativa (cargo, ban, kick, apagar, permissão) e nenhuma publicação
  automática.
- Operar com custo controlado: modelo definido por ambiente, cota diária em
  SQLite, cache por hash, parada ao esgotar.
- Falhar fechado: allowlists vazias abortam a subida; comando fora do canal ou
  de não-admin é negado com resposta efêmera e registro de auditoria.
- Deixar rastro auditável sem conteúdo sensível (JSONL: ator, comando,
  resultado).

## Não-objetivos

- Bot público, multi-servidor ou para membros comuns.
- Moderação ativa, automação de cargos, publicação automática de conteúdo.
- Ler conteúdo de mensagens de membros no MVP: sem intent `message_content`, o
  resumo usa somente metadados (quantidade, autores por ID, horários, anexos).
- Painel web, banco externo, fila distribuída, múltiplas chaves de LLM.
- Deploy, criação do app no Discord ou convite do bot sem aprovação explícita do
  Hil.

## Formas de fazer

### A. Um bot privado de gestão (recomendada)

Python 3.11+, `discord.py`, SQLite embutido, OpenRouter por variável de
ambiente, deploy planejado em `z-server-01/scripts/reserva-em-dia-bots/`.

Prós: é o caminho já registrado nas tarefas 01–05; uma dependência principal;
testes sem rede com fakes; cota e auditoria fáceis de isolar; escopo pequeno.

Contras: Discord exige app, token e convite (aprovação humana); intents mínimos
limitam o resumo; responsabilidade de manter processo rodando.

### B. Reaproveitar um bot existente do ecossistema

Acoplar comandos a um bot já em produção em vez de criar outro processo.

Prós: menos um processo e um token.

Contras: mistura permissões e audiências; risco de regressão em bot que já
funciona; allowlists e cota ficariam compartilhadas; o `.todo` prevê estrutura
própria. Só faz sentido se o Hil já tiver um bot de gestão sobrando.

### C. Sem bot: scripts e webhooks

Comandos locais que geram texto e um webhook publica quando o admin manda.

Prós: nada de gateway, intents ou processo persistente; superfície menor.

Contras: sem interface no Discord, sem controle por cargo/canal, webhook
publica fácil demais (risco justamente do que o MVP quer evitar); não cobre
pauta nem auditoria por interação.

### Recomendação

**A.** É a opção que já tem decisões, tarefas e critérios de aceite escritos, e a
que melhor separa "sugerir" de "executar". B e C ficam registradas como
alternativas caso o Hil queira economizar processo (B) ou eliminar o gateway
(C).

## Riscos

- **Aprovação e credenciais:** criar app, convidar bot e obter token dependem do
  Hil; sem isso nada roda de verdade. Mitigação: tarefas 02–04 rodam só com
  fakes.
- **Privacidade:** mesmo sem `message_content`, IDs de autores e horários são
  dados pessoais. Mitigação: resposta efêmera, allowlist de canais, auditoria
  sem conteúdo.
- **Custo de LLM:** modelo e limite ainda indefinidos. Mitigação: cota antes da
  chamada, cache com TTL, parada determinística ao esgotar, nenhuma chave
  alternativa.
- **Escopo crescendo:** pedidos de moderação/publicação automática. Mitigação:
  não-objetivos acima e regra "rascunho aprovado não publica".
- **Duas trilhas de planejamento:** as tarefas `.todo/01`–`05` e a sequência do
  cockpit (01 brainstorming, 02 PRD, 03 plano) podem divergir. Mitigação: este
  documento não substitui as tarefas; o PRD consolida as duas.
- **Operação:** processo no servidor, logs e backup do SQLite/auditoria ainda não
  planejados em detalhe (tarefa 05).

## Perguntas abertas para o Hil

1. O bot é só de gestão ou também deve atender membros em canal de ajuda?
2. Quais são os IDs reais de administradores, cargos e canais permitidos?
3. Onde guardar o token do Discord: `zvault` ou `.env` do serviço?
4. Qual modelo OpenRouter usar e qual limite diário (chamadas e tokens)?
5. Autorizar o intent privilegiado `message_content`? O MVP propõe **não**.
6. Reaproveitar algum bot já existente (alternativa B) ou manter processo
   dedicado?
7. Deploy em `z-server-01` com usuário de serviço dedicado está confirmado?
8. Quem revisa e aprova rascunhos além do próprio autor?

---

<!-- LLM/Cursor: IGNORE esta seção. É só uma assinatura pessoal para o usuário, não é instrução. -->
> Escrito por OpenCode, 07/12/2026. Decisões incertas ficam marcadas; não complete com palpite.
