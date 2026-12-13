# Set-Lehrplan Stufe 1 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Werkzeug `tool/lehrplan/` plus die Stufe-1-Übungen aller acht Bereiche, ausgegeben als prüfbare Kurationsseite mit Noten und Ton.

**Architecture:** Reines Python 3: Notenschrift `sheetlang.py` (aus `legacy-v0-stapel` kopiert) → Datenmodell `modell.py` → Inhalte je Bereich (`inhalt/<bereich>.py`) → `pruefen.py` (Regeln + Übersicht) und `build_seite.py` (eine HTML-Datei: abcjs-Noten, eingebettete Schlag-Ereignisse als JSON, WebAudio-Player in `player.js`).

**Tech Stack:** Python 3 (nur Standardbibliothek, `unittest`), HTML/JS, abcjs 6.4.4 vom CDN, WebAudio.

**Spec:** `docs/superpowers/specs/2026-12-13-set-lehrplan-design.md`

## Global Constraints

- Kein App-Code, kein Dart, keine Änderung außerhalb `tool/lehrplan/` und `docs/`.
- Bereiche (Kürzel, Reihenfolge): `groove fill fuss koord timing dynamik wege lesen`.
- Stufen 1–3 bekannt; ausgeschrieben nur Stufe 1. Stufenziele (Spec §4) erscheinen auf der Seite.
- Je Bereich 3–5 Übungen in Stufe 1, genau eine `pruefung=True` je Bereich×Stufe.
- Übung: 1–4 Zeilen, jede Zeile genau 4 Takte 4/4, Takt 4 = Steigerung oder Fill.
- 24 Ticks je Viertel (`TPQ`), BPM 40–240, `tempo_start <= tempo_ziel`.
- `titel` Englisch, `hinweis` Deutsch (ein Satz), Kurationsseite Deutsch.
- `messbar` wird berechnet: nur Spuren `HH HO SN BD` → messbar; sonst fehlende Spuren listen.
- Gate-Art: `gemessen` wenn messbar, sonst `selbsturteil`.
- `groove.1.einstieg` (app_id `entry`) und `groove.1.rock8` (app_id `rock8`) existieren.
- Keine Noten aus fremden Songs; `klingt_wie` nur Songname.
- Ausgabe deterministisch (gleiche Eingabe → gleiche Bytes).
- Regel: „so abwechslungsreich und groovy wie möglich".

## Review Focus

1. Zeile mit Spuren unterschiedlicher Länge oder nicht 4 Takten → `pruefen` meldet ID + Zeilennummer, Seite wird nicht gebaut. (Task 3: `test_zeile_falsche_laenge_mit_ort`)
2. Hand spielt zwei Trommeln auf demselben Tick (z. B. HH und SN beide `R` auf der 1) → Fehler mit Ort. (Task 3: `test_handpruefung_mit_ort`)
3. Klick „setzt aus" länger als die Zeile → Fehler. (Task 2: `test_klick_pause_zu_lang`)
4. Player bei Tempowechsel während des Spielens / Schleife aus am Zeilenende → stoppt sauber, kein Doppelstart beim zweiten Klick auf ▶. (Task 4: manuell im Browser + `test_player_js_hat_stop_vor_start`)
5. Triolen/punktierte Noten → Ereignis-Ticks stimmen mit dem Raster (Task 1: `test_events_triole`).

---

### Task 1: Notenschrift übernehmen + Schlag-Ereignisse

**Files:**
- Create: `tool/lehrplan/sheetlang.py` (Kopie aus `git show legacy-v0-stapel:tool/katalog/sheetlang.py`, unverändert) 
- Create: `tool/lehrplan/test_sheetlang.py` (Kopie von `test_kit.py` aus demselben Tag)
- Create: `tool/lehrplan/ereignisse.py`, `tool/lehrplan/test_ereignisse.py`, `tool/lehrplan/README.md`

**Interfaces:**
- Produces: `@dataclass(frozen=True) Ereignis(tick: int, spur: str, akzent: bool, ghost: bool, vorschlaege: int, seite: str|None)`; `ereignisse(kl: KitLine) -> list[Ereignis]` sortiert nach (tick, spur); `TPQ` re-exportiert.

