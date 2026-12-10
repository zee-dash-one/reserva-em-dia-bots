#!/bin/sh
# Roda a suíte de cenários dentro do PREPO que está no ar (não reinicia nem posta nada).
cd "$(dirname "$0")/.." && sudo docker exec -i -e PYTHONDONTWRITEBYTECODE=1 reserva-bots-prepo-1 python - < tests/prepo_cenarios.py
