"""Roda dentro do container da MALICE: a trava está carregada e segura um comando vindo do Discord?"""
import os
import sys

from gateway.session_context import clear_session_vars, set_session_vars
from hermes_cli import plugins

plugins.discover_plugins()
user = os.environ.get("RESERVA_CHECK_USER", "0")
os.environ["DISCORD_ALLOWED_USERS"] = user
tokens = set_session_vars(platform="discord", user_id=user)
try:
    held = plugins.resolve_pre_tool_block("terminal", {"command": "true"})
    stranger = None
finally:
    clear_session_vars(tokens)
outside = plugins.resolve_pre_tool_block("terminal", {"command": "true"})
if held and outside is None:
    print("trava OK: comando do Discord espera aprovação; fora do Discord nada muda")
    sys.exit(0)
print("FALHA: a trava não está valendo. Não ligue o Discord.", file=sys.stderr)
sys.exit(1)
