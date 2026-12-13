"""Timing, Stufe 1: Tempo halten mit wenig Klick, Unterteilungen wechseln."""
from modell import Klick, Uebung

from ._bau import BD_1_3_3U, BD_VIERTEL, rock, zeile

TREPPE = ['R4 L4 R4 L4', 'R8 L8 R8 L8 R8 L8 R8 L8',
          '3(R8 L8 R8) 3(L8 R8 L8) 3(R8 L8 R8) 3(L8 R8 L8)',
          'R16 L16 R16 L16 R16 L16 R16 L16 R16 L16 R16 L16 R16 L16 R16 L16']

UEBUNGEN = [
    Uebung('timing.1.zwei_vier', 'timing', 1, 'Click on 2 and 4',
           'Der Klick kommt nur mit der Snare — die 1 und 3 musst du selbst fühlen.',
           (zeile(**rock()), zeile(**rock(bd4=BD_1_3_3U))), 70, 100, klick=Klick('zwei_vier')),
    Uebung('timing.1.nur_eins', 'timing', 1, 'Click on one only',
           'Ein Klick pro Takt — dazwischen hältst du das Tempo allein.',
           (zeile(**rock()),), 70, 100, klick=Klick('eins')),
    Uebung('timing.1.aussetzer', 'timing', 1, 'Click drop-out',
           'Der Klick schweigt zwei Takte — wenn er zurückkommt, bist du noch genau mit ihm zusammen.',
           (zeile(**rock()),), 70, 100, klick=Klick('viertel', 2, 2), pruefung=True),
    Uebung('timing.1.treppe', 'timing', 1, 'Subdivision ladder',
           'Viertel, Achtel, Triolen, Sechzehntel auf der Snare — der Puls der Kick bleibt gleich.',
           (zeile(SN=TREPPE, BD=BD_VIERTEL),), 55, 80),
]
