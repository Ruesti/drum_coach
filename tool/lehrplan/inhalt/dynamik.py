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

# ── Stufe 2 und 3 ────────────────────────────────────────────────────────────
from ._bau import BD_VIERTEL, HH16, raster16  # noqa: E402


def _sn16(akzent_platz: int) -> str:
    """16tel R L R L auf der Snare: Akzent auf dem Platz [akzent_platz] jeder Zählzeit, Rest Ghost."""
    return ' '.join(f'{"RL"[i % 2]}16' + ('>' if i % 4 == akzent_platz else 'g') for i in range(16))


UEBUNGEN += [
    Uebung('dynamik.2.akzent_ghost', 'dynamik', 2, 'Accents and ghosts',
           '16tel auf der Snare: laut auf jeder Zählzeit, alles andere ganz leise — zwei Lautstärken, nicht drei.',
           (zeile(SN=_sn16(0), BD=BD_VIERTEL),), 60, 90, pruefung=True),
    Uebung('dynamik.2.hh16_akzent', 'dynamik', 2, 'Accented sixteenth hi-hat',
           '16tel auf der Hi-Hat mit einer Hand, Akzent auf jeder Zählzeit — die leisen 16tel aus dem Handgelenk.',
           (zeile(HH=raster16('R', set(range(16)), akzent={0, 4, 8, 12}), SN=SN24, BD=BD13),), 55, 85),
    Uebung('dynamik.2.ghost_und', 'dynamik', 2, 'Ghost notes on 1+ and 3+',
           'Leise Snare auf 1+ und 3+, laut auf 2 und 4 — der Backbeat mindestens doppelt so laut.',
           (zeile(HH=HH8, SN='-8 L8g L4 -8 L8g L4', BD=BD13),), 65, 95),
    Uebung('dynamik.3.akzent_wandert16', 'dynamik', 3, 'Moving sixteenth accent',
           'Der Akzent rückt jeden Takt eine 16tel weiter: auf der Zählzeit, auf „e“, auf „und“, auf „a“.',
           (zeile(SN=[_sn16(p) for p in range(4)], BD=BD_VIERTEL),), 55, 85, pruefung=True),
    Uebung('dynamik.3.flams', 'dynamik', 3, 'Flams',
           'Ein leiser Vorschlag knapp vor dem lauten Schlag, abwechselnd rechts und links — nie gleichzeitig.',
           (zeile(SN=['R4f L4f R4f L4f', 'R8f L8f R8f L8f R4f L4f', 'R4f L4f R4f L4f', 'R8f L8f R8f L8f R2f'],
                  BD=BD_VIERTEL),), 50, 80),
    Uebung('dynamik.3.drags', 'dynamik', 3, 'Drags',
           'Zwei leise Vorschläge vor jedem Schlag, wie ein kurzes „brrr-tak“ — abwechselnd rechts und links.',
           (zeile(SN=['R4d L4d R4d L4d', 'R4d -4 L4d -4'] * 2, BD=BD_VIERTEL),), 50, 80),
    Uebung('dynamik.3.hh16_groove', 'dynamik', 3, 'Sixteenth hi-hat with ghosts',
           '16tel-Hi-Hat mit Akzent auf den Zählzeiten und Ghost Notes auf 2+ und 4+ — drei Lautstärken auf einmal.',
           (zeile(HH=raster16('R', set(range(16)) - {4, 12}, akzent={0, 8}),
                  SN='-4 L16> -16 L8g -4 L16> -16 L8g', BD=BD13),), 55, 85),
]
