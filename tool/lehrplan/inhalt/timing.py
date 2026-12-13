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

# ── Stufe 2 und 3 ────────────────────────────────────────────────────────────
from ._bau import HH8, HH16, HH_SHUFFLE, SN3, SN24, SN_GHOST_UND, SN_SHUFFLE, BD13  # noqa: E402

WECHSEL = ['R8 L8 R8 L8 3(R8 L8 R8) 3(L8 R8 L8)',
           '3(R8 L8 R8) 3(L8 R8 L8) R16 L16 R16 L16 R16 L16 R16 L16',
           'R16 L16 R16 L16 R16 L16 R16 L16 R8 L8 R8 L8',
           'R4 L4 R4 -4']

UEBUNGEN += [
    Uebung('timing.2.eins16', 'timing', 2, 'Sixteenths with click on one',
           '16tel-Hi-Hat, der Klick kommt nur auf die 1 — die 16tel dürfen nicht schneller werden.',
           (zeile(HH=HH16, SN=SN24, BD=BD13),), 55, 85, klick=Klick('eins'), pruefung=True),
    Uebung('timing.2.ghost_zwei_vier', 'timing', 2, 'Ghost groove, click on 2 and 4',
           'Klick nur mit der Snare auf 2 und 4, die Ghost Notes auf 2+ und 4+ sitzen genau dazwischen.',
           (zeile(HH=HH8, SN=SN_GHOST_UND, BD=BD13),), 65, 95, klick=Klick('zwei_vier')),
    Uebung('timing.2.wechsel', 'timing', 2, 'Changing subdivisions',
           'Die Unterteilung wechselt alle zwei Zählzeiten, der Kick-Puls bleibt stur gleich.',
           (zeile(SN=WECHSEL, BD=BD_VIERTEL),), 55, 80),
    Uebung('timing.2.langsam', 'timing', 2, 'Slow groove',
           'Sehr langsam, Klick nur auf 2 und 4 — die langen Lücken gleichmäßig ausfüllen, nicht eilen.',
           (zeile(**rock()),), 45, 60, klick=Klick('zwei_vier')),
    Uebung('timing.3.eins_aussetzer', 'timing', 3, 'One-click drop-out',
           'Klick nur auf der 1 und dann zwei Takte gar nicht — beim Wiederkommen genau zusammen sein.',
           (zeile(HH=HH8, SN=SN24, BD=BD13),), 70, 110, klick=Klick('eins', 2, 2), pruefung=True),
    Uebung('timing.3.halftime_klick', 'timing', 3, 'Half time against 2 and 4',
           'Klick auf 2 und 4, die Snare nur auf der 3 — lass dich nicht vom Klick zur Snare ziehen.',
           (zeile(HH=HH8, SN=SN3, BD='K4 -8 K8 -2'),), 70, 110, klick=Klick('zwei_vier')),
    Uebung('timing.3.shuffle_eins', 'timing', 3, 'Shuffle with click on one',
           'Shuffle mit Klick nur auf der 1 — das „lang-kurz“ bleibt in jedem Takt gleich.',
           (zeile(HH=HH_SHUFFLE, SN=SN_SHUFFLE, BD=BD13),), 60, 100, klick=Klick('eins')),
]