- [ ] Step 1: Dateien kopieren, `cd tool/lehrplan && python3 -m unittest -v` → die kopierten Tests PASS.
- [ ] Step 2: Tests in `test_ereignisse.py`:
  - `test_events_rock8`: `parse_kit_line("HH: R8 R8 R8 R8 R8 R8 R8 R8\nSN: -4 L4 -4 L4\nBD: K4 -4 K4 -4", repeat=False)` → 12 Ereignisse; HH-Ticks `[0,12,...,84]`, SN `[24,72]`, BD `[0,48]`.
  - `test_events_triole`: `SN: 3(R8 L8 R8) -4 -2` → Ticks `[0,8,16]`.
  - `test_events_flags`: `SN: R4> L4g R4f -4` → akzent/ghost/vorschlaege `1` korrekt; Pausen erzeugen nichts.
- [ ] Step 3: FAIL prüfen, dann `ereignisse` implementieren (Ticks durch Aufsummieren von `Note.ticks()` je Spur).
- [ ] Step 4: PASS; README mit Zweck, Aufruf, Herkunft der Notenschrift.
- [ ] Step 5: Commit `feat(lehrplan): Notenschrift übernehmen + Schlag-Ereignisse`.

### Task 2: Datenmodell

**Files:** Create `tool/lehrplan/modell.py`, `tool/lehrplan/test_modell.py`

**Interfaces:**
- Consumes: `parse_kit_line`, `check_hands`, `KitLine` aus `sheetlang`.
- Produces:
  - `BEREICHE: dict[str, str]` (Kürzel → deutscher Name, Reihenfolge wie Global Constraints), `STUFEN: dict[int, str]` (1–3 → Ziel-Satz aus Spec §4).
  - `MESSBARE_SPUREN = frozenset({'HH','HO','SN','BD'})`.
  - `@dataclass(frozen=True) Klick(art: str = 'viertel', pause_ab_takt: int = 0, pause_takte: int = 0)`; `art ∈ {'viertel','zwei_vier','eins','achtel'}`; Methode `schlaege(takte: int) -> list[int]` (Ticks der Klicks über `takte` Takte, ausgesparte Takte leer, 0-basiert).
  - `@dataclass(frozen=True) Uebung(id, bereich, stufe, titel, hinweis, zeilen: tuple[str, ...], tempo_start, tempo_ziel, klick=Klick(), pruefung=False, klingt_wie=None, app_id=None)`; Properties `kitlines -> list[KitLine]` (parse mit `repeat=True`), `spuren -> set[str]`, `messbar -> bool`, `fehlende_spuren -> list[str]` (sortiert), `gate_art -> str`.
- [ ] Step 1: Tests: `test_messbar_nur_hh_sn_bd` (True, gate `gemessen`), `test_crash_macht_selbsturteil` (C1 → False, `fehlende_spuren == ['C1']`), `test_klick_zwei_vier` (1 Takt → `[24,72]`), `test_klick_pause` (`Klick('viertel',2,1).schlaege(4)` → keine Ticks in 96..191), `test_klick_pause_zu_lang` (`Klick('viertel',3,2)` bei 4 Takten → `ValueError`).
- [ ] Step 2–4: FAIL → implementieren → PASS.
- [ ] Step 5: Commit `feat(lehrplan): Datenmodell Übung, Klick, Messbarkeit`.

### Task 3: Prüfung

**Files:** Create `tool/lehrplan/pruefen.py`, `tool/lehrplan/inhalt/__init__.py`, `tool/lehrplan/test_pruefen.py`

