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

# ── Stufe 2 und 3 ────────────────────────────────────────────────────────────
from ._bau import (FILL_16_AUF_4, FILL_16_DREI_VIER, FILL_16_RUNDE, FILL_16_SN_TOMS,  # noqa: E402
                   FILL_TRIOLE_DREI_VIER, HH8_BIS_3, PAUSE, mit_fill2)

FILL_GANZ8 = dict(HH=PAUSE, SN='R8 L8 R8 L8 R8 L8 R8 L8')
FILL_HAND_FUSS = dict(HH=HH8_BIS_3, SN='-4 L4 R16 L16 -8 R16 L16 -8', BD='K4 -4 -8 K8 -8 K8')

UEBUNGEN += [
    Uebung('fill.2.sechzehntel_vier', 'fill', 2, 'Sixteenth fill on four',
           'Vier 16tel auf der Snare auf der 4, dann Crash und Kick zusammen auf die 1.',
           (mit_fill2(FILL_16_AUF_4),), 65, 95),
    Uebung('fill.2.sechzehntel_drei_vier', 'fill', 2, 'Sixteenth fill on three and four',
           'Acht 16tel über 3 und 4, rechts beginnt — gleichmäßig laut bis zur letzten Note.',
           (mit_fill2(FILL_16_DREI_VIER, crash=False),), 60, 90, pruefung=True),
    Uebung('fill.2.triolen', 'fill', 2, 'Triplet fill',
           'Zwei Achtel-Triolen über 3 und 4 — „Tri-o-le, Tri-o-le“ mitsprechen, dann Crash auf die 1.',
           (mit_fill2(FILL_TRIOLE_DREI_VIER),), 60, 90),
    Uebung('fill.2.ganzer_takt', 'fill', 2, 'One-bar fill',
           'Ein ganzer Takt Achtel auf der Snare, die Kick spielt weiter auf 1 und 3.',
           (mit_fill2(FILL_GANZ8),), 65, 100),
    Uebung('fill.3.runde16', 'fill', 3, 'Sixteenth fill around the kit',
           'Ein Takt 16tel, jede Zählzeit eine Trommel: Snare, Tom 1, Tom 2, Stand-Tom — dann Crash.',
           (mit_fill2(FILL_16_RUNDE),), 60, 90, pruefung=True),
    Uebung('fill.3.snare_toms16', 'fill', 3, 'Snare-tom sixteenth fill',
           '16tel über 3 und 4: vier auf der Snare (die 3), zwei auf Tom 1, zwei auf der Stand-Tom.',
           (mit_fill2(FILL_16_SN_TOMS),), 60, 90),
    Uebung('fill.3.hand_fuss', 'fill', 3, 'Hand-foot fill',
           'Zwei 16tel mit den Händen, dann ein Kick — die Füße werden Teil des Fills.',
           (mit_fill2(FILL_HAND_FUSS, crash=False),), 55, 85),
]
