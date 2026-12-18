"""Übersichtsseite über den ganzen Groove MIDI Dataset: Tabelle mit Filtern, Noten + Ton auf Klick.

Aufruf: python3 -m quellen.uebersicht <groove-ordner> <ausgabe.html>
"""
from __future__ import annotations

import html
import json
import pathlib
import sys

import build_seite
from build_seite import ABCJS, PLAYER_JS, STYLE, _karte, _klaenge_json
from modell import Uebung

from . import gmd

ARTEN = {'beat': 'Groove', 'fill': 'Fill'}


def _uebung(k: gmd.Kandidat, audio_ordner: pathlib.Path | None = None) -> Uebung:
    bereich = 'groove' if k.art == 'beat' else 'fill'
    name = 'gmd_' + k.id.replace('drummer', 'd').replace('session', 's').replace('eval_s', 'e').replace('/', '_')
    stil = k.stil.replace('/', ' · ')
    ziel = max(45, min(240, k.bpm))
    start = max(40, int(round(ziel * 0.65 / 5) * 5))
    hinweis = (f'{k.drummer} spielt {stil} bei {k.bpm} BPM — aus der Aufnahme gerundet '
               f'(Abweichung {k.fehler * 100:.0f} % einer Viertel). Datei: {k.datei}')
    titel = f'{stil.title()} {ARTEN[k.art].lower()} ({k.drummer})'.encode('ascii', 'ignore').decode()
    aufnahme = None
    if audio_ordner is not None and (audio_ordner / f'{name}.ogg').exists():
        aufnahme = {'datei': f'{audio_ordner.name}/{name}.ogg', 'bpm': k.bpm}
    return Uebung(f'{bereich}.{gmd.schwierigkeit(k)}.{name}', bereich, gmd.schwierigkeit(k), titel, hinweis,
                  (k.zeile,), start, ziel, aufnahme=aufnahme)


def baue(ks: list[gmd.Kandidat], audio_ordner: pathlib.Path | None = None) -> str:
    e = html.escape
    zeilen = []
    stile = sorted({k.stil.split('/')[0] for k in ks})
    for k in ks:
        u = _uebung(k, audio_ordner)
        haupt, _, unter = k.stil.partition('/')
        z = u.zwischenanteil
        punkte = gmd.schwierigkeit_punkte(k)
        daten = {'art': k.art, 'stil': haupt, 'bpm': k.bpm, 'punkte': punkte,
                 'zw': -1 if z is None else round(100 * z), 'orig': bool(u.aufnahme)}
        zeilen.append(
            f'<tr class="eintrag" data-f=\'{e(json.dumps(daten))}\' data-id="{e(u.id)}">'
            f'<td>{ARTEN[k.art]}</td><td>{e(haupt)}</td><td>{e(unter)}</td><td>{e(k.drummer)}</td>'
            f'<td class="zahl">{k.bpm}</td><td class="zahl">{"●" * punkte}{"○" * (5 - punkte)}</td>'
            f'<td class="zahl">{"–" if z is None else f"{round(100 * z)} %"}</td>'
            f'<td class="id">{e(u.id)}{" 🔊" if u.aufnahme else ""}</td></tr>'
            f'<tr class="karte" hidden><td colspan="8"><template>{_karte(u)}</template></td></tr>')
    optionen = ''.join(f'<option>{e(s)}</option>' for s in stile)
    n_beat = sum(k.art == 'beat' for k in ks)
    return f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="only light">
<title>DrumCoach · Groove MIDI Dataset · Übersicht</title><style>{STYLE}
table.liste {{ border-collapse: collapse; width: 100%; font-size: 14px; }}
table.liste th {{ text-align: left; position: sticky; top: 0; z-index: 2; background: var(--papier); border-bottom: 2px solid var(--ink);
  cursor: pointer; padding: 4px 6px; }}
