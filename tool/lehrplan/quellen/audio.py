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


def schneide_fill(z: zipfile.ZipFile, k: gmd.Kandidat, ziel: pathlib.Path) -> bool:
    """Takte 1–3 (+ Anfang Takt 4) aus der Groove-Aufnahme, dann der Fill; die Landung (Crash) aus
    der Fill-Aufnahme wird über den Anfang gelegt, damit die Schleife auf der Eins landet."""
    import tempfile
    if not (k.groove_audio and k.fill_info):
        return False
    try:
        groove_wav, fill_wav = z.read('groove/' + k.groove_audio), z.read('groove/' + k.audio)
    except KeyError:
        return False
    v = 60 / k.bpm
    sek = lambda tick: tick / gmd.TPQ * v
    fi = k.fill_info
    a0, a_dauer = sek(k.groove_start), sek(3 * gmd.TAKT + fi['vor'])
    b0 = sek(fi['beginn_fill'] + fi['vor']) + k.versatz * v
    b_dauer = sek(gmd.TAKT - fi['vor'])
    pad = max(0.0, -b0)
    c0 = sek(fi['landung']) + k.versatz * v
    gesamt = sek(4 * gmd.TAKT)
    with tempfile.TemporaryDirectory() as d:
        gp, fp = pathlib.Path(d, 'g.wav'), pathlib.Path(d, 'f.wav')
        gp.write_bytes(groove_wav); fp.write_bytes(fill_wav)
        filt = (f'[0]aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st={a_dauer - 0.004:.4f}:d=0.004[a];'
                f'[1]aresample=44100,aformat=channel_layouts=stereo,adelay={pad * 1000:.0f}:all=1,afade=t=in:d=0.003[b];'
                f'[a][b]concat=n=2:v=0:a=1[ab];'
                f'[2]aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st=1.4:d=0.6[c];'
                f'[ab][c]amix=inputs=2:normalize=0:duration=first,apad,atrim=0:{gesamt:.4f},loudnorm=I=-16:TP=-1.5[out]')
        r = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                            '-ss', f'{a0:.4f}', '-t', f'{a_dauer:.4f}', '-i', str(gp),
                            '-ss', f'{max(0.0, b0):.4f}', '-t', f'{b_dauer - pad:.4f}', '-i', str(fp),
                            '-ss', f'{max(0.0, c0):.4f}', '-t', '2.0', '-i', str(fp),
                            '-filter_complex', filt, '-map', '[out]', '-c:a', 'libopus', '-b:a', '96k', str(ziel)])
    return r.returncode == 0


def main(argv: list[str]) -> int:
    archiv, midi, ziel = pathlib.Path(argv[0]), pathlib.Path(argv[1]), pathlib.Path(argv[2])
    ziel.mkdir(parents=True, exist_ok=True)
    ks = [k for k in gmd.alle(midi) if k.audio]
    ok = {'beat': 0, 'fill': 0}
    with zipfile.ZipFile(archiv) as z:
        for k in ks:
            f = ziel / f'{name(k)}.ogg'
            if f.exists() or (schneide(z, k, f) if k.art == 'beat' else schneide_fill(z, k, f)):
                ok[k.art] += 1
    print(f'{ok["beat"]} Grooves und {ok["fill"]} Fills geschnitten nach {ziel} '
          f'(von {sum(k.art == "beat" for k in ks)} / {sum(k.art == "fill" for k in ks)})')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
