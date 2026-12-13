# tool/lehrplan — Set-Lehrplan einmal schreiben, prüfen, anhören

Spec: `docs/superpowers/specs/2026-12-13-set-lehrplan-design.md`.

Der Lehrplan von Teil 3 Set (Bereiche × Stufen) steht als Python-Daten in
`inhalt/<bereich>.py`. Daraus entstehen die Prüfung (`pruefen.py`) und die
Kurationsseite (`build_seite.py`, Noten + Ton im Browser).

| Datei | Inhalt |
|---|---|
| `sheetlang.py` | Notenschrift (Kopie aus `tool/katalog`, Tag `legacy-v0-stapel`, unverändert) |
| `ereignisse.py` | Schlag-Ereignisse einer Kit-Zeile (Tick, Spur, Akzent, Ghost, Vorschlag, Fußseite) |

Notenschrift kurz: eine Zeile je Spur (`HH: R8 R8 …`, `SN: -4 L4 …`, `BD: K4 -4 …`),
Hände `R/L`, Füße `K/P`, Werte `1 2 4 8 16 32`, Flags `.` `>` `g` `f` `d`, Triolen
`3(…)`, Fußseite `K8r`. 24 Ticks je Viertel. Spuren: `HH HO HP SN SR BD T1 T2 F1 F2
C1 C2 RD RB CH SP`.

```
cd tool/lehrplan && python3 -m unittest -v
```
