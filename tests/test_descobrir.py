import json

from bots import descobrir


def test_lists_roles_and_text_channels_with_ids_and_never_the_token():
    seen = []

    def fetch(path, token):
        seen.append((path, token))
        if path == "/users/@me":
            return {"username": "RESERVO", "id": "42"}
        if path == "/users/@me/guilds":
            return [{"id": "1", "name": "Reserva"}]
        if path.endswith("/roles"):
            return [{"id": "10", "name": "Admin", "position": 5}, {"id": "20", "name": "Moderador", "position": 3}]
        return [{"id": "30", "name": "mod-log", "type": 0}, {"id": "31", "name": "voz", "type": 2},
                {"id": "32", "name": "Geral", "type": 4}]

    text = descobrir.describe("tok-secreto", None, fetch)
    for piece in ("RESERVO", "Reserva", "1", "Admin", "10", "Moderador", "20", "mod-log", "30"):
        assert piece in text
    assert "voz" not in text and "tok-secreto" not in text
    assert ("/guilds/1/roles", "tok-secreto") in seen


def test_without_a_server_it_says_to_invite_the_bot():
    text = descobrir.describe("t", None, lambda p, t: {"username": "x", "id": "1"} if p == "/users/@me" else [])
    assert "convide" in text.lower()
