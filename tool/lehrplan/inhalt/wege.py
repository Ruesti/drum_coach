"""Beweglichkeit ums Set, Stufe 1: Wege zwischen Snare, Toms und Becken."""
from modell import Uebung

from ._bau import BD13, BD_VIERTEL, C1_EINS, HH8, HH8_OHNE_1, PAUSE, RD8, SN24, zeile

# Achtel paarweise: Snare → Tom 1 → Tom 2 → Stand-Tom (und zurück)
RUNDE8 = dict(SN='R8 L8 -4 -2', T1='-4 R8 L8 -2', T2='-2 R8 L8 -4', F1='-2 -4 R8 L8')
RUECK8 = dict(F1='R8 L8 -4 -2', T2='-4 R8 L8 -2', T1='-2 R8 L8 -4', SN='-2 -4 R8 L8')
# Viertel R L R R: die rechte Hand übernimmt Tom 2 und Stand-Tom, die Arme kreuzen nicht
RUNDE4 = dict(SN='R4 -4 -4 -4', T1='-4 L4 -4 -4', T2='-2 R4 -4', F1='-2 -4 R4')


def _takte(*takte: dict[str, str]) -> dict[str, list[str]]:
    keys = ('SN', 'T1', 'T2', 'F1')
    return {k: [t.get(k, PAUSE) for t in takte] for k in keys}


UEBUNGEN = [
    Uebung('wege.1.paare', 'wege', 1, 'Around the toms in pairs',
           'Je zwei Achtel pro Trommel, rechts beginnt — die Arme führen, der Körper bleibt ruhig.',
           (zeile(**_takte(RUNDE8, RUNDE8, RUNDE8, RUECK8), BD=BD_VIERTEL),), 60, 90),
    Uebung('wege.1.viertel_runde', 'wege', 1, 'Quarter notes around the kit',
           'Eine Viertel pro Trommel (rechts, links, rechts, rechts) — im vierten Takt paarweise Achtel.',
           (zeile(**_takte(RUNDE4, RUNDE4, RUNDE4, RUNDE8), BD=BD_VIERTEL),), 60, 90, pruefung=True),
    Uebung('wege.1.crash_wechsel', 'wege', 1, 'Crash on every second bar',
           'Rock-Beat, Crash auf der 1 jedes zweiten Takts — die rechte Hand springt und kommt pünktlich zurück.',
           (zeile(HH=[HH8_OHNE_1, HH8, HH8_OHNE_1, HH8], C1=[C1_EINS, PAUSE, C1_EINS, PAUSE], SN=SN24, BD=BD13),),
           65, 95),
    Uebung('wege.1.hihat_ride', 'wege', 1, 'Hi-hat to ride',
           'Zwei Takte Hi-Hat, zwei Takte Ride — der Wechsel passiert ohne Lücke.',
           (zeile(HH=[HH8, HH8, PAUSE, PAUSE], RD=[PAUSE, PAUSE, RD8, RD8], SN=SN24, BD=BD13),), 65, 95),
]
