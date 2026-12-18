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

# ── Stufe 2 und 3 ────────────────────────────────────────────────────────────
from ._bau import HH16, SN24, kick16  # noqa: E402

UEBUNGEN += [
    Uebung('lesen.2.sechzehntel', 'lesen', 2, 'Sixteenth rhythms',
           'Achtel und 16tel gemischt — „1 e + a“ laut mitzählen, die Kick zählt die Viertel.',
           (zeile(SN=['R8 R16 L16 R8 R16 L16 R8 R16 L16 R8 R16 L16',
                      'R16 L16 R8 R16 L16 R8 R16 L16 R8 R16 L16 R8',
                      'R16 -16 R16 L16 R16 -16 R16 L16 R8 L8 R8 L8',
                      'R16 L16 R16 L16 R8 L8 R4 -4'], BD=BD_VIERTEL),), 55, 85, pruefung=True),
    Uebung('lesen.2.punktiert', 'lesen', 2, 'Dotted notes',
           'Der Punkt macht eine Note um die Hälfte länger — eine punktierte Viertel dauert drei Achtel.',
           (zeile(SN=['R4. L8 R4. L8', 'R8. L16 R8. L16 R8. L16 R8. L16',
                      'R4. L8 R8. L16 R8 L8', 'R2. -4'], BD=BD_VIERTEL),), 55, 80),
    Uebung('lesen.2.pausen16', 'lesen', 2, 'Sixteenth rests',
           '16tel-Pausen an verschiedenen Stellen — in jeder Pause im Kopf weiterzählen.',
           (zeile(SN=['-16 R16 L16 R16 -16 R16 L16 R16 -16 R16 L16 R16 -16 R16 L16 R16',
                      'R16 -16 -16 L16 R16 -16 -16 L16 R16 -16 -16 L16 R16 -16 -16 L16',
                      '-8 R16 L16 -8 R16 L16 R4 -4',
                      'R16 L16 -8 R16 L16 -8 R2'], BD=BD_VIERTEL),), 55, 80),
    Uebung('lesen.3.triolen_mix', 'lesen', 3, 'Triplets mixed in',
           'Achtel, Triolen und 16tel wechseln innerhalb eines Takts — vor dem Spielen jede Zählzeit einordnen.',
           (zeile(SN=['3(R8 L8 R8) 3(L8 R8 L8) R8 L8 R8 L8', 'R4 3(R8 L8 R8) R16 L16 R16 L16 R4',
                      '3(R4 L4 R4) R2', '3(R8 -8 R8) 3(L8 -8 L8) R4 -4'], BD=BD_VIERTEL),), 55, 80),
    Uebung('lesen.3.synkopen', 'lesen', 3, 'Syncopation',
           'Viertel, die zwischen den Zählzeiten beginnen — die Kick zeigt, wo die Zählzeit ist.',
           (zeile(SN=['R8 L4 R8 L8 R4 L8', '-8 R4 L4 R4 L8', 'R8 L4 R8 -8 L4 R8', 'R4. L4. R4'],
                  BD=BD_VIERTEL),), 55, 85, pruefung=True),
    Uebung('lesen.3.beat_je_takt', 'lesen', 3, 'A new beat every bar',
           '16tel-Hi-Hat, und jeder Takt hat eine andere Kick-Figur — vorher die Kick-Stimme lesen, dann spielen.',
           (zeile(HH=HH16, SN=SN24, BD=[kick16(0, 3, 8), kick16(0, 6, 10), kick16(2, 8, 11),
                                       kick16(0, 7, 8, 14)]),), 55, 85),
]
