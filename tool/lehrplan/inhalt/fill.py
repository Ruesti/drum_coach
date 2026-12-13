"""Fills und Übergänge, Stufe 1: 3 Takte Groove + 1 Takt Fill, danach sauber zurück auf die 1."""
from modell import Uebung

from ._bau import FILL_4, FILL_34, FILL_34_TOMS, mit_fill

UEBUNGEN = [
    Uebung('fill.1.auf_vier', 'fill', 1, 'One-beat fill',
           'Zwei Achtel auf der Snare auf der 4, dann ohne Lücke zurück in den Beat.',
           (mit_fill(FILL_4),), 65, 95),
    Uebung('fill.1.drei_vier', 'fill', 1, 'Two-beat fill',
           'Vier Achtel auf der Snare über 3 und 4 — Hände abwechselnd, rechts beginnt.',
           (mit_fill(FILL_34),), 65, 95),
    Uebung('fill.1.crash_eins', 'fill', 1, 'Fill into the crash',
           'Nach dem Fill landen Crash und Kick zusammen auf der 1 — das ist der Teilwechsel im Song.',
           (mit_fill(FILL_4, crash=True), mit_fill(FILL_34, crash=True)), 65, 95, pruefung=True),
    Uebung('fill.1.toms', 'fill', 1, 'First tom fill',
           'Snare auf 3 und 3+, dann Hänge-Tom und Stand-Tom — die Hände wandern nach rechts.',
           (mit_fill(FILL_34_TOMS), mit_fill(FILL_34_TOMS, crash=True)), 60, 90),
]
