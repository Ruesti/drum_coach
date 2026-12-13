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

# ── Stufe 2 und 3 ────────────────────────────────────────────────────────────
from ._bau import DB8, DB16, DB16_AUF_4, HH4, HP24, HP_VIERTEL, RD8, kick16  # noqa: E402

UEBUNGEN += [
    Uebung('fuss.2.eins_a', 'fuss', 2, 'Kick on 1a',
           'Kick auf der 1a, der 16tel direkt vor der 2 — kurz und genau, nicht schleppen.',
           (zeile(HH=HH8, SN=SN24, BD=[kick16(0, 3, 8)] * 3 + [kick16(0, 3, 8, 10)]),), 60, 90),
    Uebung('fuss.2.vor_snare', 'fuss', 2, 'Kick before the snare',
           'Kick auf 1, 1a, 3 und 3a — die 1a und die 3a direkt vor dem Snare-Schlag.',
           (zeile(HH=HH8, SN=SN24, BD=[kick16(0, 3, 8, 11)] * 3 + [kick16(0, 3, 8, 10, 11)]),), 60, 90),
    Uebung('fuss.2.doppel16', 'fuss', 2, 'Sixteenth double kicks',
           'Zwei schnelle Kicks auf 1 1e und 3 3e — der zweite so laut wie der erste.',
           (zeile(HH=HH8, SN=SN24, BD=[kick16(0, 1, 8, 9)] * 3 + [kick16(0, 1, 8, 9, 10)]),), 55, 85,
           pruefung=True),
    Uebung('fuss.2.mix16', 'fuss', 2, 'Sixteenth kick mix',
           'Jeder Takt eine andere 16tel-Kick-Figur — vorher lesen, dann spielen.',
           (zeile(HH=HH8, SN=SN24, BD=[kick16(0, 6, 8), kick16(0, 3, 8, 10), kick16(0, 2, 3, 8),
                                       kick16(0, 8, 10, 11)]),), 55, 85),
    Uebung('fuss.3.hihat_fuss', 'fuss', 3, 'Hi-hat foot on 2 and 4',
           'Der linke Fuß tritt die Hi-Hat auf 2 und 4 zur Snare, die rechte Hand spielt den Ride.',
           (zeile(RD=RD8, SN=SN24, BD=BD13, HP=HP24),), 60, 100),
    Uebung('fuss.3.hihat_viertel', 'fuss', 3, 'Hi-hat foot on every beat',
           'Hi-Hat-Fuß auf jeder Viertel, auch wenn die Kick auf 1 mitspielt — beide Füße gleichzeitig.',
           (zeile(RD=RD8, SN=SN24, BD=[kick16(0, 10)] * 3 + [kick16(0, 6, 10)], HP=HP_VIERTEL),), 60, 95),
    Uebung('fuss.3.doublebass8', 'fuss', 3, 'Double bass eighths',
           'Doublebass in Achteln rechts-links, Ride in Vierteln (der linke Fuß ist nicht auf der Hi-Hat); in Takt 4 ein 16tel-Lauf auf der 4.',
           (zeile(RD=HH4, SN=SN24, BD=[DB8, DB8, DB8, DB16_AUF_4]),), 60, 100, pruefung=True),
    Uebung('fuss.3.doublebass16', 'fuss', 3, 'Double bass sixteenths',
           'Takt für Takt Achtel und 16tel im Wechsel — erst langsam, beide Füße gleich laut.',
           (zeile(RD=HH4, SN=SN24, BD=[DB8, DB16, DB8, DB16]),), 50, 90),
]
