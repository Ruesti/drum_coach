"""Original-Aufnahmen aus dem Groove MIDI Dataset passend zur Notenzeile schneiden.

Die Audiodateien des GMD sind zur MIDI-Datei zeitgleich (Zeit 0 = Tick 0). Ein Groove-Kandidat
kennt den Tick, an dem seine 8-Takt-Phrase beginnt; daraus folgen Anfang und Länge in Sekunden.

Aufruf: python3 -m quellen.audio <groove-v1.0.0.zip> <midi-ordner> <ziel-ordner>
Schreibt <ziel>/<name>.ogg (Opus, Stereo) für jeden Groove der Übersicht.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys
import zipfile

from . import gmd

VERSATZ_S = 0.0  # gemessene Verzögerung Audio gegenüber MIDI (siehe pruefe_versatz)


def name(k: gmd.Kandidat) -> str:
    return 'gmd_' + k.id.replace('drummer', 'd').replace('session', 's').replace('eval_s', 'e').replace('/', '_')


def sekunden(k: gmd.Kandidat) -> tuple[float, float]:
    viertel = 60 / k.bpm
    return k.start / gmd.TPQ * viertel + VERSATZ_S, gmd.PHRASE * 4 * viertel


def schneide(z: zipfile.ZipFile, k: gmd.Kandidat, ziel: pathlib.Path) -> bool:
    try:
        wav = z.read('groove/' + k.audio)
    except KeyError:
        return False
    anfang, laenge = sekunden(k)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', 'pipe:0',
                        '-ss', f'{anfang:.4f}', '-t', f'{laenge:.4f}', '-af', 'loudnorm=I=-16:TP=-1.5',
                        '-c:a', 'libopus', '-b:a', '96k', str(ziel)], input=wav)
    return r.returncode == 0


def main(argv: list[str]) -> int:
    archiv, midi, ziel = pathlib.Path(argv[0]), pathlib.Path(argv[1]), pathlib.Path(argv[2])
    ziel.mkdir(parents=True, exist_ok=True)
    ks = [k for k in gmd.alle(midi) if k.art == 'beat' and k.audio]
    ok = 0
    with zipfile.ZipFile(archiv) as z:
        for k in ks:
            f = ziel / f'{name(k)}.ogg'
            if f.exists() or schneide(z, k, f):
                ok += 1
    print(f'{ok} von {len(ks)} Grooves geschnitten nach {ziel}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
