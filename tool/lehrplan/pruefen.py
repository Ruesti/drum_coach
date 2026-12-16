#!/usr/bin/env python3
"""Prüft den Set-Lehrplan (Spec §5, §6) und druckt eine Übersicht Bereich × Stufe.

Aufruf: cd tool/lehrplan && python3 pruefen.py   (Exit 1 bei Fehlern)
"""
from __future__ import annotations

import re
import sys
from collections import Counter

from modell import BEREICHE, STUFEN, Uebung
from sheetlang import check_hands, parse_kit_line

_ID = re.compile(r'^([a-z]+)\.(\d)\.([a-z0-9_]+)$')
ZEILEN_TAKTE = (4, 8, 12, 16)  # Uli, 16.12.: Zeilen dürfen länger sein
MIN_ZWISCHEN = 0.25
PFLICHT_GROOVE = {'groove.1.einstieg': 'entry', 'groove.1.rock8': 'rock8'}
BPM_MIN, BPM_MAX = 40, 240


def _pruefe_uebung(u: Uebung) -> list[str]:
    f: list[str] = []
    m = _ID.match(u.id)
    if not m or m.group(1) != u.bereich or int(m.group(2)) != u.stufe:
        f.append(f'{u.id}: ID muss <bereich>.<stufe>.<name> sein und zu Bereich/Stufe passen')
    if u.bereich not in BEREICHE:
        f.append(f'{u.id}: unbekannter Bereich {u.bereich!r}')
    if u.stufe not in STUFEN:
        f.append(f'{u.id}: unbekannte Stufe {u.stufe}')
    if not 1 <= len(u.zeilen) <= 4:
        f.append(f'{u.id}: {len(u.zeilen)} Zeilen, erlaubt sind 1–4')
    for i, z in enumerate(u.zeilen, 1):
        try:
            kl = parse_kit_line(z)
            if kl.bars not in ZEILEN_TAKTE:
                f.append(f'{u.id} Zeile {i}: {kl.bars} Takte, erlaubt sind 4, 8, 12 oder 16')
            check_hands(kl)
        except ValueError as e:
            f.append(f'{u.id} Zeile {i}: {e}')
    if not (BPM_MIN <= u.tempo_start <= u.tempo_ziel <= BPM_MAX):
        f.append(f'{u.id}: Tempo {u.tempo_start} → {u.tempo_ziel} ungültig '
                 f'(Start ≤ Ziel, {BPM_MIN}–{BPM_MAX} BPM)')
    try:
        u.klick.schlaege(4)
    except ValueError as e:
        f.append(f'{u.id}: Klick: {e}')
    return f


def pruefe(uebungen: list[Uebung], *, stufen_komplett: tuple[int, ...] = tuple(STUFEN)) -> list[str]:
    """Alle Fehler als Text `<id> [Zeile n]: …`; leere Liste = alles in Ordnung."""
    f: list[str] = []
    for id_, n in Counter(u.id for u in uebungen).items():
        if n > 1:
            f.append(f'{id_}: ID doppelt ({n}×)')
    for a, n in Counter(u.app_id for u in uebungen if u.app_id).items():
        if n > 1:
            f.append(f'app_id {a!r} doppelt ({n}×)')
    for u in uebungen:
        f.extend(_pruefe_uebung(u))
    for s in stufen_komplett:
        for b, name in BEREICHE.items():
            us = [u for u in uebungen if u.bereich == b and u.stufe == s]
            if not us:
                continue
            if not 3 <= len(us) <= 5:
                f.append(f'{name} Stufe {s}: {len(us)} Übungen, verlangt sind 3–5')
            p = sum(u.pruefung for u in us)
            if p != 1:
                f.append(f'{name} Stufe {s}: {p} Prüfübungen, verlangt ist genau eine')
    # Grooves: Kick/Snare sollen nicht nur mit dem Becken zusammenfallen (Uli, 15.12.)
    for u in uebungen:
        if u.bereich == 'groove' and u.stufe >= 2:
            z = u.zwischenanteil
            if z is None or z < MIN_ZWISCHEN:
                f.append(f'{u.id}: Zwischenschläge {0 if z is None else round(100 * z)} %, '
                         f'verlangt sind ab Stufe 2 mindestens {round(100 * MIN_ZWISCHEN)} %')
    g1 = [u for u in uebungen if u.bereich == 'groove' and u.stufe == 1]
    if 1 in stufen_komplett and g1 and sum((u.zwischenanteil or 0) > 0 for u in g1) < 2:
        f.append('Grooves Stufe 1: weniger als 2 Grooves mit Zwischenschlägen')
    if 1 in stufen_komplett and any(u.bereich == 'groove' for u in uebungen):
        ids = {u.id: u.app_id for u in uebungen}
        for id_, app in PFLICHT_GROOVE.items():
            if ids.get(id_, '—') != app:
                f.append(f'{id_} mit app_id {app!r} fehlt')
    return f


def uebersicht(uebungen: list[Uebung]) -> str:
    zeilen = [f'{"Bereich":<24}' + ''.join(f'Stufe {s:<6}' for s in STUFEN)]
    for b, name in BEREICHE.items():
        zellen = []
        for s in STUFEN:
            us = [u for u in uebungen if u.bereich == b and u.stufe == s]
            zellen.append(f'{len(us)} ({sum(u.messbar for u in us)} m)'.ljust(12) if us else '–'.ljust(12))
        zeilen.append(f'{name:<24}' + ''.join(zellen))
    zeilen.append('(m = messbar mit Hi-Hat, Snare, Kick)')
    return '\n'.join(zeilen)


def main() -> int:
    from inhalt import ALLE
    fehler = pruefe(ALLE)
    if fehler:
        print('\n'.join(fehler))
        return 1
    print(uebersicht(ALLE))
    print(f'{len(ALLE)} Übungen, keine Fehler.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
