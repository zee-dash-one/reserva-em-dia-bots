"""Roda dentro do container da MALICE: a trava está carregada e segura um comando vindo do Discord?"""
import os
import sys

from gateway.session_context import clear_session_vars, set_session_vars
from hermes_cli import plugins

plugins.discover_plugins()
# o mesmo carregamento do gateway: a trava precisa enxergar a lista de permitidos de verdade, não uma posta aqui
from hermes_cli.env_loader import load_hermes_dotenv

load_hermes_dotenv(hermes_home=os.environ.get("HERMES_HOME"))
configured = [x.strip() for x in os.environ.get("DISCORD_ALLOWED_USERS", "").split(",") if x.strip()]
if os.environ.get("DISCORD_BOT_TOKEN") and len(configured) != 1:
    print("FALHA: há token do Discord, mas DISCORD_ALLOWED_USERS não tem exatamente um ID.", file=sys.stderr)
    sys.exit(1)
if configured:
    user = configured[0]
else:                       # antes de gravar a configuração: confere só se a trava carrega e segura
    user = "1"
    os.environ["DISCORD_ALLOWED_USERS"] = user
tokens = set_session_vars(platform="discord", user_id=user)
try:
    held = plugins.resolve_pre_tool_block("terminal", {"command": "true"})
finally:
    clear_session_vars(tokens)
if held and "Só o Hil" in held:
    print("FALHA: a trava recusaria o próprio Hil.", file=sys.stderr)
    sys.exit(1)
outside = plugins.resolve_pre_tool_block("terminal", {"command": "true"})
builtin = plugins.resolve_pre_tool_block("discord_admin", {"action": "delete_message"})
if held and outside is None and builtin:
    print("trava OK: comando do Discord espera aprovação; fora do Discord só mudar o Discord fica bloqueado")
    sys.exit(0)
print("FALHA: a trava não está valendo. Não ligue o Discord.", file=sys.stderr)
sys.exit(1)
