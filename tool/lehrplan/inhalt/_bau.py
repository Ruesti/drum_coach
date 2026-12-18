"""Takt-Bausteine für die Lehrplan-Inhalte (je ein 4/4-Takt in sheetlang).

Rechte Hand spielt Hi-Hat/Ride/Crash, linke Hand die Snare im Groove; in Fills
spielen beide Hände, die Hi-Hat pausiert dort.
"""
from __future__ import annotations

PAUSE = '-1'

# Hände: Becken
HH4 = 'R4 R4 R4 R4'
HH8 = 'R8 R8 R8 R8 R8 R8 R8 R8'
HH8_OHNE_1 = '-8 R8 R8 R8 R8 R8 R8 R8'  # die Eins gehört dem Crash
HH8_BIS_4 = 'R8 R8 R8 R8 R8 R8 -4'  # Fill auf der 4
HH8_BIS_3 = 'R8 R8 R8 R8 -2'  # Fill auf 3 und 4
RD8 = HH8
RD8_OHNE_1 = HH8_OHNE_1
C1_EINS = 'R8 -8 -4 -2'

# Snare im Groove
SN24 = '-4 L4 -4 L4'

# Kick
BD13 = 'K4 -4 K4 -4'
BD_VIERTEL = 'K4 K4 K4 K4'
BD_ACHTEL = 'K8 K8 K8 K8 K8 K8 K8 K8'
BD_1_3_3U = 'K4 -4 K8 K8 -4'
BD_1_1U_3 = 'K8 K8 -4 K4 -4'
BD_1_3U = 'K4 -4 -8 K8 -4'
BD_1U_3U = '-8 K8 -4 -8 K8 -4'
BD_DOPPEL = 'K8 K8 -4 K8 K8 -4'
BD_UNDS = '-8 K8 -8 K8 -8 K8 -8 K8'


def kick_auf(achtel: int) -> str:
    """Ein Kick auf dem Achtel-Platz 0..7 (1, 1+, 2, 2+, …)."""
    return ' '.join('K8' if i == achtel else '-8' for i in range(8))


def akzente(spur_hand: str, plaetze: set[int]) -> str:
    """Achtel einer Hand, Akzent auf den Achtel-Plätzen in [plaetze]."""
    return ' '.join(f'{spur_hand}8>' if i in plaetze else f'{spur_hand}8' for i in range(8))


def zeile(**spuren: str | list[str]) -> str:
    """Eine 4-Takt-Zeile; je Spur ein Takt (gilt für alle 4) oder eine Liste aus 4 Takten."""
    out = []
    for key, takte in spuren.items():
        if isinstance(takte, str):
            takte = [takte] * 4
        if len(takte) != 4:
            raise ValueError(f'{key}: {len(takte)} Takte statt 4')
        out.append(f'{key}: ' + ' | '.join(takte))
    return '\n'.join(out)


def rock(bd4: str = BD13, bd: str = BD13) -> dict[str, list[str]]:
    """Rock-Beat über 4 Takte, Kick im vierten Takt wählbar."""
    return dict(HH=[HH8] * 4, SN=[SN24] * 4, BD=[bd, bd, bd, bd4])


# Fill-Takte: Hände-Spuren des vierten Takts (Hi-Hat pausiert ab dem Fill)
FILL_4 = dict(HH=HH8_BIS_4, SN='-4 L4 -4 R8 L8')
FILL_34 = dict(HH=HH8_BIS_3, SN='-4 L4 R8 L8 R8 L8')
# Tom 1 und Stand-Tom beide rechts: die Arme kreuzen nicht
FILL_34_TOMS = dict(HH=HH8_BIS_3, SN='-4 L4 R8 L8 -4', T1='-2 -4 R8 -8', F1='-2 -4 -8 R8')


def mit_fill(fill: dict[str, str], crash: bool = False, bd: str = BD13) -> str:
    """3 Takte Rock-Beat + Fill-Takt; mit [crash] Crash auf der 1 von Takt 1 (nach dem Fill)."""
    hh = [HH8_OHNE_1 if crash else HH8, HH8, HH8, fill['HH']]
    sp: dict[str, list[str]] = dict(HH=hh, SN=[SN24, SN24, SN24, fill['SN']], BD=[bd] * 4)
    for k in ('T1', 'F1'):
        if k in fill:
            sp[k] = [PAUSE, PAUSE, PAUSE, fill[k]]
    if crash:
        sp['C1'] = [C1_EINS, PAUSE, PAUSE, PAUSE]
    return zeile(**sp)


# ── Stufe 2/3 ────────────────────────────────────────────────────────────────

