"""Dynamik, Stufe 1: Akzente setzen, leise und laut unterscheiden."""
from modell import Uebung

from ._bau import BD13, HH8, SN24, akzente, zeile

HH_ZAEHL = akzente('R', {0, 2, 4, 6})
HH_UND = akzente('R', {1, 3, 5, 7})
SN_LEISE_LAUT = 'R8 L8 R8> L8 R8 L8 R8> L8'

UEBUNGEN = [
    Uebung('dynamik.1.zaehlzeiten', 'dynamik', 1, 'Accents on the beat',
           'Hi-Hat laut auf den Zählzeiten, leise auf den „und“s — der Unterschied soll deutlich hörbar sein.',
           (zeile(HH=HH_ZAEHL, SN=SN24, BD=BD13),), 65, 95),
    Uebung('dynamik.1.unds', 'dynamik', 1, 'Accents on the ands',
           'Jetzt umgekehrt: laut auf den „und“s — klingt treibender, wie bei vielen Rock-Songs.',
           (zeile(HH=HH_UND, SN=SN24, BD=BD13),), 65, 95),
    Uebung('dynamik.1.snare_leise_laut', 'dynamik', 1, 'Soft and loud snare',
           'Achtel auf der Snare, nur 2 und 4 laut — alle anderen Schläge bleiben leise und gleichmäßig.',
           (zeile(SN=SN_LEISE_LAUT, BD=BD13),), 60, 90),
    Uebung('dynamik.1.wanderung', 'dynamik', 1, 'Moving accent',
           'Der Hi-Hat-Akzent wandert jeden Takt eine Zählzeit weiter — Achtung, die Lautstärke wird noch nicht bewertet.',
           (zeile(HH=[akzente('R', {2 * i}) for i in range(4)], SN=SN24, BD=BD13),
            zeile(HH=[akzente('R', {2 * i + 1}) for i in range(4)], SN=SN24, BD=BD13)), 60, 90, pruefung=True),
]
