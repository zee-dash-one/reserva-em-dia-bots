"""Base de perguntas do PREPO: seções `##` de um arquivo markdown. Sem resposta clara, não responde."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

STOP = {"que", "como", "para", "por", "com", "uma", "dos", "das", "isso", "isto", "este", "esta", "quem", "qual",
        "onde", "reserva", "dia", "canal"}
THRESHOLD = 2


@dataclass(frozen=True)
class Topic:
    title: str
    words: tuple
    answer: str


def norm(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z0-9]+", plain))


def parse(text: str) -> list:
    topics = []
    for block in re.split(r"(?m)^## ", text)[1:]:
        title, _, rest = block.partition("\n")
        if title.strip() == "Contexto":
            continue
        words: tuple = ()
        lines = []
        for line in rest.strip().splitlines():
            if line.startswith("Palavras:"):
                words = tuple(w.strip() for w in line[len("Palavras:"):].split(",") if w.strip())
            else:
                lines.append(line)
        # junta as linhas quebradas do markdown em parágrafos
        answer = "\n\n".join(" ".join(p.split()) for p in "\n".join(lines).split("\n\n") if p.strip())
        if answer:
            topics.append(Topic(title.strip(), words, answer))
    return topics


class Base:
    def __init__(self, path):
        self.path, self._stamp, self._topics = Path(path), None, []

    def topics(self) -> list:
        stamp = self.path.stat().st_mtime_ns
        if stamp != self._stamp:
            self._topics, self._stamp = parse(self.path.read_text(encoding="utf-8")), stamp
        return self._topics

    def get(self, title: str) -> Optional[Topic]:
        return next((t for t in self.topics() if norm(t.title) == norm(title)), None)

    def search(self, question: str) -> Optional[Topic]:
        q = f" {norm(question)} "
        words = set(q.split())
        best, score = None, 0
        for topic in self.topics():
            points = sum(1 + len(norm(w).split()) for w in topic.words if f" {norm(w)} " in q)
            if f" {norm(topic.title)} " in q:
                points += 5
            points += len({w for w in norm(topic.title).split() if len(w) > 2 and w not in STOP} & words)
            if points > score:
                best, score = topic, points
        return best if score >= THRESHOLD else None
