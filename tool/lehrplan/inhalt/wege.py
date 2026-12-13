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

# ── Stufe 2 und 3 ────────────────────────────────────────────────────────────
from ._bau import FILL_16_RUNDE  # noqa: E402

RUNDE16 = {k: v for k, v in FILL_16_RUNDE.items() if k != 'HH'}
RUECK16 = dict(F1='R16 L16 R16 L16 -4 -2', T2='-4 R16 L16 R16 L16 -2',
               T1='-2 R16 L16 R16 L16 -4', SN='-2 -4 R16 L16 R16 L16')
RD_ZAEHL = 'R8 -8 R8 -8 R8 -8 R8 -8'
F1_UNDS = '-8 R8 -8 R8 -8 R8 -8 R8'
HH_BIS_4U = 'R8 R8 R8 R8 R8 R8 R8 -8'
C1_4U = '-2 -4 -8 R8'
RUNDE_TRIOLE = dict(SN='3(R8 L8 R8) -4 -2', T1='-4 3(L8 R8 L8) -2',
                    T2='-2 3(R8 L8 R8) -4', F1='-2 -4 3(R8 L8 R8)')
CRASH_RUNDE = dict(C1='R4 -4 -2', SN='-4 L16 R16 L16 R16 -2', T1='-2 L16 R16 L16 R16 -4',
                   F1='-2 -4 R16 L16 R16 L16', BD='K4 -4 -2')

UEBUNGEN += [
    Uebung('wege.2.runde16', 'wege', 2, 'Sixteenths around the toms',
           'Vier 16tel pro Trommel, Snare bis Stand-Tom — in Zeile 2 den Weg zurück.',
           (zeile(**RUNDE16, BD=BD_VIERTEL), zeile(**RUECK16, BD=BD_VIERTEL)), 55, 85),
    Uebung('wege.2.ride_standtom', 'wege', 2, 'Ride and floor tom',
           'Die rechte Hand pendelt: Ride auf der Zählzeit, Stand-Tom auf dem „und“ — kurzer Weg, gleichmäßig.',
           (zeile(RD=RD_ZAEHL, F1=F1_UNDS, SN=SN24, BD=BD13),), 60, 95, pruefung=True),
    Uebung('wege.2.crash_4u', 'wege', 2, 'Crash on four-and',
           'Crash auf der 4+ — und sofort zurück zur Hi-Hat auf die 1.',
           (zeile(HH=HH_BIS_4U, C1=C1_4U, SN=SN24, BD='K4 -4 K4 -8 K8'),), 65, 100),
    Uebung('wege.3.triolen_runde', 'wege', 3, 'Triplets around the kit',
           'Eine Achtel-Triole pro Trommel, Snare bis Stand-Tom; auf Tom 2 und Stand-Tom zweimal rechts hintereinander.',
           (zeile(**RUNDE_TRIOLE, BD=BD_VIERTEL),), 55, 90),
    Uebung('wege.3.crash_runde16', 'wege', 3, 'Crash and sixteenths around',
           'Crash mit Kick auf der 1, dann 16tel über Snare, Tom 1 und Stand-Tom — zur nächsten 1 wieder am Crash.',
           (zeile(**CRASH_RUNDE),), 55, 85, pruefung=True),
    Uebung('wege.3.ride_crash', 'wege', 3, 'Ride with crash on three',
           'Ride in Achteln, auf der 3 wechselt die rechte Hand kurz zum Crash — mit Kick zusammen.',
           (zeile(RD='R8 R8 R8 R8 -8 R8 R8 R8', C1='-2 R8 -8 -4', SN=SN24, BD=BD13),), 65, 100),
]
