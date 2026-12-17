"""Groove MIDI Dataset (Magenta, CC BY 4.0) → Lehrplan-Kandidaten in sheetlang.

Quelle: https://magenta.tensorflow.org/datasets/groove — 1150 MIDI-Aufnahmen von zehn Drummern
auf einem Roland TD-11, als „beat“ (Groove) oder „fill“ markiert.

Ablauf je Aufnahme:
  1. MIDI lesen (quellen/smf.py), General-MIDI-Noten auf unsere Spuren abbilden.
  2. Ins Raster runden: je Viertel entweder 16tel oder Achtel-Triolen, je nachdem, was besser passt.
     Liegt die mittlere Abweichung über GRENZE_FEHLER, wird die Aufnahme verworfen.
  3. Hände zuordnen (R/L) — Becken rechts, Trommeln neben einem Becken links, sonst Wechselschlag.
  4. 4 Takte schneiden: Beat = die typischste 4-Takt-Phrase; Fill = 3 Takte Groove + Fill-Takt,
     gelandet wird auf der Eins von Takt 1 (Crash + Kick).
  5. Lautstärke: leise Snare → Ghost Note, sehr laute Schläge → Akzent.

Aufruf: python3 -m quellen.gmd <groove-ordner> <ausgabe.html> [--max N]
(den Ordner liefert groove-v1.0.0-midionly.zip, entpackt).
"""
from __future__ import annotations

import csv
import pathlib
import sys
from collections import Counter
from dataclasses import dataclass

from . import smf

TPQ = 24
TAKT = 4 * TPQ
GRENZE_FEHLER = 0.055  # mittlere Abweichung in Vierteln (≈ 1/5 einer 16tel)

# General MIDI (Roland TD-11-Belegung im GMD) → Spur
GM = {36: 'BD', 38: 'SN', 40: 'SN', 37: 'SR', 42: 'HH', 22: 'HH', 44: 'HP', 46: 'HO', 26: 'HO',
      48: 'T1', 50: 'T1', 45: 'T2', 47: 'T2', 43: 'F1', 58: 'F1', 41: 'F2', 49: 'C1', 55: 'C1',
      57: 'C2', 52: 'CH', 51: 'RD', 59: 'RD', 53: 'RB'}
BECKEN = {'HH', 'HO', 'RD', 'RB', 'C1', 'C2', 'CH'}
PULS = {'HH', 'HO', 'RD', 'RB'}
FUESSE = {'BD', 'HP'}
# Lage von links nach rechts (Rechtshänder-Set): wer links liegt, spielt bei Doppelschlägen links
LAGE = {'HH': 0, 'HO': 0, 'SN': 1, 'SR': 1, 'T1': 2, 'T2': 3, 'C1': 3.5, 'F1': 4.5, 'F2': 5, 'RD': 5,
        'RB': 5, 'C2': 5.5, 'CH': 6}
LEISE_HH = 20  # Hi-Hat-Schläge darunter sind Pedal-Übersprechen
GHOST = 45
AKZENT = 112


@dataclass(frozen=True, order=True)
class Schlag:
    tick: int  # 24 je Viertel, ab Zeilenbeginn
    spur: str
    vel: int
    hand: str = ''  # R/L für Hände, K/P für Füße


