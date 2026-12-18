#!/usr/bin/env python3
"""Baut die Kurationsseite des Set-Lehrplans: Noten (abcjs) und Ton (player.js) je Zeile.

Aufruf: cd tool/lehrplan && python3 build_seite.py <ausgabe.html>   (bricht bei Prüffehlern ab)
"""
from __future__ import annotations

import base64
import html
import json
import pathlib
import sys

from ereignisse import ereignisse
from modell import BEREICHE, STUFEN, Uebung
from pruefen import pruefe
from sheetlang import KIT_ABC_HEADER, kit_line_to_abc

PLAYER_JS = (pathlib.Path(__file__).parent / 'player.js').read_text(encoding='utf-8')
KLANG_ORDNER = pathlib.Path(__file__).parent / 'klaenge'


def _klaenge_json() -> str:
    """Alle Sets (klaenge/<set>/<stimme>_<stufe>.ogg) als {set: {stimme: [leise, mittel, laut]}} in Base64."""
    d: dict[str, dict[str, list[str]]] = {}
    for f in sorted(KLANG_ORDNER.glob('*/*_[0-2].ogg')):
        stimme, stufe = f.stem.rsplit('_', 1)
        d.setdefault(f.parent.name, {}).setdefault(stimme, [''] * 3)[int(stufe)] = base64.b64encode(f.read_bytes()).decode('ascii')
    return json.dumps(d, separators=(',', ':'))
ABCJS = 'https://cdnjs.cloudflare.com/ajax/libs/abcjs/6.4.4/abcjs-basic-min.js'

STYLE = '''
:root { color-scheme: only light; --ink:#1c1b19; --leise:#6b675f; --papier:#faf8f3; --linie:#e4dfd4; --akzent:#d9531e; --gut:#2f7d4f; }
* { box-sizing: border-box; }
body { margin:0; background:var(--papier); color:var(--ink); font:16px/1.5 system-ui, sans-serif; }
main { max-width: 1000px; margin: 0 auto; padding: 24px 20px 80px; }
h1 { margin: 0 0 4px; font-size: 28px; } h2 { margin: 40px 0 8px; border-bottom: 2px solid var(--ink); }
.leise { color: var(--leise); }
table.raster { border-collapse: collapse; margin: 16px 0; }
table.raster td, table.raster th { border: 1px solid var(--linie); padding: 4px 10px; text-align: left; }
ol.ziele li { margin: 2px 0; }
article { background: #fff; border: 1px solid var(--linie); border-radius: 10px; padding: 14px 16px; margin: 14px 0; }
article h3 { margin: 0; font-size: 19px; } .id { font: 12px ui-monospace, monospace; color: var(--leise); }
.marke { display: inline-block; font-size: 12px; padding: 1px 8px; border-radius: 99px; margin-right: 6px;
  border: 1px solid var(--linie); }
.marke.pruef { background: var(--ink); color: #fff; border-color: var(--ink); }
.marke.gemessen { color: var(--gut); border-color: var(--gut); } .marke.selbst { color: var(--akzent); border-color: var(--akzent); }
.steuer { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin: 8px 0; }
.steuer input.tempo { width: 64px; font-size: 16px; }
button { font-size: 15px; padding: 4px 12px; border-radius: 6px; border: 1px solid var(--ink); background: #fff; cursor: pointer; }
button.laeuft { background: var(--akzent); color: #fff; border-color: var(--akzent); }
.zeile { display: grid; grid-template-columns: 36px 1fr auto; gap: 8px; align-items: start;
  border-top: 1px solid var(--linie); padding-top: 6px; margin-top: 6px; }
.nr { font: 700 18px ui-monospace, monospace; padding-top: 18px; } .noten { min-width: 0; position: relative; background: #fff; color: #000; }
.cursor { position: absolute; top: 0; height: 100%; width: 3px; margin-left: -1px; background: var(--akzent);
  opacity: .75; border-radius: 2px; pointer-events: none; }
.fortschritt { grid-column: 2; height: 6px; background: var(--linie); border-radius: 3px; position: relative;
  overflow: hidden; display: none; }
.fortschritt.an { display: block; }
.fortschritt i { position: absolute; left: 0; top: 0; bottom: 0; background: var(--akzent); }
.fortschritt b { position: absolute; top: 0; bottom: 0; width: 1px; background: #fff; }
.klein { font-size: 13px; margin-top: 40px; }
body { padding-bottom: 90px; }
.leiste { position: fixed; left: 0; right: 0; bottom: 0; display: none; flex-wrap: wrap; gap: 8px 16px; align-items: center;
  padding: 10px 16px; background: #fff; border-top: 2px solid var(--akzent); box-shadow: 0 -4px 16px rgba(0,0,0,.08);
  z-index: 10; font-size: 15px; }
.leiste.an { display: flex; }
.leiste .l-name { font-weight: 600; max-width: 32ch; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.leiste .l-regler { width: 220px; vertical-align: middle; accent-color: var(--akzent); }
.leiste .l-zahl { width: 64px; font-size: 16px; }
.leiste .l-pult { flex-basis: 100%; display: flex; flex-wrap: wrap; gap: 6px 18px; }
.leiste .l-pult[hidden] { display: none; }
.l-kanal { display: inline-flex; align-items: center; gap: 6px; }
.l-kanal input { width: 110px; accent-color: var(--akzent); }
.l-kanal button { padding: 1px 7px; font-size: 13px; }
.l-kanal.aus, .l-setwahl.aus { opacity: .35; }
.l-kanal button.stumm { background: var(--akzent); color: #fff; border-color: var(--akzent); }
.einzaehler { grid-column: 3; font: 700 15px ui-monospace, monospace; color: var(--akzent); text-align: center; }
'''


