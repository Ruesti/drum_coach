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

# ── Stufe 2 und 3 ────────────────────────────────────────────────────────────
from ._bau import (BD13 as _BD13, HH16, HH_SHUFFLE, RB4, RD8, SN_GHOST_A, kick16,  # noqa: E402
                   raster16)

BD_HALF = 'K4 -8 K8 -2'
SN_HALF_GHOST = '-8. L16g -8 L8g L4 -8 L8g'  # 1a, 2+ leise; 3 laut; 4+ leise
SN_SHUFFLE_GHOST = '3(-8 -8 L8g) 3(L8 -8 L8g) 3(-8 -8 L8g) 3(L8 -8 L8g)'
HP_UNDS = '-8 P8 -8 P8 -8 P8 -8 P8'

UEBUNGEN += [
    Uebung('koord.2.ghost_kick', 'koord', 2, 'Ghost notes over kick figures',
           'Ghost Notes auf 1a und 3a bleiben gleich, die Kick spielt jeden Takt eine andere 16tel-Figur.',
           (zeile(HH=HH8, SN=SN_GHOST_A, BD=[kick16(0, 8), kick16(0, 6, 8), kick16(0, 8, 10), kick16(0, 6, 8, 10)]),),
           60, 90, pruefung=True),
    Uebung('koord.2.kick16_wandert', 'koord', 2, 'Moving sixteenth kick',
           'Ein Zusatz-Kick wandert jeden Takt weiter: 2e, 2+, 2a, 3a — die Hände bleiben stur.',
           (zeile(HH=HH8, SN=SN24, BD=[kick16(0, 8, p) for p in (5, 6, 7, 11)]),), 60, 90),
    Uebung('koord.2.glocke_unds', 'koord', 2, 'Bell on the beat, kick on the and',
           'Ride-Glocke auf den Zählzeiten, Kick auf den „und“s, Snare auf 2 und 4.',
           (zeile(RB=RB4, SN=SN24, BD=BD_UNDS),), 65, 100),
    Uebung('koord.2.ostinato', 'koord', 2, 'Hands change, feet stay',
           'Die Kick-Figur bleibt gleich, die Hi-Hat wechselt jeden Takt: Achtel, 16tel, Viertel, Achtel.',
           (zeile(HH=[HH8, HH16, HH4, HH8], SN=SN24, BD=kick16(0, 3, 8, 11)),), 60, 90),
    Uebung('koord.3.halftime_ghost', 'koord', 3, 'Half time with ghost notes',
           'Laut nur auf der 3, leise auf 1a, 2+ und 4+ — die Ghost Notes kaum hörbar.',
           (zeile(HH=HH8, SN=SN_HALF_GHOST, BD=BD_HALF),), 65, 100, pruefung=True),
    Uebung('koord.3.vier_gliedmassen', 'koord', 3, 'All four limbs',
           'Ride in Achteln, Snare auf 2 und 4, Kick auf 1 und 3, Hi-Hat-Fuß auf jedem „und“.',
           (zeile(RD=RD8, SN=SN24, BD=_BD13, HP=HP_UNDS),), 55, 90),
    Uebung('koord.3.shuffle_ghost', 'koord', 3, 'Shuffle with ghost notes',
           'Shuffle auf der Hi-Hat, Ghost Note auf dem letzten Triolen-Achtel vor jeder Zählzeit.',
           (zeile(HH=HH_SHUFFLE, SN=SN_SHUFFLE_GHOST, BD=_BD13),), 55, 90),
    Uebung('koord.3.linear', 'koord', 3, 'Linear groove',
           'Nie zwei Teile gleichzeitig: Kick, Hi-Hat und Snare wechseln sich in 16teln ab.',
           (zeile(HH=raster16('R', {1, 2, 6, 9, 10, 14}), SN=raster16('L', {4, 12}), BD=kick16(0, 3, 8, 11)),),
           55, 90),
]