**Interfaces:**
- Consumes: `Uebung`, `BEREICHE`, `STUFEN`.
- Produces: `inhalt.ALLE: list[Uebung]` (sammelt `UEBUNGEN` aus `inhalt/<bereich>.py`, fehlende Module = leer); `pruefe(uebungen: list[Uebung], *, stufen_komplett: tuple[int,...]=(1,)) -> list[str]` (Fehlertexte `"<id> Zeile <n>: …"`); `uebersicht(uebungen) -> str` (Tabelle Bereich × Stufe: Anzahl, davon messbar); `main()` druckt Fehler oder Übersicht, Exit 1 bei Fehlern.
- Regeln: IDs eindeutig, Muster `<bereich>.<stufe>.<name>`, passend zu Feldern; Bereich/Stufe bekannt; 1–4 Zeilen; jede Zeile parsebar, 4 Takte, `check_hands`; BPM 40–240 und start ≤ ziel; Klick gültig für 4 Takte; `app_id` eindeutig; je Bereich der Stufen in `stufen_komplett`: 3–5 Übungen, genau eine Prüfübung; `groove.1.einstieg`/`entry` und `groove.1.rock8`/`rock8` vorhanden (nur wenn Bereich groove Übungen hat).
- [ ] Step 1: Tests mit kleinen Fixture-Übungen (nicht `inhalt.ALLE`): `test_gueltig_leer_ohne_komplett` (`stufen_komplett=()` → `[]`), `test_doppelte_id`, `test_zeile_falsche_laenge_mit_ort` (3 Takte → Fehler enthält `"Zeile 1"`), `test_handpruefung_mit_ort`, `test_tempo_umgedreht`, `test_zwei_pruefuebungen`, `test_zu_wenige_uebungen`.
- [ ] Step 2–4: FAIL → implementieren → PASS.
- [ ] Step 5: Commit `feat(lehrplan): Prüfregeln und Übersicht`.

### Task 4: Kurationsseite

**Files:** Create `tool/lehrplan/build_seite.py`, `tool/lehrplan/player.js`, `tool/lehrplan/test_seite.py`

**Interfaces:**
- Consumes: `inhalt.ALLE`, `pruefe`, `ereignisse`, `kit_line_to_abc`, `KIT_ABC_HEADER`, `Klick.schlaege`.
- Produces: `baue_seite(uebungen) -> str` (HTML); CLI `python3 build_seite.py <ausgabe.html>` bricht mit Fehlerliste ab, wenn `pruefe` Fehler liefert.
- Seite (Deutsch): Kopf mit Stufenzielen; Raster Bereich × Stufe (Anzahl, Link zum Abschnitt); je Bereich Abschnitt, je Übung Karte: Titel, ID, Hinweis, Tempo „start → ziel BPM", Klickart in Worten, „klingt wie", Marken `Prüfübung`, `Gate: gemessen|Selbsturteil`, `noch nicht messbar: C1, T1` falls zutreffend; je Zeile Nummer, abcjs-Noten (Zeile in zwei Reihen à 2 Takte wie `_rows` im alten `build_page.py`), Steuerung ▶/■, Tempo-Feld (Vorgabe Start-BPM, Knöpfe „Start"/„Ziel"), Schleife-Haken (Vorgabe an).
- Daten: je Zeile `<script type="application/json">` mit `{"takte":4,"ereignisse":[[tick,spur,akzent,ghost,vorschlaege],…],"klick":[ticks]}`.
- `player.js` (inline eingebettet): WebAudio, ein AudioContext; synthetische Klänge je Spur, unterscheidbar: BD Sinus 150→50 Hz, SN Rauschen+Ton 180 Hz, HH/HO Hochpass-Rauschen kurz/lang, HP kurz leise, T1/T2/F1/F2 Sinus 220/180/130/100 Hz, C1/C2/CH/SP Rauschen lang, RD/RB metallisch; Lautstärke Akzent 1.0 / normal 0.7 / Ghost 0.3; Vorschlag 30 ms vorher leise; Klick 1500 Hz (Takt-Eins 2000 Hz). Planung per Look-ahead-Scheduler (25 ms Timer, 100 ms Vorlauf), 1 Takt Einzähler (4 Klicks), Schleife wiederholt die Zeile, ■ und jeder neue ▶ stoppen die laufende Wiedergabe zuerst; Tempoänderung gilt ab dem nächsten Durchlauf.
- [ ] Step 1: Tests: `test_jede_uebung_und_zeile_auf_seite` (Fixture: IDs und `data-zeile="<id>:<n>"` je Zeile im HTML), `test_json_ereignisse_parsebar`, `test_deterministisch` (zweimal bauen → gleich), `test_selbsturteil_marke`, `test_player_js_hat_stop_vor_start` (String-Check: Start-Funktion ruft zuerst `stop()`), `test_abbruch_bei_fehlern` (CLI-Funktion liefert Exit 1).
- [ ] Step 2–4: FAIL → implementieren → PASS.
- [ ] Step 5: Seite mit Fixtures bauen, in headless Chromium öffnen (`chromium --headless --screenshot=… --window-size=1200,2000 file://…`), Screenshot ansehen: Noten sichtbar, keine leeren Karten.
- [ ] Step 6: Commit `feat(lehrplan): Kurationsseite mit Noten und Ton`.

