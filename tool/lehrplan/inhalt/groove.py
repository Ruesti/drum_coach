"""Grooves: vom Einstiegs-Beat zu Beats, in denen Kick, Snare und Ghost Notes zwischen die Becken fallen.

Uli, 15.12.: „Kick und Snare fallen zu 99 % mit der Hi-Hat zusammen“ — deshalb verlangt
pruefen.py ab Stufe 2 mindestens 25 % Zwischenschläge je Groove (Uebung.zwischenanteil).
"""
from modell import Klick, Uebung

from ._bau import (BD13, BD_1_3_3U, C1_EINS, HH4, HH8, HH16_BEIDE, HH_SHUFFLE, PAUSE, RB4, RD8, SN24,
                   SN24_RECHTS, kick16, raster16, rock, zeile)


def bd8(*plaetze: int) -> str:
    """Kick auf den Achtel-Plätzen 0..7 (0 = 1, 1 = 1+, 2 = 2, …)."""
    return ' '.join('K8' if i in plaetze else '-8' for i in range(8))


def sn16(plaetze: set[int], ghost: set[int] = frozenset()) -> str:
    """Snare (linke Hand) auf 16tel-Plätzen, [ghost] davon leise."""
    return raster16('L', plaetze | ghost, ghost=ghost)


HH_UNDS = '-8 R8 -8 R8 -8 R8 -8 R8'  # Hi-Hat nur auf den „und“s
HH_ZAEHL = 'R8 -8 R8 -8 R8 -8 R8 -8'  # geschlossen auf der Zählzeit …
RD4 = 'R4 R4 R4 R4'
RD4_OHNE_1 = '-4 R4 R4 R4'  # die Eins gehört dem Crash

