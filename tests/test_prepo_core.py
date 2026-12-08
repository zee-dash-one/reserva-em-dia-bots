import asyncio
import json

import pytest

from bots.comum import store
from bots.comum.config import ROOT
from bots.prepo import faq, portal, watcher

FAQ = ROOT / ".docs" / "prepo-faq.md"


@pytest.mark.parametrize("question,title", [
    ("quanto custa a assinatura?", "Quanto custa a assinatura"),
    ("PLANOS", "Quanto custa a assinatura"),
    ("isso é um canal de alerta de enchente?", "Isto é um canal de alerta"),
    ("o ebook dá acesso de membro ao discord?", "Quem é membro"),
    ("por onde começar?", "Por onde começo"),
    ("o que é o reserva em dia", "O que é o Reserva em Dia"),
])
def test_common_questions_find_their_answer(question, title):
    assert faq.Base(FAQ).search(question).title == title


@pytest.mark.parametrize("question", ["qual a capital da França?", "", "oi", "bom dia pessoal"])
def test_unknown_questions_get_no_guess(question):
    assert faq.Base(FAQ).search(question) is None


def test_the_base_is_read_again_when_the_file_changes(tmp_path):
    path = tmp_path / "faq.md"
    path.write_text("---\nid: x\n---\n\n## Contexto\n\nnão é assunto\n\n## Água\n\nPalavras: água, galão\n\nGuarde água.\n")
    base = faq.Base(path)
    assert [t.title for t in base.topics()] == ["Água"] and base.search("galão").answer == "Guarde água."
    path.write_text("## Comida\n\nPalavras: arroz\n\nArroz.\n")
    import os
    os.utime(path, (9_999_999_999, 9_999_999_999))
    assert [t.title for t in base.topics()] == ["Comida"]


def look(db, p, send):
    async def post(edition):
        send(edition)
    asyncio.run(watcher.announce(db, p, post))


def fake_fetch(editions, details=None):
    def fetch(url):
        if url.endswith("/api/edicoes"):
            if isinstance(editions, Exception):
                raise editions
            return json.dumps(editions)
        n = int(url.rsplit("/", 1)[1])
        return json.dumps((details or {}).get(n, {"numero": n, "noticias": [{"titulo": f"Manchete {n}"}]}))
    return fetch


def test_latest_edition_with_titles_and_link():
    p = portal.Portal("https://api", "https://site", fake_fetch([{"numero": 1, "data_publicacao": "2026-12-01"},
                                                                {"numero": 2, "data_publicacao": "2026-12-05"}]))
    ed = p.latest()
    assert ed.number == 2 and ed.titles == ["Manchete 2"] and ed.link == "https://site/edicao/2"
    assert portal.Portal("https://api", "https://site", fake_fetch([])).latest() is None


@pytest.mark.parametrize("answer", [OSError("fora"), {"erro": "x"}, [{"sem": "numero"}]])
def test_portal_trouble_is_reported_not_guessed(answer):
    with pytest.raises(portal.PortalDown):
        portal.Portal("https://api", "https://site", fake_fetch(answer)).latest()


def test_only_editions_published_after_the_first_look_are_announced_once(tmp_path):
    db = store.connect(tmp_path / "p.db")
    listing = [{"numero": 3, "data_publicacao": "2026-12-01"}]
    p = portal.Portal("https://api", "https://site", fake_fetch(listing))
    sent = []
    look(db, p, sent.append)                      # primeira olhada: não repete o passado
    assert sent == []
    listing += [{"numero": 4, "data_publicacao": "2026-12-08"}, {"numero": 5, "data_publicacao": "2026-12-09"}]
    look(db, p, sent.append)
    look(db, p, sent.append)
    assert [e.number for e in sent] == [4, 5]


def test_a_failed_post_is_retried_later(tmp_path):
    db = store.connect(tmp_path / "p.db")
    listing = []
    p = portal.Portal("https://api", "https://site", fake_fetch(listing))
    look(db, p, lambda e: None)
    listing.append({"numero": 1, "data_publicacao": "2026-12-08"})
    def broken(e):
        raise RuntimeError("sem permissão")
    with pytest.raises(RuntimeError):
        look(db, p, broken)
    sent = []
    look(db, p, sent.append)
    assert [e.number for e in sent] == [1]
