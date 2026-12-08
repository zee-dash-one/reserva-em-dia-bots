import pytest

from bots.comum import config, rights, store

BASE = {"DISCORD_TOKEN": "tok-secreto", "DISCORD_GUILD_ID": "1", "DATA_DIR": "/tmp/x"}


def test_missing_settings_stop_the_bot_and_name_only_the_variables():
    with pytest.raises(config.ConfigError) as e:
        config.reservo({"DISCORD_TOKEN": "segredo-123"})
    msg = str(e.value)
    assert "DISCORD_GUILD_ID" in msg and "ADMIN_ROLE_IDS" in msg and "MOD_CHANNEL_ID" in msg
    assert "segredo-123" not in msg


def test_ids_become_sets_and_bad_or_empty_lists_are_refused():
    env = {**BASE, "ADMIN_ROLE_IDS": "10, 11", "MOD_ROLE_IDS": "20", "MOD_CHANNEL_ID": "30"}
    cfg = config.reservo(env)
    assert cfg.admin_roles == {10, 11} and cfg.mod_roles == {20} and cfg.mod_channel == 30
    assert "tok-secreto" not in repr(cfg)
    for bad in ("", " , ", "abc"):
        with pytest.raises(config.ConfigError):
            config.reservo({**env, "ADMIN_ROLE_IDS": bad})


def test_prepo_needs_member_roles_and_has_portal_defaults():
    cfg = config.prepo({**BASE, "MEMBER_ROLE_IDS": "5"})
    assert cfg.member_roles == {5} and cfg.editions_channel is None
    assert cfg.portal_api.startswith("https://") and cfg.faq_path.endswith("prepo-faq.md")


def test_level_comes_from_roles_and_guild_ownership():
    kw = {"admin_roles": {1}, "mod_roles": {2}}
    assert rights.level([1, 2], is_owner=False, **kw) == "admin"
    assert rights.level([2], is_owner=False, **kw) == "mod"
    assert rights.level([9], is_owner=False, **kw) is None
    assert rights.level([], is_owner=True, **kw) == "admin"


def test_store_creates_its_schema_twice_without_harm(tmp_path):
    path = tmp_path / "d" / "bot.db"
    store.connect(path).close()
    db = store.connect(path)
    store.audit(db, now=1.0, actor=7, event="teste", result="ok", action_id=None)
    assert db.execute("SELECT actor, event FROM audit").fetchone()[:] == (7, "teste")
