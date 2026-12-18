"""Baut die Schlagzeugklänge der Lehrplan-Seiten aus freien Multisample-Sets (beide CC BY 4.0).

Sets (SFZ-Fassungen von kinwie bei sfzinstruments):
  muldjord — MuldjordKit von Lars Muldjord (Tama Superstar):
             https://github.com/sfzinstruments/DrumGizmo.MuldjordKit
  drs      — DRSKit vom DrumGizmo-Team und Jes Eiler (DRSDrums, Paiste-Becken):
             https://github.com/sfzinstruments/DrumGizmo.DRSKit

Je Instrument werden die Nahmikrofon-Spuren aller Schläge geladen und nach Spitzenpegel sortiert;
drei Schläge (leise / mittel / laut) werden aus allen Mikrofonen zu Mono gemischt, am Anschlag
beschnitten, gekürzt, gemeinsam normalisiert und als Opus gespeichert.

Aufruf: python3 bau_klaenge.py <kit> <cache-verzeichnis>
Ergebnis: klaenge/<kit>/<stimme>_<stufe>.ogg (stufe 0 leise, 1 mittel, 2 laut) — wird committet.
Braucht ffmpeg mit libopus und Netz.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import urllib.parse
import urllib.request

HIER = pathlib.Path(__file__).parent

KITS = {
    'muldjord': {
        'repo': 'sfzinstruments/DrumGizmo.MuldjordKit', 'pfad': 'DrumGizmo/MuldjordKit/Samples/',
        'mikros': ['AmbL', 'AmbR', 'Hihat', 'KdrumL', 'KdrumR', 'OHL', 'OHR', 'RideL', 'RideR',
                   'Snare_bottom', 'Snare_top', 'Tom1', 'Tom2', 'Tom3', 'Tom4'],
        # Stimme -> (Instrument-Ordner, Nahmikrofon, Länge in s)
        'stimmen': {
            'BD': ('KdrumL', 'KdrumL', 0.9), 'SN': ('Snare', 'Snare_top', 0.7),
            'HH': ('HihatClosed', 'Hihat', 0.35), 'HO': ('HihatOpen', 'Hihat', 1.4),
            'T1': ('Tom1', 'Tom1', 1.2), 'T2': ('Tom2', 'Tom2', 1.2), 'F1': ('Tom4', 'Tom4', 1.5),
            'C1': ('CrashL', 'OHL', 2.6), 'C2': ('CrashR', 'OHR', 2.6), 'RD': ('RideL', 'RideL', 2.0),
            'RB': ('RideRBell', 'RideR', 2.0), 'CH': ('China', 'OHL', 2.2),
        },
    },
    'drs': {
        'repo': 'sfzinstruments/DrumGizmo.DRSKit', 'pfad': 'DrumGizmo/DRSKit/Samples/',
        'mikros': ['AmbL', 'AmbR', 'Hihat', 'Kdrum_back', 'Kdrum_front', 'OHL', 'OHR', 'Ride',
                   'Snare_bottom', 'Snare_top', 'Tom1', 'Tom2', 'Tom3'],
        'stimmen': {
            'BD': ('Kdrum_without_contact', 'Kdrum_front', 0.9), 'SN': ('Snare', 'Snare_top', 0.7),
            'SR': ('Snare_rim', 'Snare_top', 0.5),
            'HH': ('Hihat_closed', 'Hihat', 0.35), 'HO': ('Hihat_open', 'Hihat', 1.4),
            'HP': ('Hihat_foot', 'Hihat', 0.3),
            'T1': ('Tom1', 'Tom1', 1.2), 'T2': ('Tom2', 'Tom2', 1.3), 'F1': ('Tom3', 'Tom3', 1.5),
            'C1': ('Crash_left_tip', 'OHL', 2.6), 'C2': ('Crash_right_tip', 'OHR', 2.6),
            'RD': ('Ride_tip', 'Ride', 2.0), 'RB': ('Ride_tip_bell', 'Ride', 2.0),
        },
    },
}
# Mikrofon-Gewichte in der Mono-Mischung
GEWICHT = {'OHL': 0.7, 'OHR': 0.7, 'AmbL': 0.45, 'AmbR': 0.45}
NAH = 1.0
UEBERSPRECHEN = 0.25
QUANTILE = (0.15, 0.55, 0.92)  # leise, mittel, laut


def lade(kit: dict, cache: pathlib.Path, ordner: str, datei: str) -> pathlib.Path:
    ziel = cache / ordner / datei
    if not ziel.exists():
        ziel.parent.mkdir(parents=True, exist_ok=True)
        url = f'https://raw.githubusercontent.com/{kit["repo"]}/master/{kit["pfad"]}' + urllib.parse.quote(f'{ordner}/{datei}')
        with urllib.request.urlopen(url, timeout=60) as r:
            ziel.write_bytes(r.read())
    return ziel


def spitze_db(f: pathlib.Path) -> float:
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'volumedetect',
                          '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.search(r'max_volume: (-?[\d.]+) dB', out)
    return float(m.group(1)) if m else -99.0


def schlaege(kit: dict, baum: list[str], ordner: str) -> list[int]:
    return sorted({int(p.split('/')[-1].split('-')[0]) for p in baum if p.startswith(kit['pfad'] + ordner + '/')})


def mische(kit: dict, cache: pathlib.Path, ordner: str, nah: str, nr: int, laenge: float,
           ziel: pathlib.Path, gain_db: float) -> None:
    eingaenge, gewichte = [], []
    for m in kit['mikros']:
        f = lade(kit, cache, ordner, f'{nr}-{ordner}-{m}.flac')
        eingaenge += ['-i', str(f)]
        gewichte.append(NAH if m == nah else GEWICHT.get(m, UEBERSPRECHEN))
    n = len(gewichte)
    filt = (''.join(f'[{i}:a]aformat=channel_layouts=mono,volume={g}[m{i}];' for i, g in enumerate(gewichte))
            + ''.join(f'[m{i}]' for i in range(n))
            + f'amix=inputs={n}:normalize=0,'
            # Anschlag an den Anfang: Stille vor dem Einschwingen weg (-50 dB), 2 ms Vorlauf bleiben
            + 'silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.002,'
            + f'atrim=0:{laenge},afade=t=out:st={max(0.0, laenge - 0.12)}:d=0.12,'
            + f'volume={gain_db}dB,aresample=48000[out]')
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *eingaenge,
                    '-filter_complex', filt, '-map', '[out]', '-c:a', 'libopus', '-b:a', '56k',
                    '-ac', '1', str(ziel)], check=True)


def main(argv: list[str]) -> int:
    name, cache = argv[0], pathlib.Path(argv[1]).resolve() / argv[0]
    kit = KITS[name]
    ausgabe = HIER / name
    ausgabe.mkdir(exist_ok=True)
    baum_datei = cache / 'baum.json'
    if not baum_datei.exists():
        cache.mkdir(parents=True, exist_ok=True)
        url = f'https://api.github.com/repos/{kit["repo"]}/git/trees/master?recursive=1'
        with urllib.request.urlopen(url, timeout=60) as r:
            baum = [t['path'] for t in json.load(r)['tree'] if t['type'] == 'blob']
        baum_datei.write_text(json.dumps(baum))
    baum = json.loads(baum_datei.read_text())
    auswahl = {}
    for stimme, (ordner, nah, laenge) in kit['stimmen'].items():
        pegel = sorted((spitze_db(lade(kit, cache, ordner, f'{nr}-{ordner}-{nah}.flac')), nr)
                       for nr in schlaege(kit, baum, ordner))
        gewaehlt = [pegel[min(len(pegel) - 1, int(q * len(pegel)))] for q in QUANTILE]
        # gemeinsame Normalisierung: der laute Schlag landet bei etwa -3 dB (Mischung = Nah + Rest)
        gain = -3.0 - gewaehlt[-1][0] - 6.0
        for stufe, (db, nr) in enumerate(gewaehlt):
            mische(kit, cache, ordner, nah, nr, laenge, ausgabe / f'{stimme}_{stufe}.ogg', gain)
        auswahl[stimme] = [{'schlag': nr, 'nah_db': db} for db, nr in gewaehlt]
        print(name, stimme, ordner, [(nr, db) for db, nr in gewaehlt])
    (ausgabe / 'auswahl.json').write_text(json.dumps(auswahl, indent=1, ensure_ascii=False) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
