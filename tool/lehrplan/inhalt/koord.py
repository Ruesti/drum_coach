"""Koordination, Stufe 1: Hände und Füße unabhängig voneinander."""
from modell import Uebung

from ._bau import BD13, BD_ACHTEL, BD_UNDS, HH4, HH8, SN24, kick_auf, zeile

HH_WECHSEL = 'R8 -8 R8 -8 R8 -8 R8 -8'
SN_WECHSEL = '-8 L8 -8 L8 -8 L8 -8 L8'

UEBUNGEN = [
    Uebung('koord.1.kick_wandert', 'koord', 1, 'Moving kick',
           'Hände spielen den Beat, die Kick rückt jeden Takt einen Achtel-Platz weiter.',
           (zeile(HH=HH8, SN=SN24, BD=[kick_auf(i) for i in range(4)]),
            zeile(HH=HH8, SN=SN24, BD=[kick_auf(i) for i in range(4, 8)])), 60, 85),
    Uebung('koord.1.offbeat_kick', 'koord', 1, 'Off-beat kick',
           'Kick nur auf den „und“s, die Snare bleibt fest auf 2 und 4 — in Takt 4 zurück auf 1 und 3.',
           (zeile(HH=HH8, SN=SN24, BD=[BD_UNDS, BD_UNDS, BD_UNDS, BD13]),), 60, 85),
    Uebung('koord.1.viertel_achtel', 'koord', 1, 'Quarter hands, eighth feet',
           'Hi-Hat in Vierteln, Kick in Achteln — der Fuß ist doppelt so schnell; Takt 4 Kick auf 1 und 3 zum Durchatmen.',
           (zeile(HH=HH4, SN=SN24, BD=[BD_ACHTEL, BD_ACHTEL, BD_ACHTEL, BD13]),), 60, 85),
    Uebung('koord.1.haende_wechsel', 'koord', 1, 'Alternating hands groove',
           'Rechts Hi-Hat, links Snare im Wechsel auf jeder Achtel, Kick auf 1 und 3.',
           (zeile(HH=[HH_WECHSEL, HH_WECHSEL, HH_WECHSEL, HH8], SN=[SN_WECHSEL, SN_WECHSEL, SN_WECHSEL, SN24],
                  BD=BD13),), 60, 90, pruefung=True),
]