def noten(pfad: str | pathlib.Path) -> list[tuple[float, str, int]]:
    """(Zeit in Vierteln, Spur, Velocity) aller bekannten Noten."""
    tpq, _tempo, n = smf.lies(str(pfad))
    roh = [(t / tpq, GM[no], v) for t, no, v in n if no in GM]
    mitte = {}
    for sp in {sp for _, sp, _ in roh}:
        vs = sorted(v for _, s2, v in roh if s2 == sp)
        mitte[sp] = vs[len(vs) // 2]
    # kaum hörbare Schläge (Übersprechen, Antippen) weglassen: unter 22 oder unter 35 % des Üblichen
    return [(t, sp, v) for t, sp, v in roh
            if v >= max(LEISE_HH if sp in ('HH', 'HO') else 22, 0.35 * mitte[sp])]


def _naechste(x: float, schritt: float) -> float:
    return round(x / schritt) * schritt


AUSREISSER = 0.09  # Viertel; mehr als AUSREISSER_ANTEIL solcher Noten → nicht sauber rundbar
AUSREISSER_ANTEIL = 0.06


def quantisiere(noten_: list[tuple[float, str, int]], versatz: float = 0.0) -> tuple[list[Schlag], float]:
    """Ein Raster für die ganze Aufnahme (gerade 16tel oder Achtel-Triolen, was besser passt — kein
    Springen je Viertel); liefert Schläge und mittlere Abweichung in Vierteln (unendlich, wenn zu viele
    Noten weit daneben liegen)."""
    xs = [(t - versatz, sp, v) for t, sp, v in noten_]
    e16 = [abs(x - _naechste(x, 0.25)) for x, _, _ in xs]
    e3 = [abs(x - _naechste(x, 1 / 3)) for x, _, _ in xs]
    gerade = sum(e16) <= sum(e3) * 1.15  # bei Gleichstand gerade
    schritt, fehler = (0.25, e16) if gerade else (1 / 3, e3)
    schlaege: dict[tuple[int, str], int] = {}
    for x, sp, v in xs:
        tick = round(_naechste(x, schritt) * TPQ)
        schlaege[(tick, sp)] = max(v, schlaege.get((tick, sp), 0))
    out = sorted(Schlag(t, sp, v) for (t, sp), v in schlaege.items())
    if not xs:
        return out, 0.0
    if sum(e > AUSREISSER for e in fehler) > AUSREISSER_ANTEIL * len(xs):
        return out, float('inf')
    return out, sum(fehler) / len(xs)


def bester_versatz(noten_: list[tuple[float, str, int]]) -> float:
    """Raster-Phase (0..1 Viertel), bei der die Noten am besten auf 16tel/Triolen liegen."""
    return min((k / 48 for k in range(48)), key=lambda o: quantisiere(noten_, o)[1])


def haende(schlaege: list[Schlag]) -> list[Schlag]:
    """Hände zuordnen. Höchstens zwei Hand-Schläge je Tick (die lautesten bleiben)."""
    je_tick: dict[int, list[Schlag]] = {}
    for s in schlaege:
        je_tick.setdefault(s.tick, []).append(s)
    puls_viertel = {s.tick // TPQ for s in schlaege if s.spur in PULS}
    out: list[Schlag] = []
    wechsel = 'L'
    for tick in sorted(je_tick):
        gruppe = je_tick[tick]
        fuss = [Schlag(s.tick, s.spur, s.vel, 'K' if s.spur == 'BD' else 'P') for s in gruppe if s.spur in FUESSE]
        hand = sorted((s for s in gruppe if s.spur not in FUESSE), key=lambda s: -s.vel)[:2]
        # Paar: Becken rechts (bei Hi-Hat über Kreuz), sonst nach Lage von links nach rechts
        nur_becken = all(s.spur in BECKEN for s in hand)
        hand.sort(key=lambda s: (s.spur in BECKEN and not nur_becken, LAGE[s.spur]))
        if len(hand) == 2:
            hand = [Schlag(hand[0].tick, hand[0].spur, hand[0].vel, 'L'),
                    Schlag(hand[1].tick, hand[1].spur, hand[1].vel, 'R')]
            wechsel = 'R'
        elif hand:
            s = hand[0]
            if s.spur in BECKEN:
                h = 'R'
            elif tick // TPQ in puls_viertel:
                h = 'L'  # Groove: die rechte Hand hält das Becken
            else:
                h = 'R' if wechsel == 'L' else 'L'  # Fill: Wechselschlag
            wechsel = h
            hand = [Schlag(s.tick, s.spur, s.vel, h)]
        out += fuss + hand
    return out


_PEGEL: dict[str, float] = {}  # Median-Velocity je Spur der gerade geschriebenen Zeile


def _setze_pegel(schlaege: list[Schlag]) -> None:
    _PEGEL.clear()
    for sp in {s.spur for s in schlaege}:
        v = sorted(s.vel for s in schlaege if s.spur == sp)
        _PEGEL[sp] = v[len(v) // 2]


def _takt_token(schlaege: list[Schlag], spur: str, takt_start: int) -> str:
    """Ein Takt einer Spur in sheetlang: je Viertel 16tel- oder Triolengruppe, Pausen zusammengefasst."""
    hier = {s.tick - takt_start: s for s in schlaege if s.spur == spur and takt_start <= s.tick < takt_start + TAKT}
    teile = []
    for b in range(4):
        start = b * TPQ
        triole = any((t - start) % 6 for t in hier if start <= t < start + TPQ)
        schritt = 8 if triole else 6
        slots = [hier.get(start + k * schritt) for k in range(TPQ // schritt)]
        if triole:
            teile.append('3(' + ' '.join(_note(s, 8) for s in slots) + ')')
        else:
            teile.append(_viertel16(slots))
    return ' '.join(teile)


def _note(s: Schlag | None, wert: int) -> str:
    if s is None:
        return f'-{wert}'
    flag = ''
    mitte = _PEGEL.get(s.spur, 80)
    if s.vel < min(GHOST + 20, 0.6 * mitte):
        flag = 'g'  # leise — für alle Trommeln, Becken und Füße (der Player spielt sie leise)
    elif s.spur not in FUESSE and s.vel >= max(100, 1.3 * mitte):
        flag = '>'
    return f'{s.hand}{wert}{flag}'


def _viertel16(slots: list[Schlag | None]) -> str:
    """Vier 16tel-Plätze lesbar schreiben (R4, R8 R8, R8. R16 …)."""
    a, b, c, d = slots
    if b is None and c is None and d is None:
        return _note(a, 4)
    if b is None and d is None:
        return f'{_note(a, 8)} {_note(c, 8)}'
    if b is None and c is None:
        return f'{_note(a, 8)}. {_note(d, 16)}'.replace('-8.', '-8.') if a else f'-8. {_note(d, 16)}'
    return ' '.join(_note(s, 16) for s in slots)


def zeile(schlaege: list[Schlag], start: int = 0, takte: int = 4) -> str:
    """[takte] Takte ab [start] als sheetlang-Zeile (alle Spuren mit mindestens einem Schlag)."""
    teil = [s for s in schlaege if start <= s.tick < start + takte * TAKT]
    _setze_pegel(teil)
    spuren = sorted({s.spur for s in teil}, key=lambda sp: (sp in FUESSE, LAGE.get(sp, 9)))
    return '\n'.join(f'{sp}: ' + ' | '.join(_takt_token(teil, sp, start + k * TAKT) for k in range(takte))
                     for sp in spuren)


# ── Beats: typischste 4-Takt-Phrase ─────────────────────────────────────────

def _takt_muster(schlaege: list[Schlag], start: int) -> tuple:
    return tuple(sorted((s.tick - start, s.spur) for s in schlaege if start <= s.tick < start + TAKT and s.vel >= GHOST))


PHRASE = 8  # Takte je Groove-Zeile


def saubere_takte(noten_: list[tuple[float, str, int]]) -> set[int]:
    """Takt-Nummern (ab 0), in denen höchstens AUSREISSER_ANTEIL der Noten weit neben dem Raster
    liegen — für lange Aufnahmen, die als Ganzes nicht sauber sind, aber gute Abschnitte haben."""
    e16 = sum(abs(x - _naechste(x, 0.25)) for x, _, _ in noten_)
    e3 = sum(abs(x - _naechste(x, 1 / 3)) for x, _, _ in noten_)
    schritt = 0.25 if e16 <= e3 * 1.15 else 1 / 3
    je: dict[int, list[float]] = {}
    for x, _, _ in noten_:
        je.setdefault(int(_naechste(x, schritt) // 4), []).append(abs(x - _naechste(x, schritt)))
    return {t for t, f in je.items() if len(f) >= 4 and sum(e > AUSREISSER for e in f) <= AUSREISSER_ANTEIL * len(f)}


def phrase_aus_beat(schlaege: list[Schlag], takte: int | None = None, erlaubt: set[int] | None = None) -> int | None:
    """Beginn-Tick der PHRASE-Takt-Phrase, deren Takte im Stück am häufigsten vorkommen."""
    if not schlaege:
        return None
    # Taktanfang: die Viertel-Phase, auf der die Kick am häufigsten liegt
    phase = Counter((s.tick % TAKT) // TPQ for s in schlaege if s.spur == 'BD' and s.tick % TPQ == 0)
    p = phase.most_common(1)[0][0] * TPQ if phase else 0
    ende = schlaege[-1].tick
    takte = takte or PHRASE
    starts = list(range(p, ende - takte * TAKT, TAKT))
    if erlaubt is not None:  # nur Fenster, deren Takte alle sauber sind
        starts = [s for s in starts if all((s + k * TAKT) // TAKT in erlaubt for k in range(takte))]
    if not starts:
        return None
    zaehl = Counter(_takt_muster(schlaege, s) for s in starts)

    def wert(s: int) -> float:
        takte_ = [_takt_muster(schlaege, s + k * TAKT) for k in range(takte)]
        if any(not t for t in takte_):
            return -1
        return sum(zaehl[t] for t in takte_) + 0.5 * len(set(takte_))  # typisch, aber nicht nur ein Takt
    beste = max(starts[1:] or starts, key=wert)  # der erste Takt ist oft ein Einstieg
    return beste if wert(beste) > 0 else None


# ── Fills: 3 Takte Groove + Fill-Takt ───────────────────────────────────────

GROOVE_GERADE = [('HH', 'R', [0, 12, 24, 36, 48, 60, 72, 84]), ('SN', 'L', [24, 72]), ('BD', 'K', [0, 48])]
GROOVE_SHUFFLE = [('HH', 'R', [0, 16, 24, 40, 48, 64, 72, 88]), ('SN', 'L', [24, 72]), ('BD', 'K', [0, 48])]


def fill_zeile(schlaege: list[Schlag], groove: tuple[list[Schlag], int] | None = None,
               info: dict | None = None) -> str | None:
    """Landung = letzter Schlag mit Crash oder Kick auf einer Viertel; davor höchstens ein Takt Fill.
    Mit [groove] = (Schläge einer Groove-Aufnahme, Phrasenbeginn) kommen die Takte 1–3 und der Anfang
    von Takt 4 aus dieser Aufnahme, sonst aus einem einfachen Standard-Groove. [info] bekommt die
    Schnittstellen (beginn_fill, vor, landung) für die Original-Aufnahme."""
    if not schlaege:
        return None
    letzte = max(s.tick for s in schlaege)
    landung_kand = [s.tick for s in schlaege if s.tick == letzte and s.tick % TPQ == 0
                    and s.spur in ('C1', 'C2', 'CH', 'BD')]
    landung = landung_kand[0] if landung_kand else (letzte // TPQ + 1) * TPQ
    fill = [s for s in schlaege if s.tick < landung]
    if not fill or landung - fill[0].tick > TAKT:
        return None
    beginn_fill = landung - TAKT
    fill_start_rel = min(s.tick for s in fill) - beginn_fill
    vor = (fill_start_rel // TPQ) * TPQ  # Takt 4: Groove bis zur Viertel vor dem Fill
    landen = [s for s in schlaege if s.tick == landung]
    if info is not None:
        info.update(beginn_fill=beginn_fill, vor=vor, landung=landung)
    out: list[Schlag] = []
    if groove is not None:
        g, p = groove
        hand_eins = True  # die Eins von Takt 1 gehört der Landung (eigener oder ergänzter Crash)
        for s in g:
            rel = s.tick - p
            if 0 <= rel < 3 * TAKT + vor and not (rel == 0 and hand_eins and s.spur not in FUESSE):
                out.append(Schlag(rel, s.spur, s.vel, s.hand))
    else:
        triolen = sum(1 for s in fill if s.tick % 6) > len(fill) / 3
        muster = GROOVE_SHUFFLE if triolen else GROOVE_GERADE
        for takt in range(4):
            for sp, h, ticks in muster:
                for t in ticks:
                    if (takt == 0 and t == 0 and sp == 'HH') or (takt == 3 and t >= vor):
                        continue  # Eins von Takt 1 gehört dem Crash; Takt 4 nur bis zum Fill
                    out.append(Schlag(takt * TAKT + t, sp, 80, h))
    out += [Schlag(s.tick - beginn_fill + 3 * TAKT, s.spur, s.vel, s.hand) for s in fill]
    out += [Schlag(0, s.spur, s.vel, s.hand) for s in landen] or [Schlag(0, 'C1', 115, 'R'), Schlag(0, 'BD', 110, 'K')]
    # doppelte (Tick, Spur) zusammenfassen; spätere (Fill, Landung) gewinnen
    gesehen: dict[tuple[int, str], Schlag] = {}
    for s in out:
        gesehen[(s.tick, s.spur)] = s
    return zeile(sorted(gesehen.values()))


# ── Einordnung und Seite ────────────────────────────────────────────────────

@dataclass
class Kandidat:
    art: str  # beat | fill
    stil: str
    bpm: int
    datei: str
    drummer: str
    zeile: str
    fehler: float
    id: str = ''  # info.csv-id, z. B. drummer1/session1/107
    start: int = 0  # Beat: Tick der Phrase in der Aufnahme
    audio: str = ''  # info.csv audio_filename
    versatz: float = 0.0  # Fill: Raster-Phase in Vierteln (Datei-Zeit = Tick/24 + versatz)
    fill_info: dict | None = None  # Fill: beginn_fill, vor, landung (Ticks im Fill)
    groove_audio: str = ''  # Fill: Groove-Aufnahme derselben Sitzung (Takte 1–3)
    groove_start: int = 0  # Fill: Phrasenbeginn in der Groove-Aufnahme (Tick)


def schwierigkeit(k: Kandidat) -> int:
    """Grob 2 oder 3 (aus schwierigkeit_punkte)."""
    return 3 if schwierigkeit_punkte(k) >= 2 else 2


def schwierigkeit_punkte(k: Kandidat) -> int:
    """0–5 Punkte: dichte Hände (≥ 4 je Viertel), Triolen, ≥ 2 Toms, ≥ 4 Kicks zwischen den Achteln, Tempo ≥ 110."""
    from sheetlang import parse_kit_line
    from ereignisse import ereignisse
    ev = ereignisse(parse_kit_line(k.zeile, repeat=True))
    hand = [e for e in ev if e.spur not in FUESSE]
    dichte = max(Counter(e.tick // TPQ for e in hand).values()) if hand else 0
    punkte = 0
    punkte += dichte >= 4
    punkte += any(e.tick % 6 for e in ev)
    punkte += len({e.spur for e in ev} & {'T1', 'T2', 'F1', 'F2'}) >= 2
    punkte += sum(1 for e in ev if e.spur == 'BD' and e.tick % 12) >= 4
    punkte += k.bpm >= 110
    return punkte


def kandidaten(ordner: pathlib.Path, max_je_art: int = 60) -> list[Kandidat]:
    return auswahl(alle(ordner, nur_mit_zwischen=True), max_je_art)


def alle(ordner: pathlib.Path, nur_mit_zwischen: bool = False) -> list[Kandidat]:
    """Jede 4/4-Aufnahme, die sich sauber runden lässt (Reihenfolge wie info.csv)."""
    from sheetlang import check_hands, parse_kit_line
    rows = [r for r in csv.DictReader(open(ordner / 'info.csv')) if r['time_signature'] == '4-4']
    out: list[Kandidat] = []
    beats: dict[str, tuple[list[Schlag], int] | None] = {}  # midi_filename -> (Schläge, Phrase)

    def groove_von(r) -> tuple[dict, tuple[list[Schlag], int]] | None:
        """Groove-Aufnahme derselben Sitzung, gleicher Stil und Tempo (die nächste davor zuerst)."""
        nr = int(r['id'].split('/')[-1])
        passend = [b for b in rows if b['beat_type'] == 'beat' and b['session'] == r['session']
                   and b['bpm'] == r['bpm'] and b['style'].split('/')[0] == r['style'].split('/')[0]]
        passend.sort(key=lambda b: (int(b['id'].split('/')[-1]) > nr, abs(int(b['id'].split('/')[-1]) - nr)))
        for b in passend:
            if b['midi_filename'] not in beats:  # 4 saubere Takte genügen (3 Groove + Anfang Takt 4)
                bn = noten(ordner / b['midi_filename'])
                bs, _ = quantisiere(bn)
                bh = haende(bs)
                bp = phrase_aus_beat(bh, 4, saubere_takte(bn)) if bh else None
                beats[b['midi_filename']] = (bh, bp) if bp is not None else None
            if beats[b['midi_filename']]:
                return b, beats[b['midi_filename']]
        return None

    for r in rows:
        n = noten(ordner / r['midi_filename'])
        if len(n) < 6:
            continue
        if r['beat_type'] == 'beat':
            s, f = quantisiere(n)
            if f > GRENZE_FEHLER:
                continue
            p = phrase_aus_beat(haende(s))
            if p is None:
                continue
            z = zeile(haende(s), p, PHRASE)
        else:
            o = bester_versatz(n)
            s, f = quantisiere(n, o)
            if f > GRENZE_FEHLER:
                continue
            gefunden = groove_von(r)
            info: dict = {}
            z = fill_zeile(haende(s), gefunden[1] if gefunden else None, info)
            if z is None:
                continue
        try:
            check_hands(parse_kit_line(z, repeat=True))
        except ValueError:
            continue
        k = Kandidat(r['beat_type'], r['style'], int(r['bpm']), r['midi_filename'], r['drummer'], z, f)
        if k.art == 'beat' and nur_mit_zwischen:
            from modell import Uebung
            zw = Uebung('groove.2.x', 'groove', 2, 'T', 'H.', (z,), 60, 80).zwischenanteil
            if zw is None or zw < 0.25:
                continue
        k.id = r['id']
        k.audio = r['audio_filename']
        if k.art == 'beat':
            k.start = p
        else:
            k.versatz, k.fill_info = o, info
            if gefunden:
                k.groove_audio, k.groove_start = gefunden[0]['audio_filename'], gefunden[1][1]
        out.append(k)
    return out


def auswahl(out: list[Kandidat], max_je_art: int) -> list[Kandidat]:
    # je Art die abwechslungsreichsten unter den sauber gerundeten, Stile gemischt
    def abwechslung(k: Kandidat) -> float:
        from sheetlang import parse_kit_line
        from ereignisse import ereignisse
        ev = ereignisse(parse_kit_line(k.zeile, repeat=True))
        if k.art == 'fill':
            ev = [e for e in ev if e.tick >= 3 * TAKT]
        spuren = {e.spur for e in ev}
        zwischen = sum(1 for e in ev if e.spur in ('BD', 'SN') and e.tick % 12) / max(1, len(ev))
        return len(spuren) + 6 * zwischen + 0.05 * len(ev) - 20 * k.fehler
    auswahl: list[Kandidat] = []
    for art in ('beat', 'fill'):
        liste = sorted((k for k in out if k.art == art), key=abwechslung, reverse=True)
        je_stil: Counter = Counter()
        for k in liste:
            stil = k.stil.split('/')[0]
            if je_stil[stil] < max(3, max_je_art // 8) and sum(1 for a in auswahl if a.art == art) < max_je_art:
                je_stil[stil] += 1
                auswahl.append(k)
    return auswahl


def als_uebungen(ks: list[Kandidat]):
    from modell import Uebung
    out = []
    zaehler: Counter = Counter()
    for k in ks:
        stufe = schwierigkeit(k)
        bereich = 'groove' if k.art == 'beat' else 'fill'
        stil = k.stil.replace('/', ' · ')
        zaehler[(bereich, stufe)] += 1
        name = f'gmd{zaehler[(bereich, stufe)]:02d}'
        ziel = max(45, min(220, k.bpm))
        start = max(40, int(round(ziel * 0.65 / 5) * 5))
        titel = f'{stil.title()} {"groove" if k.art == "beat" else "fill"} ({k.drummer})'
        hinweis = (f'Aus dem Groove MIDI Dataset: {k.drummer} spielt {stil} bei {k.bpm} BPM — '
                   f'Noten aus der Aufnahme gerundet (Abweichung {k.fehler * 100:.0f} % einer Viertel).')
        out.append(Uebung(f'{bereich}.{stufe}.{name}', bereich, stufe, titel.encode('ascii', 'ignore').decode(),
                          hinweis, (k.zeile,), start, ziel))
    return out


def main(argv: list[str]) -> int:
    ordner = pathlib.Path(argv[0])
    ziel = argv[1]
    n = int(argv[argv.index('--max') + 1]) if '--max' in argv else 40
    ks = kandidaten(ordner, n)
    import build_seite
    print(f'{sum(k.art == "beat" for k in ks)} Grooves, {sum(k.art == "fill" for k in ks)} Fills')
    return build_seite.main([ziel], uebungen=als_uebungen(ks), stufen_komplett=())


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