table.liste td {{ padding: 3px 6px; border-bottom: 1px solid var(--linie); }}
tr.eintrag {{ cursor: pointer; }} tr.eintrag:hover {{ background: #fff; }} tr.eintrag.offen {{ background: #fff; font-weight: 600; }}
td.zahl {{ white-space: nowrap; }} td.id {{ font: 12px ui-monospace, monospace; color: var(--leise); }}
.filter {{ display: flex; flex-wrap: wrap; gap: 10px 16px; align-items: center; margin: 12px 0; }}
.filter input[type=number] {{ width: 64px; }} .filter input[type=search] {{ width: 180px; }}
</style></head>
<body data-klick-aus><main>
<p class="leise">drum_coach · Teil 3 Set · freie Quelle</p>
<h1>Groove MIDI Dataset — Übersicht</h1>
<p>{n_beat} Grooves (je die typischste 8-Takt-Phrase) und {len(ks) - n_beat} Fills, alle 4/4-Aufnahmen, die sich
sauber in Noten runden lassen. Zeile anklicken: Noten und Ton. Gefällt dir eine, schreib mir die <b>ID</b>.</p>
<p class="leise klein" style="margin-top:0">Schwierigkeit ●○○○○ ist von mir berechnet (der Datensatz hat keine):
je ein Punkt für dichte Hände (4 Schläge je Viertel), Triolen, mindestens zwei Toms, mindestens vier Kicks
zwischen den Achteln, Tempo ab 110. Zwischenschläge = Anteil von Kick/Snare, die nicht mit einem Becken zusammenfallen.</p>
<div class="filter">
<label>Art <select id="f-art"><option value="">alle</option><option value="beat">Groove</option><option value="fill">Fill</option></select></label>
<label>Richtung <select id="f-stil"><option value="">alle</option>{optionen}</select></label>
<label>Tempo <input id="f-bmin" type="number" placeholder="von"> – <input id="f-bmax" type="number" placeholder="bis"></label>
<label>Schwierigkeit <select id="f-pmin"><option value="0">ab ○</option><option value="1">ab ●</option>
<option value="2">ab ●●</option><option value="3">ab ●●●</option><option value="4">ab ●●●●</option></select>
<select id="f-pmax"><option value="5">bis ●●●●●</option><option value="1">bis ●</option><option value="2">bis ●●</option>
<option value="3">bis ●●●</option><option value="4">bis ●●●●</option></select></label>
<label>Zwischenschläge ab <input id="f-zw" type="number" placeholder="%"></label>
<label><input id="f-orig" type="checkbox" checked> nur mit Original-Aufnahme</label>
<label><input id="f-suche" type="search" placeholder="Suche (Unterstil, Drummer, ID)"></label>
<span id="f-anzahl" class="leise"></span>
</div>
<table class="liste"><thead><tr><th data-s="art">Art</th><th data-s="stil">Richtung</th><th>Unterstil</th><th>Drummer</th>
<th data-s="bpm">BPM</th><th data-s="punkte">Schwierigkeit</th><th data-s="zw">Zwischen</th><th>ID</th></tr></thead>
<tbody>{"".join(zeilen)}</tbody></table>
{build_seite._gmd_nachweis([Uebung('x.1.gmd', 'fill', 1, 'T', 'H.', (), 1, 1)])}
<p class="leise klein">Sample-Klänge: MuldjordKit (Lars Muldjord) und DRSKit (DrumGizmo-Team, Jes Eiler / DRSDrums),
SFZ-Fassungen von kinwie, CC BY 4.0.</p>
</main>
<script type="application/json" id="klaenge">{_klaenge_json()}</script>
<script src="{ABCJS}"></script>
<script>{PLAYER_JS}</script>
<script>{_SKRIPT}</script>
</body></html>
'''


_SKRIPT = r"""
const OPTS = { responsive: 'resize', staffwidth: 760, paddingtop: 0, paddingbottom: 0, add_classes: true };
const $ = id => document.getElementById(id);
const eintraege = [...document.querySelectorAll('tr.eintrag')];
function filtern() {
  const art = $('f-art').value, stil = $('f-stil').value, q = $('f-suche').value.toLowerCase();
  const bmin = +$('f-bmin').value || 0, bmax = +$('f-bmax').value || 999;
  const pmin = +$('f-pmin').value, pmax = +$('f-pmax').value, zw = +$('f-zw').value || -1;
  let n = 0;
  for (const tr of eintraege) {
    const f = JSON.parse(tr.dataset.f);
    const ok = (!art || f.art === art) && (!stil || f.stil === stil) && f.bpm >= bmin && f.bpm <= bmax
      && f.punkte >= pmin && f.punkte <= pmax && (zw < 0 || f.zw >= zw)
      && (!q || tr.textContent.toLowerCase().includes(q))
      && (!$('f-orig').checked || f.orig);
    tr.hidden = !ok; if (!ok) tr.nextElementSibling.hidden = true; else n++;
  }
  $('f-anzahl').textContent = n + ' von ' + eintraege.length;
}
for (const id of ['f-art', 'f-stil', 'f-bmin', 'f-bmax', 'f-pmin', 'f-pmax', 'f-zw', 'f-suche', 'f-orig'])
  $(id).addEventListener('input', filtern);
let sortSpalte = null, auf = true;
for (const th of document.querySelectorAll('th[data-s]')) th.addEventListener('click', () => {
  const s = th.dataset.s; auf = sortSpalte === s ? !auf : true; sortSpalte = s;
  const tb = document.querySelector('tbody');
  const paare = eintraege.map(tr => [tr, tr.nextElementSibling]);
  paare.sort((a, b) => { const x = JSON.parse(a[0].dataset.f)[s], y = JSON.parse(b[0].dataset.f)[s];
    return (x < y ? -1 : x > y ? 1 : 0) * (auf ? 1 : -1); });
  for (const [a, b] of paare) { tb.appendChild(a); tb.appendChild(b); }
});
document.querySelector('tbody').addEventListener('click', ev => {
  const tr = ev.target.closest('tr.eintrag'); if (!tr) return;
  const k = tr.nextElementSibling, td = k.firstElementChild;
  const t = td.querySelector('template');
  if (t) { // erst beim ersten Öffnen einsetzen und zeichnen
    td.appendChild(t.content.cloneNode(true)); t.remove();
    for (const el of td.querySelectorAll('script[type="application/json"]'))
      ABCJS.renderAbc('n-' + el.id.slice(2), JSON.parse(el.textContent).abc, OPTS);
  }
  k.hidden = !k.hidden; tr.classList.toggle('offen', !k.hidden);
});
filtern();
"""


def main(argv: list[str]) -> int:
    ks = gmd.alle(pathlib.Path(argv[0]))
    ks.sort(key=lambda k: (k.art, gmd.schwierigkeit_punkte(k), k.fehler))  # einfachste und sauberste zuerst
    aus = pathlib.Path(argv[1])
    aus.write_text(baue(ks, aus.parent / 'gmd-audio'), encoding='utf-8')
    print(f'{argv[1]}: {sum(k.art == "beat" for k in ks)} Grooves, {sum(k.art == "fill" for k in ks)} Fills, '
          f'{pathlib.Path(argv[1]).stat().st_size // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