# Zeichnet die Noten; add_classes markiert Taktstriche (abcjs-bar) für den Cursor im Player.
_SEITEN_SKRIPT = """
const OPTS = { responsive: 'resize', staffwidth: 760, paddingtop: 0, paddingbottom: 0, add_classes: true };
for (const el of document.querySelectorAll('script[type="application/json"]')) {
  const key = el.id.slice(2);
  ABCJS.renderAbc('n-' + key, JSON.parse(el.textContent).abc, OPTS);
}
"""


def umbrechen(abc: str, je: int = 4) -> str:
    """Zwei-Stimmen-abc ([V:H]/[V:F], je eine Zeile) alle [je] Takte in eine neue Notenzeile umbrechen."""
    stimmen = {}
    for z in abc.strip('\n').split('\n'):
        kopf, body = z.split(' ', 1)
        wdh = body.startswith('|: ')
        inner = body[3:-3] if wdh else body[:-2]
        stimmen[kopf] = (wdh, inner.split(' | '))
    takte = len(next(iter(stimmen.values()))[1])
    if takte <= je:
        return abc
    out = []
    for a in range(0, takte, je):
        for kopf, (wdh, bars) in stimmen.items():
            teil = ' | '.join(bars[a:a + je])
            anfang = '|: ' if wdh and a == 0 else ''
            ende = (' :|' if wdh else ' |') if a + je >= takte else ' |'
            out.append(f'{kopf} {anfang}{teil}{ende}')
    return '\n'.join(out) + '\n'


def _json(d: dict) -> str:
    return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def _zeilen_daten(u: Uebung) -> list[tuple[str, dict]]:
    out = []
    for n, kl in enumerate(u.kitlines, 1):
        evs = [[e.tick, e.spur, int(e.akzent), int(e.ghost), e.vorschlaege] for e in ereignisse(kl)]
        out.append((f'{u.id}:{n}', {'takte': kl.bars, 'ereignisse': evs, 'klick': u.klick.schlaege(kl.bars),
                                     'abc': KIT_ABC_HEADER + umbrechen(kit_line_to_abc(kl)),
                                     **({'aufnahme': u.aufnahme} if u.aufnahme else {})}))
    return out


def _zwischen(u: Uebung) -> str:
    """„Zwischenschläge n %“: Kick/Snare, die nicht mit einem Becken zusammenfallen (nur mit Becken-Puls)."""
    z = u.zwischenanteil
    return '' if z is None else f' · Zwischenschläge {round(100 * z)} %'


def _karte(u: Uebung) -> str:
    e = html.escape
    marken = []
    if u.pruefung:
        marken.append('<span class="marke pruef">Prüfübung</span>')
        marken.append('<span class="marke gemessen">Gate: gemessen</span>' if u.messbar
                      else '<span class="marke selbst">Gate: Selbsturteil</span>')
    if not u.messbar:
        marken.append(f'<span class="marke selbst">noch nicht messbar: {e(", ".join(u.fehlende_spuren))}</span>')
    extra = f' · klingt wie: <i>{e(u.klingt_wie)}</i>' if u.klingt_wie else ''
    zeilen = []
    for key, d in _zeilen_daten(u):
        n = key.rsplit(':', 1)[1]
        zeilen.append(
            f'<div class="zeile" data-zeile="{e(key)}"><span class="nr">{n}</span>'
            f'<div class="noten" id="n-{e(key)}"></div>'
            f'<span><button data-play="{e(key)}" title="Zeile {n} abspielen">▶</button> '
            f'<button data-stop title="Stopp">■</button></span>'
            f'<div class="fortschritt" id="f-{e(key)}"><i></i>'
            + ''.join(f'<b style="left:{100 * t / d["takte"]:.4g}%"></b>' for t in range(1, d['takte']))
            + f'</div><span class="einzaehler" id="z-{e(key)}"></span>'
            f'<script type="application/json" id="d-{e(key)}">{_json(d)}</script></div>')
    return (f'<article id="{e(u.id)}"><h3>{e(u.titel)}</h3><div class="id">{e(u.id)}'
            f'{" · app: " + e(u.app_id) if u.app_id else ""}</div>'
            f'<p>{e(u.hinweis)}</p><p>{"".join(marken)}</p>'
            f'<p class="leise">Tempo {u.tempo_start} → {u.tempo_ziel} BPM · {e(u.klick.text())}{_zwischen(u)}{extra}</p>'
            f'<div class="steuer">Tempo <input class="tempo" type="number" min="20" max="300" '
            f'data-uebung="{e(u.id)}" value="{u.tempo_start}"> BPM '
            f'<button data-setze-tempo="{u.tempo_start}" data-uebung="{e(u.id)}">Start</button>'
            f'<button data-setze-tempo="{u.tempo_ziel}" data-uebung="{e(u.id)}">Ziel</button>'
            f'<label><input class="schleife" type="checkbox" data-uebung="{e(u.id)}" checked> Schleife</label>'
            + (f'<span class="leise">🔊 Original-Aufnahme ({u.aufnahme["bpm"]} BPM)</span>' if u.aufnahme else '')
            + '</div>'
            f'{"".join(zeilen)}</article>')


