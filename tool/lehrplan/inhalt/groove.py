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
