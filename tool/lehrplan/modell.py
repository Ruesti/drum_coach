"""Datenmodell des Set-Lehrplans: Bereiche, Stufen, Klick, Übung (Spec §3–§5)."""
from __future__ import annotations

from dataclasses import dataclass, field

from sheetlang import TPQ, KitLine, parse_kit_line

BEREICHE: dict[str, str] = {
    'groove': 'Grooves',
    'fill': 'Fills und Übergänge',
    'fuss': 'Füße',
    'koord': 'Koordination',
    'timing': 'Timing',
    'dynamik': 'Dynamik',
    'wege': 'Beweglichkeit ums Set',
    'lesen': 'Noten lesen',
}

STUFEN: dict[int, str] = {
    1: 'Einstieg: Ein Achtel-Rock-Beat sitzt bei 70–100 BPM, mit einfachem Fill am Teilende '
       'und Crash auf der 1.',
    2: 'Grundlagen: Kick-Varianten, 16tel-Hi-Hat, erste Ghost Notes, Fills über eine halbe bis '
       'ganze Taktlänge, Ride statt Hi-Hat.',
    3: 'Aufbau: 16tel-Grooves, Half Time, Shuffle, Hi-Hat-Fuß, erste Doublebass-Figuren, '
       'Fills über die Toms.',
}

PULS_SPUREN = frozenset({'HH', 'HO', 'RD', 'RB', 'HP'})  # Becken, die den Puls halten
MESSBARE_SPUREN = frozenset({'HH', 'HO', 'SN', 'BD'})
TAKT = 4 * TPQ

KLICK_ARTEN: dict[str, str] = {
    'viertel': 'Klick auf jeder Viertel',
    'zwei_vier': 'Klick nur auf 2 und 4',
    'eins': 'Klick nur auf der 1',
    'achtel': 'Klick auf jeder Achtel',
}
_KLICK_TICKS = {
    'viertel': [0, 24, 48, 72],
    'zwei_vier': [24, 72],
    'eins': [0],
    'achtel': list(range(0, TAKT, 12)),
}


@dataclass(frozen=True)
class Klick:
    art: str = 'viertel'
    pause_ab_takt: int = 0  # 1-basiert; 0 = keine Pause
    pause_takte: int = 0

    def text(self) -> str:
        t = KLICK_ARTEN.get(self.art, self.art)
        if self.pause_takte:
            t += f', setzt in Takt {self.pause_ab_takt}–{self.pause_ab_takt + self.pause_takte - 1} aus'
        return t

    def schlaege(self, takte: int) -> list[int]:
        """Klick-Ticks über [takte] Takte; ausgesparte Takte sind leer."""
        if self.art not in _KLICK_TICKS:
            raise ValueError(f'unbekannte Klickart {self.art!r} (bekannt: {", ".join(_KLICK_TICKS)})')
        if self.pause_takte:
            # Der Klick muss vor Zeilenende zurückkommen: erst dann hört man, ob das Tempo hielt.
            if self.pause_ab_takt < 1 or self.pause_ab_takt + self.pause_takte - 1 >= takte:
                raise ValueError(f'Klickpause ab Takt {self.pause_ab_takt} für {self.pause_takte} Takte: '
                                 f'Klick muss vor Takt {takte} zurückkommen')
        stumm = range(self.pause_ab_takt - 1, self.pause_ab_takt - 1 + self.pause_takte)
        return [b * TAKT + t for b in range(takte) if b not in stumm for t in _KLICK_TICKS[self.art]]


@dataclass(frozen=True)
class Uebung:
    id: str
    bereich: str
    stufe: int
    titel: str  # Englisch (App-Sprache)
    hinweis: str  # Deutsch, ein Satz
    zeilen: tuple[str, ...]
    tempo_start: int
    tempo_ziel: int
    klick: Klick = field(default_factory=Klick)
    pruefung: bool = False
    klingt_wie: str | None = None
    app_id: str | None = None
    aufnahme: dict | None = None  # {'datei': Pfad zur Original-Aufnahme (ogg), 'bpm': deren Tempo}

    @property
    def kitlines(self) -> list[KitLine]:
        return [parse_kit_line(z, repeat=True) for z in self.zeilen]

    @property
    def spuren(self) -> set[str]:
        return {t.key for kl in self.kitlines for t in kl.tracks if any(not n.rest for n in t.notes)}

    @property
    def fehlende_spuren(self) -> list[str]:
        return sorted(self.spuren - MESSBARE_SPUREN)

    @property
    def messbar(self) -> bool:
        return not self.fehlende_spuren

    @property
    def zwischenanteil(self) -> float | None:
        """Anteil der Kick-/Snare-Schläge, die zwischen den Becken-Schlägen (Hi-Hat, Ride, Hi-Hat-Fuß)
        liegen; None, wenn kein Becken den Puls hält. 0 = alles fällt mit dem Becken zusammen."""
        from ereignisse import ereignisse
        n = z = 0
        hat_becken = False
        for kl in self.kitlines:
            ev = ereignisse(kl)
            becken = {e.tick for e in ev if e.spur in PULS_SPUREN}
            hat_becken = hat_becken or bool(becken)
            for e in ev:
                if e.spur in ('BD', 'SN'):
                    n += 1
                    z += e.tick not in becken
        return z / n if hat_becken and n else None

    @property
    def gate_art(self) -> str:
        return 'gemessen' if self.messbar else 'selbsturteil'
