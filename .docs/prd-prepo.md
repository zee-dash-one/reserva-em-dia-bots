---
id: reserva-em-dia-bots.prepo
title: "PRD do PREPO: dúvidas, boas-vindas e edições"
summary: "Comandos e menção do PREPO, níveis de acesso, de onde vêm as respostas e avisos de edição nova."
kind: plan
tags: [reserva-em-dia-bots, prd]
parent: reserva-em-dia-bots
status: draft
updated: 2026-12-08
---

# PRD do PREPO: dúvidas, boas-vindas e edições

## Contexto

Bot aberto a todos do servidor, com um nível extra para membro ativo. Sem IA: responde com o que está escrito na
[base de perguntas frequentes](./prepo-faq.md) e com o que o portal publica.

## Níveis

| Nível | Como é reconhecido | Recebe |
| --- | --- | --- |
| Visitante | está no servidor | dúvidas, como funciona, planos, edições públicas |
| Membro | cargo Essencial ou Completo | o mesmo, mais o conteúdo e as salas de membro |

O Hil dá e tira o cargo à mão até a Hotmart entrar (fase P5 do portal).

## Comandos

| RF | Comando | O que faz |
| --- | --- | --- |
| P-01 | `/ajuda` | Lista o que o bot faz e o aviso de que não é alerta oficial. |
| P-02 | `/comecar` | Roteiro de entrada: regras, salas, calculadora, quiz. |
| P-03 | `/faq termo?` | Procura na base; sem termo, lista os assuntos. |
| P-04 | `@PREPO pergunta` | Mesma busca; sem resposta boa, diz que não sabe e indica `/faq`. |
| P-05 | `/planos` | Planos e preços aprovados no PRD do portal, com o link. |
| P-06 | `/edicao` | Última edição publicada; se não houver, diz que ainda não há. |
| P-07 | `/conteudo` | Só membro: links das áreas de membro. |
| P-08 | `/meunivel` | Diz o nível reconhecido pelo cargo. |
| P-09 | automático | Quando sai edição nova no portal, publica no canal de edições. |

Respostas a comandos são visíveis só para quem pediu. A resposta à menção aparece no canal.

## Fontes

- Base: [prepo-faq.md](./prepo-faq.md), editável pela tela Conhecimento do cockpit; o bot relê sem reiniciar.
- Portal: API pública (`/api/edicoes`, `/api/capa`). Em 08/12/2026 ainda não há edição publicada.
- Nunca inventa número, preço ou data; sem fonte, não responde.

## Temas e dicas (sem LLM)

A menção e o `/faq` passam por: assunto sensível, emergência, tema, FAQ e "não sei". Os textos e termos vêm de
`custo-zero/produtos/reserva-em-dia/produto/prepo/temas.md` (fonte única, montada em `/temas`); o desenho está no
roteiro do PREPO no `custo-zero`. Tema dá uma dica e o capítulo "em produção", sem preço nem link. Sensível e
emergência não citam produto e ignoram o limite por minuto; o sensível vai por mensagem direta.

## Recepção de quem entra

Quando alguém entra no servidor, o PREPO responde ao aviso de entrada do Discord (canal de sistema, hoje
`#boas-vindas`) com um tour curto, marcando só essa pessoa. Não usa a permissão de ler a lista de membros. Para
funcionar: avisos de entrada ligados no servidor e o cargo PREPO com "Enviar mensagens" nesse canal.

## Aceite

- `/conteudo` negado a quem não tem cargo de membro.
- Pergunta fora da base recebe "não sei", sem chute.
- Com o portal fora do ar, os comandos de texto continuam e `/edicao` informa a indisponibilidade.
- A mesma edição nunca é publicada duas vezes, mesmo após reiniciar.

## Permissões do app no Discord

`View Channels`, `Send Messages`, `Embed Links`, `Read Message History`. Sem permissões de moderação.

**Suíte de cenários:** `deploy/prepo-cenarios.sh` roda as frases de `tests/prepo_cenarios.py` dentro do PREPO que está no ar, sem postar no Discord. Frase que errar entra na suíte antes do ajuste no `temas.md`.
