"""Noten lesen, Stufe 1: Notenwerte und Pausen auf der Snare über einem Kick-Puls."""
from modell import Uebung

from ._bau import BD_VIERTEL, zeile

UEBUNGEN = [
    Uebung('lesen.1.notenwerte', 'lesen', 1, 'Note values',
           'Ganze, Halbe, Viertel — die Kick zählt die Viertel, die Snare zeigt, wie lang ein Wert ist.',
           (zeile(SN=['R1', 'R2 L2', 'R4 L4 R4 L4', 'R2 L4 R4'], BD=BD_VIERTEL),), 60, 80),
    Uebung('lesen.1.viertelpausen', 'lesen', 1, 'Quarter rests',
           'Pausen sind Teil der Musik — in jeder Pause weiterzählen, nicht anhalten.',
           (zeile(SN=['R4 -4 L4 -4', '-4 R4 -4 L4', 'R4 L4 -4 R4', '-2 R4 L4'], BD=BD_VIERTEL),), 60, 80),
    Uebung('lesen.1.achtel', 'lesen', 1, 'Eighth notes',
           'Achtel und Viertel gemischt — „1 und 2 und" laut mitzählen.',
           (zeile(SN=['R8 L8 R4 L8 R8 L4', 'R4 L8 R8 L4 R8 L8', 'R8 L8 R8 L8 R4 L4', 'R4 L4 R8 L8 R4'],
                  BD=BD_VIERTEL),), 60, 80),
    Uebung('lesen.1.gemischt', 'lesen', 1, 'Mixed reading',
           'Viertel, Achtel und Achtel-Pausen — erst lesen, dann spielen.',
           (zeile(SN=['R4 -8 L8 R4 L4', '-8 R8 L8 R8 -4 L4', 'R8 L8 -8 R8 L4 -4', 'R4 L8 R8 -8 L8 R4'],
                  BD=BD_VIERTEL),), 60, 85, pruefung=True),
]
