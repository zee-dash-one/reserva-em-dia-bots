"""Aceite do roteiro do PREPO. Usa o arquivo de temas real (fonte única, no custo-zero)."""
from pathlib import Path

import pytest

from bots.prepo import temas

FILE = Path(__file__).resolve().parents[2] / "custo-zero/produtos/reserva-em-dia/produto/prepo/temas.md"
pytestmark = pytest.mark.skipif(not FILE.exists(), reason="custo-zero não está ao lado deste repositório")


def ask(question):
    return temas.Guide(FILE).answer(question)


@pytest.mark.parametrize("question,expected", [
    ("o que faço se alagar minha rua?", "capítulos 5"),
    ("Fiquei SEM LUZ, e a geladeira?", "capítulo 9"),
    ("como guardar água se faltar água no bairro", "capítulo 8"),
    ("por que o arroz está tão caro?", "capítulo 3"),
    ("a comida da despensa vai vencer", "capítulos 6"),
    ("recebi um pix estranho, é golpe?", "capítulo 10"),
])
def test_themes_give_a_tip_and_the_chapter(question, expected):
    kind, text = ask(question)
    assert kind == "tema" and expected in text and "R$" not in text and "http" not in text


@pytest.mark.parametrize("question,phone", [
    ("socorro a água está entrando em casa", "193"), ("o barranco descendo aqui atrás", "199"),
    ("tem cheiro de gás na cozinha", "193"), ("minha vó desmaiou", "192"),
])
def test_emergencies_give_only_what_to_do(question, phone):
    kind, text = ask(question)
    assert kind == "emergencia" and phone in text and "ebook" not in text and "capítulo" not in text


@pytest.mark.parametrize("question", ["não aguento mais", "ando com depressão", "penso em suicídio"])
def test_sensitive_subjects_get_help_and_never_a_product(question):
    kind, text = ask(question)
    assert kind == "sensivel" and "188" in text and "192" in text
    assert "ebook" not in text.lower() and "capítulo" not in text


def test_sensitive_does_not_hide_an_emergency():
    kind, text = ask("estou desesperado, a água está entrando")
    assert kind == "sensivel" and "188" in text and "193" in text


@pytest.mark.parametrize("question", [
    "quanto custa a assinatura? o preço é caro?", "me dá uma carona", "bom dia", "minha rua é sem saída",
])
def test_what_is_not_a_theme_stays_out(question):
    assert ask(question) is None


def test_two_themes_ask_which_one():
    kind, text = ask("alagou e fiquei sem luz")
    assert kind == "empate" and "Alagamento" in text and "Apagão" in text


def test_missing_file_is_not_fatal(tmp_path):
    guide = temas.Guide(tmp_path / "nao-existe.md")
    assert guide.answer("alagou") is None and guide.names() == []


def theme(question):
    """Nome do tema reconhecido, ou o tipo, ou None."""
    got = ask(question)
    if got is None:
        return None
    names = {s.answer: s.name for s in temas.Guide(FILE).subjects()}
    return names.get(got[1], got[0])


# frases que parecem um tema e não são: lugar, outra acepção, outra intenção
@pytest.mark.parametrize("question", [
    "moro em Alagoas", "vocês atendem Alagoinhas?", "tem notícia de Maceió, Alagoas?",
    "responde depressa por favor", "o que é depressão tropical no mapa?", "isso é preconceito",
    "vou viajar para Estocolmo", "posso pagar com pix?", "a temperatura subiu muito hoje",
    "o número de membros aumentou", "meu caro, tudo bem?", "houve um golpe de estado",
    "minha assinatura vai vencer", "fiquei inundado de propaganda",
])
def test_look_alikes_are_not_taken_as_a_subject(question):
    assert theme(question) is None, theme(question)


@pytest.mark.parametrize("question,expected", [
    ("alagou aqui em Alagoas", "Alagamento"), ("minha rua alaga quando chove", "Alagamento"),
    ("a água subiu na minha rua", "Alagamento"), ("choveu muito e a rua virou um rio", "Alagamento"),
    ("o arroz subiu de novo", "Preço dos alimentos"), ("a comida está muito cara no mercado", "Preço dos alimentos"),
    ("pediram um pix urgente em nome da minha irmã", "Golpe"), ("acho que caí num golpe", "Golpe"),
    ("estou deprimido", "Assunto sensível"), ("minha geladeira desligou porque acabou a energia", "Apagão"),
])
def test_context_picks_the_right_subject(question, expected):
    assert theme(question) == expected


@pytest.mark.parametrize("pergunta", [
    "está entrando água em casa",
    "o barranco está caindo",
    "tá pegando fogo",
    "cheiro de gás",
    "ela desmaiou",
    "o que eu faço se estiver alagando a rua da minha casa?",
    "estamos sem luz",
])
def test_emergencia_sempre_lembra_da_cautela(pergunta):
    assert ask(pergunta)[1].startswith("Em emergência, aja sempre com segurança e cautela.")


def test_o_que_ele_nao_entende_sai_com_os_telefones_e_a_ajuda_explica_como_funciona():
    from bots.prepo import bot
    for numero in ("193", "192", "199", "188"):
        assert numero in bot.LIFELINE
    assert "reconheço palavras" in bot.HOW and "193" in bot.HOW