UEBUNGEN = [
    # ── Stufe 1 ──────────────────────────────────────────────────────────────
    Uebung('groove.1.einstieg', 'groove', 1, 'Entry beat',
           'Viertel auf der Hi-Hat, Kick auf 1 und 3 — gleichmäßig und ohne Abbruch durchhalten.',
           (zeile(HH=HH4, BD=BD13),), 70, 70, app_id='entry'),
    Uebung('groove.1.rock8', 'groove', 1, 'Basic rock beat',
           'Achtel auf der Hi-Hat, Snare auf 2 und 4, Kick auf 1 und 3 — der Beat, auf dem alles aufbaut.',
           (zeile(**rock()), zeile(**rock(bd4=BD_1_3_3U))), 70, 100, pruefung=True,
           klingt_wie='Back in Black (AC/DC)', app_id='rock8'),
    Uebung('groove.1.viertel_hh', 'groove', 1, 'Quarter hi-hat, kick on the and',
           'Die Hi-Hat spielt nur Viertel — die Kick kommt auch auf die „und“s dazwischen: Zeile 1 auf 1+ und 3+ (Takt 4: 3+ und 4+), Zeile 2 auf 2+ (Takt 4 zusätzlich 3+).',
           (zeile(HH=HH4, SN=SN24, BD=[bd8(0, 1, 4, 5)] * 3 + [bd8(0, 4, 5, 7)]),
            zeile(HH=HH4, SN=SN24, BD=[bd8(0, 3, 4)] * 3 + [bd8(0, 3, 4, 5)])),
           70, 100),
    Uebung('groove.1.offbeat_hh', 'groove', 1, 'Off-beat hi-hat',
           'Hi-Hat nur auf den „und“s, Kick und Snare auf den Zählzeiten — die Teile greifen ineinander wie Zahnräder.',
           (zeile(HH=HH_UNDS, SN=SN24, BD=BD13),), 70, 105,
           klingt_wie='Ska- und Reggae-Rock'),
    Uebung('groove.1.ride_viertel', 'groove', 1, 'Quarter ride with crash',
           'Ride in Vierteln, Kick auch auf der 2+ dazwischen, in Takt 4 auch auf der 4+ als Anlauf — jede Zeile beginnt mit Crash und Kick auf der 1.',
           (zeile(RD=[RD4_OHNE_1, RD4, RD4, RD4], C1=[C1_EINS, PAUSE, PAUSE, PAUSE], SN=SN24,
                  BD=[bd8(0, 3, 4)] * 3 + [bd8(0, 3, 4, 7)]),),
           70, 100, klick=Klick('viertel')),

    # ── Stufe 2 ──────────────────────────────────────────────────────────────
    Uebung('groove.2.hh16_beide', 'groove', 2, 'Sixteenth hi-hat, both hands',
           '16tel mit beiden Händen auf der Hi-Hat; auf 2 und 4 wechselt die rechte Hand zur Snare. Zeile 2: Kick auf 1, 3 und 3+ (Takt 4 zusätzlich 1a).',
           (zeile(HH=HH16_BEIDE, SN=SN24_RECHTS, BD=BD13),
            zeile(HH=HH16_BEIDE, SN=SN24_RECHTS, BD=[kick16(0, 8, 10)] * 3 + [kick16(0, 3, 8, 10)])),
           60, 95, pruefung=True),
    Uebung('groove.2.ghost16', 'groove', 2, 'Ghost notes between the hi-hat',
           'Ghost Notes auf 16teln zwischen den Hi-Hat-Schlägen: Zeile 1 auf 1a und 3e, Zeile 2 auf 2a und 4a — ganz leise.',
           (zeile(HH=HH8, SN=sn16({4, 12}, {3, 9}), BD=kick16(0, 8, 10)),
            zeile(HH=HH8, SN=sn16({4, 12}, {7, 15}), BD=kick16(0, 10))),
           60, 90),
    Uebung('groove.2.viertel_16kick', 'groove', 2, 'Quarter hi-hat, sixteenth kicks',
           'Die Viertel-Hi-Hat lässt Platz: die Kick spielt 1, 1a, 2+ und 3+ — in Takt 4 1, 2+, 3+ und 3a.',
           (zeile(HH=HH4, SN=SN24, BD=[kick16(0, 3, 6, 10)] * 3 + [kick16(0, 6, 10, 11)]),), 60, 95),
    Uebung('groove.2.offbeat16', 'groove', 2, 'Off-beat hi-hat, kick pickups',
           'Hi-Hat auf den „und“s, die Kick bekommt einen 16tel-Auftakt auf 1a und 3a — in Takt 4 zusätzlich die 4+.',
           (zeile(HH=HH_UNDS, SN=SN24, BD=[kick16(0, 3, 8, 11)] * 3 + [kick16(0, 3, 8, 11, 14)]),), 65, 100),
    Uebung('groove.2.ride', 'groove', 2, 'Ride and bell',
           'Zeile 1: Ride in Achteln, Kick auf 1, 2a und 3a. Zeile 2: Glocke in Vierteln, Kick auf 1, 2+ und 3 (Takt 4 zusätzlich 4+).',
           (zeile(RD=RD8, SN=SN24, BD=kick16(0, 7, 11)),
            zeile(RB=RB4, SN=SN24, BD=[bd8(0, 3, 4)] * 3 + [bd8(0, 3, 4, 7)])),
           65, 100),

    # ── Stufe 3 ──────────────────────────────────────────────────────────────
    Uebung('groove.3.halftime', 'groove', 3, 'Half time with ghost notes',
           'Snare laut nur auf der 3, Ghost Notes auf 1a und 4e, Kick auf 1, 2a und 3+ (Takt 4 zusätzlich 4+) — es fühlt sich halb so schnell an.',
           (zeile(HH=HH8, SN=sn16({8}, {3, 13}), BD=[kick16(0, 7, 10)] * 3 + [kick16(0, 7, 10, 14)]),),
           70, 110, pruefung=True),
    Uebung('groove.3.shuffle', 'groove', 3, 'Shuffle with ghost notes',
           'Shuffle auf der Hi-Hat, Ghost Notes auf der mittleren Triolen-Note — genau in die Lücke der Hi-Hat.',
           (zeile(HH=HH_SHUFFLE, SN='3(-8 L8g -8) 3(L8 L8g -8) 3(-8 L8g -8) 3(L8 L8g -8)', BD=BD13),), 60, 100),
    Uebung('groove.3.funk', 'groove', 3, 'Funk groove',
           'Ghost Notes auf 2a und 3e, Kick auf 1, 1+, 2+ und 3a (Zeile 2: 1, 1a, 2+, 3+, 4e) — die Hi-Hat bleibt stur in Achteln.',
           (zeile(HH=HH8, SN=sn16({4, 12}, {7, 9}), BD=kick16(0, 2, 6, 11)),
            zeile(HH=HH8, SN=sn16({4, 12}, {7, 9}), BD=kick16(0, 3, 6, 10, 13))),
           60, 95),
    Uebung('groove.3.hiphop', 'groove', 3, 'Laid-back groove',
           'Kick auf 1, 1a, 3+ und 4e, eine Ghost Note auf 3a direkt vor der 4 — entspannt, nicht schleppend.',
           (zeile(HH=HH8, SN=sn16({4, 12}, {11}), BD=kick16(0, 3, 10, 13)),), 70, 95),
    Uebung('groove.3.offene_hihat', 'groove', 3, 'Open hi-hat on every and',
           'Hi-Hat auf der Zählzeit geschlossen, auf jedem „und“ offen; die Kick fällt auf 2a und 3a dazwischen, in Takt 4 zusätzlich auf der 4+.',
           (zeile(HH=HH_ZAEHL, HO=HH_UNDS, SN=SN24, BD=[kick16(0, 7, 11)] * 3 + [kick16(0, 7, 11, 14)]),),
           80, 115),
]
