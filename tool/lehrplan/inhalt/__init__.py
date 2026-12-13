"""Lehrplan-Inhalte: je Bereich ein Modul mit `UEBUNGEN`; fehlende Module zählen als leer."""
from __future__ import annotations

import importlib

from modell import BEREICHE, Uebung


def _laden() -> list[Uebung]:
    out: list[Uebung] = []
    for b in BEREICHE:
        try:
            mod = importlib.import_module(f'inhalt.{b}')
        except ModuleNotFoundError as e:
            if e.name != f'inhalt.{b}':
                raise
            continue
        out.extend(mod.UEBUNGEN)
    return out


ALLE: list[Uebung] = _laden()
