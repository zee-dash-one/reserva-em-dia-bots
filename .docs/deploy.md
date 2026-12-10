---
id: reserva-em-dia-bots.deploy
title: "Implantação: do token ao bot no ar"
summary: "Passo a passo do Hil e do agente para colocar MALICE, RESERVO e PREPO no ar, com permissões, links de convite e roteiro de aceite."
kind: runbook
tags: [reserva-em-dia-bots]
parent: reserva-em-dia-bots
status: stable
updated: 2026-12-08
---

# Implantação: do token ao bot no ar

## Contexto

O código está pronto e testado sem rede. Falta o que só o Hil pode fazer (portal do Discord e tokens) e o que
exige o "sim" dele (containers e reinício da MALICE). Rode os comandos na pasta do projeto.

## 1. No portal do Discord

Em cada app, aba **Bot**:

- **MALICE:** ligar **Message Content Intent** (o conector dela exige). Desligar **Public Bot**.
- **RESERVO** e **PREPO:** nenhum intent privilegiado. Desligar **Public Bot**.

Convide cada um trocando `APP_ID` pelo ID do app (aba General Information):

| Bot | Link |
| --- | --- |
| RESERVO | `https://discord.com/oauth2/authorize?client_id=APP_ID&scope=bot+applications.commands&permissions=1099511720966` |
| PREPO | `https://discord.com/oauth2/authorize?client_id=APP_ID&scope=bot+applications.commands&permissions=84992` |
| MALICE | `https://discord.com/oauth2/authorize?client_id=APP_ID&scope=bot+applications.commands&permissions=309506305040` |

Depois, em **Configurações do servidor → Cargos**: o cargo do RESERVO fica acima dos membros e abaixo dos
administradores e moderadores; o da MALICE fica acima dos cargos que ela vai gerenciar.

Crie um canal privado para os cartões da moderação (visível para moderadores, administradores e o RESERVO) e,
se quiser, um privado seu com a MALICE.

## 2. Tokens

Os arquivos já existem (`sudo deploy/preparar.sh` os recria sem sobrescrever):

```bash
sudo nano /etc/reserva-bots/reservo.env
sudo nano /etc/reserva-bots/prepo.env
sudo nano /etc/reserva-bots/malice.env
```

Preencha primeiro só o token de cada um. Nunca cole token em conversa.

## 3. Canais, cargos e o seu ID

```bash
sudo deploy/descobrir.sh reservo
```

Mostra o ID do servidor, dos cargos e dos canais. Complete os arquivos. Para o seu ID de usuário: Discord →
Configurações → Avançado → Modo desenvolvedor; clique com o direito no seu nome → Copiar ID. Em
`DISCORD_ALLOWED_USERS` vai **só o seu**.

## 4. Subir RESERVO e PREPO

Confira antes o [FAQ](./prepo-faq.md). Com o "sim" do Hil:

```bash
sudo docker compose -f deploy/compose.yaml up -d --build
sudo docker compose -f deploy/compose.yaml logs --tail 30
```

O log deve mostrar `RESERVO no ar` e `PREPO no ar`. Parar: `... down`. Dados em `/opt/data/reserva-bots/`
(incluir no backup do servidor).

## 5. Ligar a MALICE

Com o "sim" do Hil, porque reinicia o container dela:

```bash
sudo deploy/malice.sh --reiniciar
```

O script instala a trava, confere que ela vale e só então grava o token. Se a conferência falhar, para sem
ligar nada. Depois de atualizar a imagem da MALICE, rode `sudo deploy/malice.sh --conferir`: se falhar, rode
`--desligar` até corrigir, porque sem a trava o Discord ficaria sem confirmação. Ative a verificação em duas
etapas na sua conta do Discord.

**O gateway não sobe sozinho com o container.** É ele que mantém o Discord conectado, e o container só o
inicia sob demanda. Por isso existe o serviço do host:

```bash
sudo deploy/malice.sh --servico    # instala e liga malice-discord-gateway.service
systemctl status malice-discord-gateway
```

O serviço espera o container, sobe o gateway e o religa sozinho se cair. O vigia do CUBU (`cubu-chat-heal`)
reinicia o container quando o chat responde 502 duas vezes seguidas; o serviço volta com ele.

**Treinamento dela no Discord:** a skill `discord-reserva-em-dia` (ferramentas, o que pede o botão e 12 casos
de uso) e um bloco curto no `SOUL.md`. Para reinstalar depois de mudar o texto, sem reiniciar nada:

```bash
sudo deploy/malice.sh --treinar
```

No `config.yaml` dela, `display.show_reasoning` e `voice.auto_tts` ficam **desligados**: ligados, ela manda o
"Reasoning" e áudio no Discord.

**Ferramentas por plataforma:** no Hermes cada plataforma tem seus conjuntos de ferramentas. Para o Discord ficam
**ligados** `discord` (ler mensagens, buscar membros, abrir tópico), `discord_admin` (listar canais e cargos, fixar,
dar e tirar cargo) e o plugin `reserva_discord` (criar canal, categoria e cargo, publicar, permissões). Sem os dois
primeiros ela responde "não tenho acesso à API do Discord". Conferir e religar:

```bash
docker exec -u hermes -e HERMES_HOME=/opt/data malice-hermes /opt/hermes/.venv/bin/hermes tools list --platform discord
docker exec -u hermes -e HERMES_HOME=/opt/data malice-hermes /opt/hermes/.venv/bin/hermes tools enable discord discord_admin --platform discord
sudo systemctl restart malice-discord-gateway
```

**Resposta no canal:** `discord.auto_thread` fica `false` na config dela; ligado, cada pedido vira um tópico. Sem
tópico, em canal comum toda mensagem precisa marcar a MALICE (o **usuário**, não o cargo de mesmo nome).

O `--treinar` também anexa o FAQ (`.docs/prepo-faq.md`) à skill instalada. Mudou o FAQ, rode `--treinar` de novo.

O `/sethome` define o canal "casa" dela, e o script passa a restringir as respostas a esse canal: só use se for isso que quer.
Backups do `config.yaml` ficam em `/opt/data/config.yaml.antes-*`, dentro do container.

Depois do reinício, confira se o Discord conectou:

```bash
docker exec malice-hermes /opt/hermes/.venv/bin/hermes gateway status
docker logs --since 5m malice-hermes 2>&1 | grep -i discord
```

Pelo Discord ela pede aprovação também para ler arquivo e gravar memória: é proposital. Pelo cockpit ou pelo
terminal ela passa a **não** poder mudar o Discord com as ferramentas próprias.

## Roteiro de aceite

| Bot | Teste | Esperado |
| --- | --- | --- |
| RESERVO | `/avisar` numa conta de teste | cartão no canal; nada antes de confirmar |
| RESERVO | moderador tenta confirmar `/banir` | recusado |
| RESERVO | `/limpar` em canal de teste | lista e apaga só o listado |
| PREPO | `/faq assinatura` e `@PREPO quanto custa assinar?` | preços da base |
| PREPO | `/conteudo` sem cargo de membro | recusado |
| MALICE | pedir "quais canais existem?" | responde sem pedir aprovação |
| MALICE | pedir um comando no servidor | botão de aprovar; negar impede |
| MALICE | outra conta fala com ela | silêncio |
| MALICE | mensagem direta sua | responde |