def raster16(zeichen: str, plaetze: set[int], *, ghost: set[int] = frozenset(),
             akzent: set[int] = frozenset()) -> str:
    """Ein Takt im 16tel-Raster (Plätze 0..15): Schlag [zeichen] auf [plaetze], sonst Pause."""
    out = []
    for i in range(16):
        if i in plaetze:
            out.append(f'{zeichen}16' + ('g' if i in ghost else '') + ('>' if i in akzent else ''))
        else:
            out.append('-16')
    return ' '.join(out)


def kick16(*plaetze: int) -> str:
    """Kick auf den 16tel-Plätzen (0 = 1, 1 = 1e, 2 = 1+, 3 = 1a, 4 = 2, …)."""
    return raster16('K', set(plaetze))


HH16 = raster16('R', set(range(16)))  # 16tel mit einer Hand
# 16tel mit beiden Händen; die rechte spielt auf 2 und 4 die Snare
HH16_BEIDE = 'R16 L16 R16 L16 -16 L16 R16 L16 R16 L16 R16 L16 -16 L16 R16 L16'
SN24_RECHTS = '-4 R16 -16 -8 -4 R16 -16 -8'
RB4 = 'R4 R4 R4 R4'  # Ride-Glocke Viertel

# Ghost Notes (linke Hand) vor bzw. nach dem Backbeat
SN_GHOST_A = '-8. L16g L4 -8. L16g L4'  # 1a und 3a leise, 2 und 4 laut
SN_GHOST_UND = '-4 L8 L8g -4 L8 L8g'  # 2+ und 4+ leise

# Half Time: Snare nur auf der 3
SN3 = '-2 L4 -4'
# Shuffle: Achtel-Triolen, mittlere Note fehlt
HH_SHUFFLE = '3(R8 -8 R8) 3(R8 -8 R8) 3(R8 -8 R8) 3(R8 -8 R8)'
SN_SHUFFLE = '-4 L4 -4 L4'

# Hi-Hat-Fuß
HP24 = '-4 P4 -4 P4'
HP_VIERTEL = 'P4 P4 P4 P4'

# Doublebass (Fußseite r/l)
DB8 = 'K8r K8l K8r K8l K8r K8l K8r K8l'
DB16_AUF_4 = 'K4 -4 K4 K16r K16l K16r K16l'
DB16 = ' '.join(['K16r K16l'] * 8)

# Fills Stufe 2
FILL_16_AUF_4 = dict(HH=HH8_BIS_4, SN='-4 L4 -4 R16 L16 R16 L16')
FILL_16_DREI_VIER = dict(HH=HH8_BIS_3, SN='-4 L4 R16 L16 R16 L16 R16 L16 R16 L16')
FILL_TRIOLE_DREI_VIER = dict(HH=HH8_BIS_3, SN='-4 L4 3(R8 L8 R8) 3(L8 R8 L8)')
# Fills Stufe 3: ganzer Takt 16tel, je Zählzeit eine Trommel
FILL_16_RUNDE = dict(HH=PAUSE, SN='R16 L16 R16 L16 -4 -2', T1='-4 R16 L16 R16 L16 -2',
                     T2='-2 R16 L16 R16 L16 -4', F1='-2 -4 R16 L16 R16 L16')
FILL_16_SN_TOMS = dict(HH=HH8_BIS_3, SN='-4 L4 R16 L16 R16 L16 -4', T1='-2 -4 R16 L16 -8',
                       F1='-2 -4 -8 R16 L16')


def ohne_erste(takt: str) -> str:
    """Erster Schlag des Takts wird zur Pause gleicher Länge (die Eins gehört dem Crash)."""
    tok = takt.split()
    if tok and tok[0][0] in 'RL':
        wert = ''.join(c for c in tok[0][1:] if c.isdigit() or c == '.')
        tok[0] = '-' + wert
    return ' '.join(tok)


def mit_fill2(fill: dict[str, str], crash: bool = True, bd: str = BD13, hh: str = HH8,
              sn: str = SN24) -> str:
    """Wie mit_fill, aber Groove-Hände wählbar und alle Tom-Spuren (T1, T2, F1) möglich."""
    erste = ohne_erste(hh) if crash else hh
    sp: dict[str, list[str]] = dict(HH=[erste, hh, hh, fill['HH']], SN=[sn, sn, sn, fill['SN']],
                                    BD=[bd, bd, bd, fill.get('BD', bd)])
    for k in ('T1', 'T2', 'F1'):
        if k in fill:
            sp[k] = [PAUSE, PAUSE, PAUSE, fill[k]]
    if crash:
        sp['C1'] = [C1_EINS, PAUSE, PAUSE, PAUSE]
    return zeile(**sp)
