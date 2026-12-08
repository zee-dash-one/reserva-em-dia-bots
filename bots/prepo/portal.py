"""Leitura da API pública do portal. Sem dado confiável, avisa que está fora; nunca completa por conta própria."""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass
from typing import Callable, Optional

TIMEOUT = 10
MAX_BYTES = 1_000_000


class PortalDown(Exception):
    pass


@dataclass(frozen=True)
class Edition:
    number: int
    date: str
    titles: list
    link: str


def http_get(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "prepo-bot", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read(MAX_BYTES).decode("utf-8")


class Portal:
    def __init__(self, api: str, site: str, fetch: Callable[[str], str] = http_get):
        self.api, self.site, self.fetch = api, site, fetch

    def _json(self, path: str):
        try:
            return json.loads(self.fetch(self.api + path))
        except (OSError, ValueError) as exc:
            raise PortalDown(type(exc).__name__) from None

    def listing(self) -> list:
        """[(numero, data)] das edições publicadas, da mais antiga para a mais nova."""
        data = self._json("/api/edicoes")
        try:
            return sorted((int(e["numero"]), str(e.get("data_publicacao") or "")) for e in data)
        except (TypeError, KeyError, ValueError, AttributeError):
            raise PortalDown("formato inesperado") from None

    def edition(self, number: int, date: str) -> Edition:
        data = self._json(f"/api/edicoes/{number}")
        try:
            titles = [str(n["titulo"])[:200] for n in data.get("noticias", []) if n.get("titulo")]
        except (TypeError, KeyError, AttributeError):
            raise PortalDown("formato inesperado") from None
        return Edition(number, date, titles[:10], f"{self.site}/edicao/{number}")

    def latest(self) -> Optional[Edition]:
        listing = self.listing()
        return self.edition(*listing[-1]) if listing else None
