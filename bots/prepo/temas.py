"""Reconhece o assunto de uma pergunta por termos, sem LLM. Os temas e os textos vêm de um arquivo (fonte única).

Ordem: sensível, emergência, tema. Quem chama cai no FAQ quando `answer` devolve None."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from bots.prepo.faq import norm

log = logging.getLogger("prepo")


@dataclass(frozen=True)
class Subject:
    name: str
    kind: str                 # sensivel | emergencia | tema
    words: tuple              # valem sozinhos
    maybe: tuple              # ambíguos: só valem se houver um termo de `along`
    along: tuple
    ignore: tuple             # expressões retiradas da frase antes de procurar ("golpe de estado")
    unless: tuple             # a frase é de outro assunto: o tema nem é considerado
    answer: str


def _pattern(term: str) -> str:
    """`alag*` casa o começo da palavra; o resto casa palavra ou frase inteira."""
    start = term.endswith("*")
    return r"(?<!\S)" + re.escape(norm(term)) + ("" if start else r"(?!\S)")


def _hits(terms, question: str) -> int:
    return sum(1 for t in terms if re.search(_pattern(t), question))


def _score(subject: Subject, question: str) -> int:
    for term in subject.ignore:
        question = re.sub(_pattern(term), " ", question)
    if _hits(subject.unless, question):
        return 0
    weak = _hits(subject.maybe, question) if _hits(subject.along, question) else 0
    return _hits(subject.words, question) + weak


def parse(text: str) -> list:
    found = []
    for block in re.split(r"(?m)^## ", text)[1:]:
        title, _, rest = block.partition("\n")
        meta, lines = {}, []
        for line in rest.strip().splitlines():
            key, sep, value = line.partition(":")
            if sep and key in ("Tipo", "Categoria", "Palavras", "Talvez", "Junto", "Ignorar", "Exceto"):
                meta[key] = value.strip()
            elif line.strip():
                lines.append(line.strip())
        terms = lambda key: tuple(t.strip() for t in meta.get(key, "").split(",") if t.strip())
        if meta.get("Tipo") in ("sensivel", "emergencia", "tema") and lines:
            found.append(Subject(title.strip(), meta["Tipo"], terms("Palavras"), terms("Talvez"), terms("Junto"),
                                 terms("Ignorar"), terms("Exceto"), "\n".join(lines)))
    return found


class Guide:
    def __init__(self, path):
        self.path, self._stamp, self._subjects = Path(path), None, []

    def subjects(self) -> list:
        try:
            stamp = self.path.stat().st_mtime_ns
            if stamp != self._stamp:
                self._subjects, self._stamp = parse(self.path.read_text(encoding="utf-8")), stamp
        except OSError as exc:
            log.error("sem o arquivo de temas (%s): o PREPO fica só com o FAQ", type(exc).__name__)
        return self._subjects

    def names(self) -> list:
        return [s.name for s in self.subjects() if s.kind == "tema"]

    def answer(self, question: str) -> Optional[tuple]:
        """(tipo, texto) ou None. Tipo: sensivel, emergencia, tema ou empate."""
        q = norm(question)
        scored = [(s, _score(s, q)) for s in self.subjects()]
        scored = [(s, n) for s, n in scored if n]
        sensitive = [s.answer for s, _ in scored if s.kind == "sensivel"]
        urgent = [s.answer for s, _ in scored if s.kind == "emergencia"]
        if sensitive:
            return "sensivel", "\n\n".join(sensitive + urgent)
        if urgent:
            return "emergencia", "\n\n".join(urgent)
        if not scored:
            return None
        best = max(n for _, n in scored)
        top = [s for s, n in scored if n == best]
        if len(top) > 1:
            return "empate", ("Sua pergunta toca em " + " e ".join(f"**{s.name}**" for s in top) +
                              ". Qual deles? Pergunte de novo citando um.")
        return "tema", top[0].answer
