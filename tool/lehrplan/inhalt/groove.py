"""Grooves, Stufe 1: vom Einstiegs-Beat zum Rock-Beat mit Varianten."""
from modell import Klick, Uebung

from ._bau import (BD13, BD_1_1U_3, BD_1_3_3U, BD_1_3U, C1_EINS, HH4, HH8, PAUSE, RD8, RD8_OHNE_1, SN24, rock,
                   zeile)

HH8_OFFEN_4U = 'R8 R8 R8 R8 R8 R8 R8 -8'
HO_4U = '-2 -4 -8 R8'
HH8_OFFEN_2U_4U = 'R8 R8 R8 -8 R8 R8 R8 -8'
HO_2U_4U = '-4 -8 R8 -4 -8 R8'

UEBUNGEN = [
    Uebung('groove.1.einstieg', 'groove', 1, 'Entry beat',
           'Viertel auf der Hi-Hat, Kick auf 1 und 3 — gleichmäßig und ohne Abbruch durchhalten.',
           (zeile(HH=HH4, BD=BD13),), 70, 70, app_id='entry'),
    Uebung('groove.1.rock8', 'groove', 1, 'Basic rock beat',
           'Achtel auf der Hi-Hat, Snare auf 2 und 4, Kick auf 1 und 3 — der Beat, auf dem alles aufbaut.',
           (zeile(**rock()), zeile(**rock(bd4=BD_1_3_3U))), 70, 100, pruefung=True,
           klingt_wie='Back in Black (AC/DC)', app_id='rock8'),
    Uebung('groove.1.kick_varianten', 'groove', 1, 'Rock beat, kick variations',
           'Hände bleiben gleich, nur die Kick wechselt — die Hi-Hat darf nicht stolpern.',
           (zeile(HH=HH8, SN=SN24, BD=[BD_1_3_3U, BD_1_3_3U, BD_1_3_3U, BD13]),
            zeile(HH=HH8, SN=SN24, BD=[BD_1_1U_3, BD_1_1U_3, BD_1_1U_3, BD_1_3U]),
            zeile(HH=HH8, SN=SN24, BD=[BD13, BD_1_3_3U, BD_1_1U_3, BD_1_3U])),
           65, 95),
    Uebung('groove.1.offene_hihat', 'groove', 1, 'Rock beat with open hi-hat',
           'Hi-Hat auf der 4+ (in Zeile 2 auch auf der 2+) kurz öffnen und auf dem nächsten Schlag wieder schließen.',
           (zeile(HH=[HH8, HH8_OFFEN_4U, HH8, HH8_OFFEN_4U], HO=[PAUSE, HO_4U, PAUSE, HO_4U], SN=SN24, BD=BD13),
            zeile(HH=[HH8_OFFEN_2U_4U, HH8, HH8_OFFEN_2U_4U, HH8_OFFEN_4U],
                  HO=[HO_2U_4U, PAUSE, HO_2U_4U, HO_4U], SN=SN24, BD=BD13)),
           65, 95),
    Uebung('groove.1.ride', 'groove', 1, 'Ride beat with crash',
           'Derselbe Beat auf dem Ride, jede Zeile beginnt mit Crash und Kick zusammen auf der 1.',
           (zeile(RD=[RD8_OHNE_1, RD8, RD8, RD8], C1=[C1_EINS, PAUSE, PAUSE, PAUSE], SN=SN24, BD=BD13),),
           65, 95, klick=Klick('viertel')),
]

# ── Stufe 2 und 3 ────────────────────────────────────────────────────────────
from ._bau import (BD_VIERTEL, HH16, HH16_BEIDE, HH_SHUFFLE, RB4, SN3, SN24_RECHTS, SN_GHOST_A,  # noqa: E402
                   SN_GHOST_UND, SN_SHUFFLE, kick16)

