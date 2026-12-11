import json

import pytest

from malice.reserva_discord import admin, gate, register

HIL = "111"


def ctx(platform="discord", user=HIL, bypass=False):
    return gate.Context(platform=lambda: platform, user=lambda: user, bypass=lambda: bypass,
                        allowed=lambda: {HIL})


def decide(tool, args=None, **kw):
    return gate.decide(tool, args or {}, ctx(**kw))


@pytest.mark.parametrize("tool", ["terminal", "execute_code", "write_file", "patch", "process_manage", "read_file",
                                  "search_files", "memory", "skill_manage", "browser_exec", "computer_use",
                                  "send_message", "ferramenta_que_ainda_nao_existe", "discord_apagar_canal",
                                  "discord_apagar_cargo", "discord_permissao_canal", "discord_publicar_para_todos"])
def test_from_discord_everything_that_is_not_known_reading_or_creation_asks_hil(tool):
    out = decide(tool, {"command": "ls /"})
    assert out["action"] == "approve" and tool in out["message"]


def test_the_message_shows_what_will_run_and_each_call_needs_its_own_yes():
    first = decide("terminal", {"command": "ssh x 'rm -rf /srv'"})
    second = decide("terminal", {"command": "ssh x 'rm -rf /srv'"})
    assert "rm -rf /srv" in first["message"]
    assert first["rule_key"] != second["rule_key"]          # "sempre permitir" não vale para a próxima


@pytest.mark.parametrize("tool,args", [("web_search", {}), ("clarify", {}), ("discord_estrutura", {}),
                                       ("discord_criar_canal", {}), ("discord_publicar", {}),
                                       ("discord", {"action": "fetch_messages"}),
                                       ("discord_admin", {"action": "list_roles"})])
def test_reading_and_creating_on_discord_go_straight(tool, args):
    assert decide(tool, args) is None


@pytest.mark.parametrize("action", ["add_role", "remove_role", "delete_message", "", "novo_verbo"])
def test_builtin_discord_actions_that_change_members_or_delete_ask(action):
    assert decide("discord_admin", {"action": action})["action"] == "approve"


def test_cockpit_and_telegram_are_not_affected():
    for platform in ("", "telegram", "cli", "cron"):
        assert decide("terminal", {"command": "ls"}, platform=platform) is None


@pytest.mark.parametrize("tool", ["delegate_task", "cronjob_manage"])
def test_work_that_would_escape_the_gate_is_blocked(tool):
    assert decide(tool)["action"] == "block"


def test_approvals_switched_off_block_instead_of_running():
    assert decide("terminal", bypass=True)["action"] == "block"


def test_another_user_can_do_nothing_and_unknown_platform_blocks():
    assert decide("web_search", user="222")["action"] == "block"
    broken = gate.Context(platform=lambda: 1 / 0, user=lambda: HIL, bypass=lambda: False, allowed=lambda: {HIL})
    assert gate.decide("terminal", {}, broken)["action"] == "block"
    nobody = gate.Context(platform=lambda: "discord", user=lambda: HIL, bypass=lambda: False, allowed=lambda: set())
    assert gate.decide("web_search", {}, nobody)["action"] == "block"


class Rest:
    def __init__(self):
        self.calls = []

    def __call__(self, method, path, body=None):
        self.calls.append((method, path, body))
        if path.endswith("/roles") and method == "GET":
            return [{"id": "1", "name": "@everyone", "position": 0}]
        if path.endswith("/channels") and method == "GET":
            return [{"id": "9", "name": "Geral", "type": 4, "position": 0},
                    {"id": "8", "name": "ajuda", "type": 0, "parent_id": "9", "position": 1}]
        return {"id": "777", "name": (body or {}).get("name", "")}


def tools(platform="discord", user=HIL):
    rest = Rest()
    return admin.Tools(rest=rest, guild="5", context=ctx(platform=platform, user=user)), rest


def test_structure_groups_channels_under_categories():
    t, _ = tools()
    out = t.estrutura({})
    assert out["categorias"][0]["nome"] == "Geral" and out["categorias"][0]["canais"][0]["id"] == "8"
    # sem o aviso ela conclui que um canal privado fora do alcance dela não existe
    assert "não aparece" in out["aviso"]


