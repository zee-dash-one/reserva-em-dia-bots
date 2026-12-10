"""O campo `motivo` sugere os motivos comuns, sem impedir texto livre."""
from bots.reservo import bot as b


def test_common_reasons_are_suggested_and_filtered():
    assert [c.value for c in b.suggest_reasons("")] == list(b.REASONS) and len(b.REASONS) <= 25
    assert [c.value for c in b.suggest_reasons("golp")] == ["golpe ou link suspeito"]
    assert b.suggest_reasons("motivo que não está na lista") == []