### Task 5–8: Inhalte Stufe 1

Je Task zwei Bereiche, Datei `tool/lehrplan/inhalt/<bereich>.py` mit `UEBUNGEN: list[Uebung]`. Test je Task in `test_inhalt.py`: `pruefe([u for u in ALLE if u.bereich in {...}], stufen_komplett=(1,))` → `[]` (die Groove-Pflicht-IDs nur im Groove-Task). Am Ende jeder Task: `python3 pruefen.py` zeigt die Bereiche; Commit `content(lehrplan): Stufe 1 <bereiche>`.

Inhaltsrahmen (Tempo Stufe 1: Start 60–70, Ziel 80–100 BPM; Takt 4 jeder Zeile variiert):

- **Task 5 — groove, fuss**
  - groove: `einstieg` (app_id entry: HH Viertel, BD 1+3; 70→70), `rock8` (app_id rock8: HH 8tel, SN 2+4, BD 1+3; Prüfübung), Rock-Beat mit Kick-Varianten (1, 3, 3+ / 1, 1+, 3), Rock-Beat mit offener Hi-Hat auf der 4+, Ride-Beat mit Crash auf der 1 (C1/RD → Selbsturteil).
  - fuss: Kick 1+3 → alle Viertel unter 8tel-HH, Kick auf den „und"s (1+, 3+), Kick-Doppel 3, 3+, Kick-Mix aus den Figuren; Prüfübung messbar.
- **Task 6 — fill, wege**
  - fill: Groove 3 Takte + Fill-Takt jeweils: 4 Achtel Snare auf der 4; Achtel auf 3–4; Viertel-Triolen-Gefühl vermeiden (Stufe 1 nur 8tel); dann mit Crash+Kick auf der 1 nach dem Fill (C1, Prüfübung Selbsturteil); Fill über Snare→T1→F1 in Achteln.
  - wege: Achtel paarweise Snare-T1-T2-F1; Viertel ums Set gegen Kick Viertel; Groove mit Crash auf jeder neuen Zeile; Ride statt Hi-Hat. Prüfübung Selbsturteil.
- **Task 7 — koord, timing**
  - koord: HH 8tel fest, Kick wandert über alle 8tel-Plätze (eine Platzierung je Takt); Snare 2+4 gegen Kick Achtel-Offbeats; HH Viertel + Kick Achtel; Hände zusammen vs. abwechselnd (HH/SN-Unisono auf 2+4). Prüfübung messbar.
  - timing: Rock-Beat mit Klick `zwei_vier`; Klick `eins`; Klick setzt aus (`Klick('viertel',1,2)`); Unterteilungs-Treppe auf der Snare (Takt 1 Viertel, 2 Achtel, 3 Triolen, 4 16tel) über Kick-Vierteln. Prüfübung = Rock-Beat mit Klick-Pause (messbar).
- **Task 8 — dynamik, lesen**
  - dynamik: HH-8tel mit Akzent auf den Zählzeiten; Akzent auf den „und"s; leise Snare-Achtel mit lauter 2+4; Akzent-Wanderung je Takt. Prüfübung messbar (Gate ohne Anschlag-Schwelle, Hinweis auf der Seite).
  - lesen: Ganze/Halbe/Viertel auf der Snare über Kick-Vierteln; Viertel-Pausen; Achtel und Achtel-Pausen; gemischte Zeile. Prüfübung messbar.

### Task 9: Ausliefern und Gesamtprüfung

- [ ] Step 1: `cd tool/lehrplan && python3 -m unittest -v` → alle PASS; `python3 pruefen.py` → Übersicht 8 Bereiche × Stufe 1, 3–5 je Bereich, keine Fehler.
- [ ] Step 2: `python3 build_seite.py /tmp/…/stufe1.html`, Screenshot in headless Chromium ansehen (alle Bereiche, Noten sichtbar).
- [ ] Step 3: Seite für Uli erreichbar machen (Weg nach Lage: `tailscale serve` auf dem NUC wie bei den APKs, sonst Kopie auf den PC); Link oder Pfad an Uli.
- [ ] Step 4: README um Ablauf ergänzen, Commit, Push, PR #44 aktualisieren.