def test_member_is_found_by_the_name_shown_in_the_mention():
    t, rest = tools()
    rest_calls = []
    t.rest = lambda method, path, body=None: rest_calls.append(path) or [
        {"user": {"id": "55", "username": "kurybr", "global_name": "Jorge Soares"}, "nick": None, "roles": ["1"]}]
    out = t.achar_membro({"nome": "@Jorge Soares"})
    assert out == {"membros": [{"id": "55", "usuario": "kurybr", "nome": "Jorge Soares", "cargos": ["1"]}]}
    assert rest_calls == ["/guilds/5/members/search?query=Jorge%20Soares&limit=10"]
    assert gate.decide("discord_achar_membro", {"nome": "x"}, ctx()) is None


def test_creating_is_restricted_by_default():
    t, rest = tools()
    t.criar_cargo({"nome": "Membro"})
    assert rest.calls[-1] == ("POST", "/guilds/5/roles", {"name": "Membro", "permissions": "0", "mentionable": False})
    t.criar_canal({"nome": "clube", "somente_cargo": "42"})
    overwrites = rest.calls[-1][2]["permission_overwrites"]
    assert overwrites[0] == {"id": "5", "type": 0, "deny": "1024"} and overwrites[1]["id"] == "42"
    # o bot se inclui: sem isso um canal privado fica fora do alcance dela (não ajusta, não apaga)
    assert overwrites[2]["type"] == 1 and int(overwrites[2]["allow"]) & (1 << 4) and int(overwrites[2]["allow"]) & 1024


def test_posting_never_pings_unless_it_is_the_gated_tool():
    t, rest = tools()
    t.publicar({"canal": "8", "texto": "@everyone oi"})
    assert rest.calls[-1][2]["allowed_mentions"] == {"parse": []}
    t.publicar_para_todos({"canal": "8", "texto": "@everyone oi"})
    assert rest.calls[-1][2]["allowed_mentions"] == {"parse": ["everyone"]}


def test_posting_can_mention_only_the_one_member_asked_for():
    t, rest = tools()
    t.publicar({"canal": "8", "texto": "oi @everyone", "mencionar": "55"})
    body = rest.calls[-1][2]
    assert body["content"] == "<@55> oi @everyone" and body["allowed_mentions"] == {"parse": [], "users": ["55"]}


def test_channel_permissions_never_include_administration():
    t, rest = tools()
    t.permissao_canal({"canal": "8", "cargo": "42", "permitir": ["ver", "enviar"], "negar": []})
    assert rest.calls[-1] == ("PUT", "/channels/8/permissions/42", {"type": 0, "allow": str(1024 | 2048), "deny": "0"})
    with pytest.raises(ValueError):
        t.permissao_canal({"canal": "8", "cargo": "42", "permitir": ["administrador"]})


@pytest.mark.parametrize("bad", ["8/../../x", "abc", "", None])
def test_ids_from_the_model_are_checked_before_reaching_the_url(bad):
    t, rest = tools()
    with pytest.raises(ValueError):
        t.apagar_canal({"canal": bad})
    assert rest.calls == []


def test_tools_do_nothing_outside_a_discord_conversation_with_hil():
    for kw in ({"platform": ""}, {"user": "222"}):
        t, rest = tools(**kw)
        with pytest.raises(PermissionError):
            t.criar_categoria({"nome": "x"})
        assert rest.calls == []


def test_register_adds_the_hook_and_tools_that_answer_in_json():
    hooks, added = {}, {}
    class Plugin:
        def register_hook(self, name, fn):
            hooks[name] = fn
        def register_tool(self, **kw):
            added[kw["name"]] = kw
    register(Plugin())
    assert set(hooks) == {"pre_tool_call"}
    assert set(added) == {f"discord_{n}" for n in ("estrutura", "achar_membro", "criar_categoria", "criar_canal", "criar_cargo",
                          "ajustar_canal", "publicar", "publicar_para_todos", "permissao_canal", "apagar_canal",
                          "apagar_cargo", "liberar", "encerrar_liberacao")}
    assert all(set(v["schema"]) >= {"name", "description", "parameters"} for v in added.values())
    answer = json.loads(added["discord_estrutura"]["handler"]({}))      # fora do Discord: erro, não exceção
    assert "error" in answer


@pytest.mark.parametrize("platform", ["", "cli", "telegram", "cron"])
@pytest.mark.parametrize("tool,action", [("discord_admin", "add_role"), ("discord_admin", "remove_role"),
                                         ("discord_admin", "delete_message"), ("discord_admin", "pin_message"),
                                         ("discord", "create_thread"), ("discord_admin", "")])
def test_outside_discord_the_builtin_tools_cannot_change_the_server(platform, tool, action):
    assert decide(tool, {"action": action}, platform=platform)["action"] == "block"