def _gmd_nachweis(uebungen: list[Uebung]) -> str:
    if not any('.gmd' in u.id for u in uebungen):
        return ''
    return ('<p class="leise klein">Grooves und Fills mit „gmd“ im Namen: <a href="https://magenta.tensorflow.org/datasets/groove">'
            'Groove MIDI Dataset</a> (Gillick, Roberts, Engel, Eck, Bamman: „Learning to Groove with Inverse Sequence '
            'Transformations“, ICML 2019), Lizenz <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; '
            'aus den MIDI-Aufnahmen in Noten gerundet, Hände zugeordnet, geschnitten.</p>')


def baue_seite(uebungen: list[Uebung]) -> str:
    e = html.escape
    kopf = ''.join(f'<th>Stufe {s}</th>' for s in STUFEN)
    raster, abschnitte = [], []
    for b, name in BEREICHE.items():
        us = [u for u in uebungen if u.bereich == b]
        zellen = ''.join(f'<td>{sum(u.stufe == s for u in us) or "–"}</td>' for s in STUFEN)
        raster.append(f'<tr><th><a href="#b-{b}">{e(name)}</a></th>{zellen}</tr>')
        if us:
            karten = ''.join(_karte(u) for u in sorted(us, key=lambda u: u.stufe))
            abschnitte.append(f'<section id="b-{b}"><h2>{e(name)}</h2>{karten}</section>')
    ziele = ''.join(f'<li><b>Stufe {s}</b> — {e(t)}</li>' for s, t in STUFEN.items())
    return f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="only light">
<title>DrumCoach · Set-Lehrplan · Kuration</title><style>{STYLE}</style></head>
<body><main>
<p class="leise">drum_coach · Teil 3 Set · Lehrplan zur Kuration</p>
<h1>Set-Lehrplan</h1>
<p>Je Übung: Noten ansehen, mit ▶ anhören (erst 4 Klicks Einzähler), am Set mitspielen.
Rückmeldung bitte als <b>ID + Zeile + was</b>, z. B. „groove.1.rock8 Zeile 2: Kick zu dicht" —
oder „passt", „raus", „fehlt: …".</p>
<ol class="ziele">{ziele}</ol>
<table class="raster"><tr><th>Bereich</th>{kopf}</tr>{"".join(raster)}</table>
{"".join(abschnitte)}
<p class="leise klein">Klänge: Set „Tama Superstar“ = <a href="https://github.com/sfzinstruments/DrumGizmo.MuldjordKit">MuldjordKit</a>
von Lars Muldjord; Set „DRS“ = <a href="https://github.com/sfzinstruments/DrumGizmo.DRSKit">DRSKit</a> vom DrumGizmo-Team
und Jes Eiler (DRSDrums); beide SFZ-Fassung von kinwie, Lizenz <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>;
ausgewählt, gemischt und gekürzt. Ohne Sample (etwa Splash) klingt ein Synthesizer.</p>
{_gmd_nachweis(uebungen)}
</main>
<script type="application/json" id="klaenge">{_klaenge_json()}</script>
<script src="{ABCJS}"></script>
<script>{PLAYER_JS}</script>
<script>{_SEITEN_SKRIPT}</script>
</body></html>
'''


def main(argv: list[str] | None = None, *, uebungen: list[Uebung] | None = None,
         stufen_komplett: tuple[int, ...] = tuple(STUFEN)) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__.strip())
        return 2
    if uebungen is None:
        from inhalt import ALLE
        uebungen = ALLE
    fehler = pruefe(uebungen, stufen_komplett=stufen_komplett)
    if fehler:
        print('Seite nicht gebaut, Prüffehler:\n' + '\n'.join(fehler))
        return 1
    ziel = pathlib.Path(argv[0])
    ziel.write_text(baue_seite(uebungen), encoding='utf-8')
    print(f'{ziel}: {len(uebungen)} Übungen, {ziel.stat().st_size // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main())
