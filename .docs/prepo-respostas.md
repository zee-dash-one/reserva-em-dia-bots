---
id: reserva-em-dia-bots.prepo-respostas
title: "Como o PREPO entende e responde (sem LLM)"
summary: "Como o PREPO reconhece emergência, assunto sensível e temas por palavras, o que responde quando não entende, onde editar os textos e como testar."
kind: guide
tags: [reserva-em-dia-bots, prepo, discord]
parent: reserva-em-dia-bots
status: stable
updated: 2026-12-10
---

# Como o PREPO entende e responde

## Contexto

O PREPO não usa inteligência artificial: reconhece palavras e responde textos prontos. Este documento é lido pelos
agentes (cockpit) e pela MALICE. Os textos e os termos não são repetidos aqui: a fonte única é
`custo-zero/produtos/reserva-em-dia/produto/prepo/temas.md`.

## Para qualquer pessoa

- Marque o @PREPO (o usuário, não o cargo) e faça a pergunta. Ele só lê o que o marca.
- Ele procura palavras conhecidas. Por isso pode não entender um jeito diferente de falar: tente com outras palavras.
- Ordem: assunto sensível, emergência, temas do dia a dia, perguntas frequentes.
- Temas: uma dica útil e o capítulo ou ebook que aprofunda o assunto (ainda em produção).
- Assunto sensível: ele responde por mensagem direta, com o CVV (188).
- Em emergência, aja sempre com segurança e cautela. Não espere o bot: Bombeiros 193, SAMU 192, Defesa Civil 199.
- Se não entender, ele diz isso e mostra esses telefones.

## Para quem mantém

- Texto ou termo: edite o `temas.md`. Vale na próxima pergunta, sem reiniciar. O cabeçalho dele explica as linhas
  `Palavras`, `Talvez`, `Junto`, `Ignorar` e `Exceto`.
- Frase que errar: primeiro entra em `tests/prepo_cenarios.py`, depois se ajusta o `temas.md`.
- Suíte no servidor: `deploy/prepo-cenarios.sh` (não posta no Discord, não reinicia nada).
- Limite conhecido: em 10/12/2026, de 15 frases nunca vistas o PREPO entendeu 4 antes do ajuste. Passar a suíte
  inteira não garante frase nova.
- Código: `bots/prepo/temas.py` (reconhecimento) e `bots/prepo/bot.py` (resposta). Mudou código: recriar o container
  do PREPO, com o "sim" do Hil.
- Índice dos capítulos dos ebooks: `custo-zero/produtos/reserva-em-dia/produto/ebooks/mapa-dos-capitulos.md`.