@pytest.mark.parametrize("tool,action", [("discord_admin", "list_roles"), ("discord", "fetch_messages")])
def test_outside_discord_reading_still_works(tool, action):
    assert decide(tool, {"action": action}, platform="") is None


# --- janela de liberação: o Hil aprova uma vez e, por N minutos, o que é reversível não pede botão

class Clock:
    now = 1000.0

    def __call__(self):
        return self.now


def windowed(minutes=10, protected=("900",)):
    clock = Clock()
    context = gate.Context(platform=lambda: "discord", user=lambda: HIL, bypass=lambda: False, allowed=lambda: {HIL},
                           window=gate.Window(clock), protected=lambda role: role in protected, guild=lambda: "5")
    if minutes:
        context.window.open(minutes)
    return context, clock


REVERSIBLE = [("discord_admin", {"action": "add_role", "guild_id": "5", "user_id": "7", "role_id": "42"}),
              ("discord_admin", {"action": "remove_role", "guild_id": "5", "user_id": "7", "role_id": "42"}),
              ("discord_permissao_canal", {"canal": "8", "cargo": "42", "permitir": ["ver"]}),
              ("discord_permissao_canal", {"canal": "8", "cargo": "5", "negar": ["ver"]})]


@pytest.mark.parametrize("tool,args", REVERSIBLE)
def test_reversible_actions_skip_the_button_only_while_the_window_is_open(tool, args):
    context, clock = windowed(10)
    assert gate.decide(tool, args, context) is None
    clock.now += 10 * 60
    assert gate.decide(tool, args, context)["action"] == "approve"
    closed, _ = windowed(0)
    assert gate.decide(tool, args, closed)["action"] == "approve"


@pytest.mark.parametrize("tool,args", [
    ("discord_apagar_canal", {"canal": "8"}), ("discord_apagar_cargo", {"cargo": "42"}),
    ("discord_publicar_para_todos", {"canal": "8", "texto": "oi"}), ("terminal", {"command": "ls"}),
    ("write_file", {}), ("memory", {}),
    ("discord_admin", {"action": "delete_message"}),
    ("discord_admin", {"action": "add_role", "guild_id": "5", "role_id": "900"}),     # Mod, Admin e bots
    ("discord_admin", {"action": "add_role", "guild_id": "6", "role_id": "42"}),      # outro servidor
    ("discord_permissao_canal", {"canal": "8", "cargo": "900"}),
    ("discord_permissao_canal", {"canal": "8", "cargo": "5", "permitir": ["ver"]}),   # abrir para todos expõe
    ("discord_liberar", {"minutos": 90}),                                            # não se renova sozinha
])
def test_the_window_never_covers_what_cannot_be_undone(tool, args):
    context, _ = windowed(90)
    assert gate.decide(tool, args, context)["action"] == "approve"


def test_if_the_role_cannot_be_checked_it_asks():
    context, _ = windowed(10)
    broken = gate.Context(**{**context.__dict__, "protected": lambda role: 1 / 0})
    assert gate.decide(*REVERSIBLE[0], broken)["action"] == "approve"


@pytest.mark.parametrize("bad", [0, 91, -1, "abc", None, 1.5, True])
def test_the_window_only_accepts_one_to_ninety_minutes(bad):
    assert decide("discord_liberar", {"minutos": bad})["action"] == "block"


def test_opening_asks_hil_and_says_what_is_covered_and_closing_is_free():
    out = decide("discord_liberar", {"minutos": 30})
    assert out["action"] == "approve" and "Godmode por 30 min" in out["message"] and "Apagar" in out["message"]
    assert decide("discord_encerrar_liberacao") is None


def test_the_tools_open_and_close_the_window_the_gate_reads():
    context, _ = windowed(0)
    t = admin.Tools(rest=Rest(), guild="5", context=context)
    assert t.liberar({"minutos": 15})["minutos"] == 15 and gate.decide(*REVERSIBLE[0], context) is None
    t.encerrar_liberacao({})
    assert gate.decide(*REVERSIBLE[0], context)["action"] == "approve"


@pytest.mark.parametrize("role,expected", [("1", False), ("2", True), ("3", True), ("4", True), ("99", True)])
def test_staff_bots_and_powerful_roles_are_protected(role, expected):
    roles = [{"id": "1", "name": "Preparado", "permissions": "0"}, {"id": "2", "name": "Mod", "permissions": "0"},
             {"id": "3", "name": "Chefia", "permissions": str(1 << 3)},
             {"id": "4", "name": "PREPO", "permissions": "0", "managed": True}]
    assert admin.protected_role(role, rest=lambda *a: roles, guild="5") is expected
