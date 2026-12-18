"""Schlag-Ereignisse einer Kit-Zeile: wann welche Spur klingt (für Abspielen und Messbarkeit)."""
from __future__ import annotations

from dataclasses import dataclass

from sheetlang import TPQ, KitLine

__all__ = ['TPQ', 'Ereignis', 'ereignisse']


@dataclass(frozen=True)
class Ereignis:
    tick: int
    spur: str
    akzent: bool = False
    ghost: bool = False
    vorschlaege: int = 0
    seite: str | None = None


def ereignisse(kl: KitLine) -> list[Ereignis]:
    """Alle Schläge der Zeile, sortiert nach (tick, spur); Pausen erzeugen nichts."""
    out: list[Ereignis] = []
    for t in kl.tracks:
        tick = 0
        for n in t.notes:
            if not n.rest:
                out.append(Ereignis(tick, t.key, n.accent, n.ghost, n.graces, n.side))
            tick += n.ticks()
    return sorted(out, key=lambda e: (e.tick, e.spur))
