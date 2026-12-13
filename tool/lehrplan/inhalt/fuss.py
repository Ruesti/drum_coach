"""Füße, Stufe 1: Kick-Figuren unter gleichbleibenden Händen."""
from modell import Uebung

from ._bau import (BD13, BD_1_1U_3, BD_1_3_3U, BD_1_3U, BD_1U_3U, BD_DOPPEL, BD_VIERTEL, HH8, SN24, zeile)

UEBUNGEN = [
    Uebung('fuss.1.viertel', 'fuss', 1, 'Four on the floor',
           'Kick auf jeder Viertel — gleich laut, nicht schneller werden.',
           (zeile(HH=HH8, SN=SN24, BD=BD_VIERTEL),
            zeile(HH=HH8, SN=SN24, BD=[BD13, BD_VIERTEL, BD13, BD_VIERTEL])), 70, 100,
           klingt_wie='Another One Bites the Dust (Queen)'),
    Uebung('fuss.1.unds', 'fuss', 1, 'Kick on the ands',
           'Kick zwischen den Schlägen — zähl „1 und 2 und" laut mit.',
           (zeile(HH=HH8, SN=SN24, BD=[BD_1_3U, BD_1_3U, BD_1_3U, BD_1U_3U]),
            zeile(HH=HH8, SN=SN24, BD=[BD_1U_3U, BD_1_3U, BD_1U_3U, BD_1_3U])), 60, 90),
    Uebung('fuss.1.doppel', 'fuss', 1, 'Double kicks',
           'Zwei Kicks hintereinander, beide gleich laut — der zweite darf nicht verschluckt werden.',
           (zeile(HH=HH8, SN=SN24, BD=[BD_1_1U_3, BD_1_1U_3, BD_1_1U_3, BD_DOPPEL]),
            zeile(HH=HH8, SN=SN24, BD=[BD_1_3_3U, BD_DOPPEL, BD_1_3_3U, BD_DOPPEL])), 60, 90),
    Uebung('fuss.1.mix', 'fuss', 1, 'Kick mix',
           'Jeder Takt eine andere Kick-Figur — vorher lesen, dann spielen.',
           (zeile(HH=HH8, SN=SN24, BD=[BD13, BD_1_3_3U, BD_1_1U_3, BD_1_3U]),
            zeile(HH=HH8, SN=SN24, BD=[BD_1U_3U, BD_DOPPEL, BD_VIERTEL, BD13])), 60, 90, pruefung=True),
]