BD_HALF = 'K4 -8 K8 -2'
BD_HALF_4 = 'K4 -8 K8 -4 -8 K8'
HH_ZU_OFFEN = '-8 R8 -8 R8 -8 R8 -8 R8'  # HO-Spur: offen auf den „und“s
HH_ZU = 'R8 -8 R8 -8 R8 -8 R8 -8'

UEBUNGEN += [
    Uebung('groove.2.hh16', 'groove', 2, 'Sixteenth hi-hat, one hand',
           'Hi-Hat in 16teln nur mit der rechten Hand, Snare und Kick wie im Rock-Beat — locker aus dem Handgelenk.',
           (zeile(HH=HH16, SN=SN24, BD=BD13), zeile(HH=HH16, SN=SN24, BD=[BD13, BD13, BD13, BD_1_3_3U])),
           55, 85),
    Uebung('groove.2.hh16_beide', 'groove', 2, 'Sixteenth hi-hat, both hands',
           '16tel mit beiden Händen auf der Hi-Hat; auf 2 und 4 wechselt die rechte Hand zur Snare.',
           (zeile(HH=HH16_BEIDE, SN=SN24_RECHTS, BD=BD13),
            zeile(HH=HH16_BEIDE, SN=SN24_RECHTS, BD=[kick16(0, 8, 10)] * 3 + [kick16(0, 3, 8, 10)])),
           60, 95, pruefung=True),
    Uebung('groove.2.ghost', 'groove', 2, 'Ghost notes',
           'Leise Snare-Schläge (Ghost Notes) zwischen den lauten: Zeile 1 auf 1a und 3a, Zeile 2 auf 2+ und 4+.',
           (zeile(HH=HH8, SN=SN_GHOST_A, BD=BD13), zeile(HH=HH8, SN=SN_GHOST_UND, BD=BD13)), 60, 90),
    Uebung('groove.2.ride', 'groove', 2, 'Ride and ride bell',
           'Zeile 1 auf dem Ride in Achteln, Zeile 2 auf der Ride-Glocke in Vierteln — die Glocke klingt heller.',
           (zeile(RD=RD8, SN=SN24, BD=[BD13, BD_1_3_3U, BD13, BD_1_3_3U]), zeile(RB=RB4, SN=SN24, BD=BD13)),
           65, 100),
    Uebung('groove.3.halftime', 'groove', 3, 'Half time',
           'Snare nur auf der 3 — der Song wirkt halb so schnell, obwohl das Tempo gleich bleibt.',
           (zeile(HH=HH8, SN=SN3, BD=[BD_HALF, BD_HALF, BD_HALF, BD_HALF_4]),), 70, 110, pruefung=True),
    Uebung('groove.3.shuffle', 'groove', 3, 'Shuffle',
           'Die Hi-Hat spielt die erste und dritte Note jeder Triole — „lang-kurz“, wie ein hüpfender Gang.',
           (zeile(HH=HH_SHUFFLE, SN=SN_SHUFFLE, BD=BD13),), 60, 100),
    Uebung('groove.3.kick16', 'groove', 3, 'Sixteenth kick patterns',
           '16tel-Kick-Figuren unter Achtel-Hi-Hat — manche Kicks fallen zwischen zwei Hi-Hat-Schläge.',
           (zeile(HH=HH8, SN=SN24, BD=[kick16(0, 3, 8, 10)] * 3 + [kick16(0, 2, 3, 8, 11)]),
            zeile(HH=HH8, SN=SN24, BD=[kick16(0, 6, 8), kick16(0, 3, 8, 11), kick16(0, 6, 8), kick16(0, 7, 8, 10)])),
           60, 95),
    Uebung('groove.3.disco', 'groove', 3, 'Disco beat',
           'Hi-Hat auf den Zählzeiten zu, auf den „und“s offen, Kick auf jeder Viertel.',
           (zeile(HH=HH_ZU, HO=HH_ZU_OFFEN, SN=SN24, BD=BD_VIERTEL),), 80, 120,
           klingt_wie='Disco-Klassiker der späten 70er'),
]
