# Teil 3 Set — Lehrplan-Inhalte und Lehrplan-Werkzeug

Stand: 13.12.2026 · Entwurf zur Freigabe durch Uli
Bezug: docs/KONZEPT.md Fassung 3 (Draft-PR #43), §4a Teil 3 Set

## 1. Worum es geht

Uli will am Set „Schlagzeug spielen lernen. As easy as that. Mit allem was dazu
gehört". Die Inhalte von Teil 3 sind deshalb kein loser Übungskatalog, sondern
ein **Lehrplan**: Bereiche × Stufen, vom Einstieg bis zum Song-Spielen, und die
App sagt später „Was mache ich jetzt?" (KONZEPT §2).

Dieses Dokument legt fest:
1. die Gestalt des Lehrplans (Bereiche, Stufen, was eine Übung ist),
2. ein Werkzeug, mit dem der Lehrplan einmal geschrieben und zweimal ausgegeben
   wird: als **Kurationsseite** zum Prüfen am Set und (später) als App-Daten,
3. den Umfang der ersten Lieferung: **Stufe 1 komplett**.

Es wird hier noch nichts in der App gebaut.

## 2. Ziele, Nicht-Ziele, Anti-Ziele

Ziele
- Ein Lehrplan, der alle Bereiche des Schlagzeugspiels abdeckt und von unten
  (Beginner) nach oben wächst.
- Uli kann jede Übung am Set **sehen (Noten) und hören** und je Übung sagen, was
  raus, anders oder dazu soll.
- Das Datenformat trägt später den App-Import und die Messung, ohne Neuschreiben.

Nicht-Ziele (diese Runde)
- Kein Bildschirm in der App, kein Dart-Code, kein Merge-Bedarf an #40/#41.
- Keine Stufen 2 und 3 ausgeschrieben — nur ihre Ziele als Gerüst (§4).
- Keine Lehrtexte, Ansagen, Fotos, Videos.
- Kein Song-Material aus fremden Quellen (Recht: nur eigener Lehrstoff;
  Songnamen dürfen als Hinweis „klingt wie …" stehen, keine Noten aus Tabs).

Anti-Ziele (wäre ein Fehlschlag, auch wenn es technisch läuft)
- Ein Kurs mit Hunderten Lektionen im Mitspielen-oder-weiter-Modell (verworfen,
  FocusPilot 9f24a1f9). Es bleibt ein Trainingsraum: wenige, gute Übungen je
  Bereich und Stufe, jede in jedem Tempo übbar.
- Langweilige Drill-Kolonnen. Regel von Uli (30.09.): „so abwechslungsreich und
  groovy wie möglich".
- Übungen, die die App nicht ehrlich messen kann, als „gemessen" ausgeben
  (Grundsatz „lieber keine Zahl als eine falsche").

## 3. Bereiche (von Uli bestätigt, 13.12.)

| Kürzel | Bereich | Inhalt |
|---|---|---|
| groove | Grooves | Rock-8tel bis Metal, Shuffle, Half Time |
| fill | Fills und Übergänge | aus dem Groove raus und wieder rein, Crash auf der 1 |
| fuss | Füße | Kick-Figuren, Hi-Hat-Fuß, später Doublebass |
| koord | Koordination | Hände und Füße unabhängig |
| timing | Timing | Tempo halten, Unterteilungen, Klick auf 2 und 4, Pausen durchzählen |
| dynamik | Dynamik | Akzente, Ghost Notes, leise/laut |
| wege | Beweglichkeit ums Set | Toms, Becken, Wege zwischen den Trommeln |
| lesen | Noten lesen | läuft mit: jede Übung erscheint als Noten; eigene Leseübungen nur auf Stufe 1 (Notenwerte, Pausen) |

## 4. Stufen

Stufen gehen quer durch alle Bereiche. Eine Stufe ist ein Niveau, kein Kapitel:
Wer Stufe 1 im Bereich Grooves „sitzt", kann trotzdem in Füße noch Stufe 1 üben.

| Stufe | Ziel in einem Satz |
|---|---|
| 1 Einstieg | Ein Achtel-Rock-Beat sitzt bei 70–100 BPM, mit einfachem Fill am Teilende und Crash auf der 1. |
| 2 Grundlagen | Kick-Varianten, 16tel-Hi-Hat, erste Ghost Notes, Fills über eine halbe bis ganze Taktlänge, Ride statt Hi-Hat. |
| 3 Aufbau | 16tel-Grooves, Half Time, Shuffle, Hi-Hat-Fuß, erste Doublebass-Figuren, Fills über die Toms. |

Stufe 1 wird in dieser Runde ausgeschrieben. 2 und 3 stehen nur als Ziel, damit
Stufe 1 nicht in eine Sackgasse läuft. Wie viele Stufen es bis „100" gibt, bleibt
offen (KONZEPT §8).

**Gate je Stufe und Bereich:** Je Bereich und Stufe ist genau eine Übung als
**Prüfübung** markiert. Bestanden = „sitzt" (Haken), sperrt nichts (wie im
Song-Lernweg, FocusPilot 4866a27d). Schwellen startweise wie beim Gate „Basic
Rock Beat" aus Etappe 1; echte Werte erst nach der MegaDrum-Abnahme.

*Festlegung Claude (Prüferfrage):* Eine Prüfübung **darf** Stimmen enthalten,
die der Messkern noch nicht kennt (Crash, Toms, Hi-Hat-Fuß). Dann gilt, wie
schon im Trainingsraum entschieden (FocusPilot 1d3cf722): „sitzt" setzt der
Übende selbst, bis der Messkern diese Stimmen kann. Die Seite und die Prüfung
zeigen je Prüfübung „Gate: gemessen" oder „Gate: Selbsturteil". Wo es den Inhalt
nicht verbiegt, wird die Prüfübung so geschrieben, dass sie messbar ist (Fill auf
der Snare statt über die Toms); Crash und Toms werden dafür nicht künstlich
weggelassen.

*Festlegung Claude:* Das Gate gilt für die Prüfübung **als Ganzes**: alle ihre
Zeilen der Reihe nach, jede Zeile zweimal (8 Takte), beim Ziel-BPM.

## 5. Was eine Übung ist (Datenmodell)

Je Übung:
- `id` (stabil, z. B. `groove.1.rock8`), `bereich`, `stufe`
- `titel` Englisch (App-Sprache, FocusPilot 29cd41f0); `hinweis` Deutsch, ein Satz
  für die Kurationsseite (worauf achten)
- `zeilen`: die Noten, je Zeile 4 Takte im 4/4 (Takt 1–3 Figur, Takt 4 kleine
  Steigerung oder Fill, wie im alten Katalog bewährt); 1–4 Zeilen je Übung,
  jede Zeile eine Variante, von leicht nach schwerer
- `tempo`: Start-BPM und Ziel-BPM (Übe-Werkzeuge aus KONZEPT §6a: langsamer ist
  erlaubt, das Gate gilt beim Ziel-BPM)
- `klick`: Klickmuster, Vorgabe „Viertel"; Timing-Übungen nutzen „nur 2 und 4",
  „nur 1" oder „Klick setzt für N Takte aus" — die App kann das heute noch nicht,
  das Werkzeug hält es trotzdem fest und die Seite spielt es so ab
- `pruefung`: ja/nein (§4)
- `klingt_wie` (optional): Songname als Höreindruck, ohne Noten aus dem Song
- `messbar`: wird vom Werkzeug **berechnet**, nicht von Hand gesetzt: „ja", wenn
  die Übung nur Hi-Hat (zu, offen), Snare und Kick nutzt (das kennt der Messkern
  heute, `Voice { hiHat, snare, kick }` in lib/measure/kit.dart auf etappe1-kit);
  sonst „noch nicht" mit Liste der fehlenden Stimmen. Ghost-/Akzent-Unterschiede
  gelten als messbar über die Anschlagstärke, sind aber ohne Gate-Schwelle.

Noten in der Notenschrift von `tool/katalog/sheetlang.py` (Stand Tag
`legacy-v0-stapel`): Spuren `HH HO HP SN SR BD T1 T2 F1 F2 C1 C2 RD RB CH SP`,
Hände `R/L`, Füße `K/P`, Werte `1 2 4 8 16 32`, Flags `.` `>` `g` `f` `d`,
Triolen `3(…)`, Fußseiten `r/l`, 24 Ticks je Viertel (gleich `ticksPerQuarter`
im neuen Code), Handprüfung (eine Hand nie auf zwei Trommeln gleichzeitig).

## 6. Umfang Stufe 1

Je Bereich 3–5 Übungen, zusammen etwa 30–40, davon je Bereich genau eine
Prüfübung. Stufe 1 setzt bei „Null" an (KONZEPT §3: sitzt am Set und hält einen
Takt) — die Einstiegsübung aus Etappe 1 (Viertel Hi-Hat, Kick auf 1 und 3) und
der Basic Rock Beat sind die ersten beiden Grooves.

*Festlegung Claude (Prüferfrage):* Im Lehrplan heißen sie nach dem neuen
Schema (`groove.1.einstieg`, `groove.1.rock8`) und tragen ein Feld
`app_id` (`entry`, `rock8`), damit gespeicherte Ergebnisse aus Etappe 1 später
zugeordnet werden. Im Lehrplan dürfen sie ins Zeilenformat (4 Takte, Start- und
Ziel-BPM) gebracht werden. Die beiden Übungen **in der App** bleiben bis zur
MegaDrum-Abnahme genau wie in Etappe 1 — sie sind dort Abnahmeübungen, nicht
Lehrplan. `entry` belegt einen der Groove-Plätze.

Die Übungen schreibt Claude aus allgemeinem Schlagzeug-Lehrstoff. Was Uli auf
der Seite ablehnt oder ändern will, wird geändert, bevor irgendetwas in die App
geht (Regel d2c88437: Inhalte kuratiert der Nutzer).

## 7. Lösungswege (Approaches)

- **A – Lehrplan-Werkzeug mit Kurationsseite (gewählt von Uli, 13.12.).**
  Notenschrift aus `tool/katalog` zurückholen und um Bereich/Stufe/Tempo/Klick
  erweitern, Lehrplan darin schreiben, Kurationsseite mit Noten und Ton erzeugen,
  später App-Daten auf Knopfdruck. Unabhängig von #41 und vom MegaDrum; Uli sieht
  und hört echte Noten.
- B – Gleich in die App bauen (Dart-Übungen plus Lehrplan-Bildschirm). Verworfen:
  stapelt auf das ungemergte #41, viel Bildschirmarbeit vor geprüftem Inhalt,
  Prüfen nur in der App.
- C – Erst nur ein Textdokument. Verworfen: am Set nicht prüfbar, die Noten
  müssen trotzdem geschrieben werden.

## 8. Das Werkzeug

Ort: `tool/lehrplan/` (neu). `sheetlang.py` wird aus `legacy-v0-stapel`
übernommen (Steinbruch-Regel: gezielt herauskopieren), mit seinen Tests.
Alles andere aus `tool/katalog` (Blatt-Form, Seed-Patch, Dart-Generator der alten
App) wird **nicht** übernommen — die alte App gibt es nicht mehr.

Bausteine:
1. **Daten**: eine Python-Datei je Bereich (`groove.py`, `fill.py`, …) mit den
   Übungen als Datenobjekten (§5).
2. **Prüfung** (`python3 tool/lehrplan/pruefen.py`): parst alle Übungen, prüft
   Raster, ganze Takte, Handprüfung, eindeutige IDs, genau eine Prüfübung je
   Bereich und Stufe, Start-BPM ≤ Ziel-BPM; druckt eine Übersicht Bereich ×
   Stufe mit Anzahl und „messbar".
3. **Kurationsseite** (`build_seite.py <ausgabe.html>`): eine HTML-Datei, die
   auf dem PC oder Laptop im Browser läuft.
   - Raster oben: Bereiche × Stufen mit Anzahl, Klick springt zum Bereich.
   - Je Übung: Titel, ID, deutscher Hinweis, Tempo Start → Ziel, Klickmuster,
     „klingt wie", Marke „Prüfübung" und „messbar / noch nicht messbar (Toms)".
   - Noten je Zeile mit Zeilennummer und Zählhilfe (abcjs, Schlagzeug-System wie
     im alten Katalog).
   - **Abspielen** je Zeile: Schlagzeugklang plus Klick nach dem Klickmuster, Tempo
     wählbar (Start, Ziel, frei), Schleife an/aus. Neu gegenüber dem alten Katalog.
   - Rückmeldung: Uli nennt „ID + Zeile + was"; die Seite muss dafür nichts
     speichern.
4. **App-Ausgabe**: nicht in dieser Runde. Das Datenformat ist so gewählt, dass
   ein späterer Generator `Exercise`-Objekte (Tempo, Takte, Treffer je Stimme,
   Gate) daraus erzeugen kann. Für die heute messbaren Übungen geht das ohne
   Änderung am Messkern. *Festlegung Claude (Prüferfrage):* Das Datenformat
   speichert die Zeilen vollständig (4-Takt-Abläufe). Das heutige `Exercise`
   kennt nur einen wiederholten Takt (`barHits`); es muss in der späteren
   App-Spec auf mehrtaktige Abläufe erweitert werden. Das ist bewusst Sache
   jener Spec, nicht dieser Runde.

Reines Python 3 ohne Fremdpakete für Prüfung und Seite; die Seite lädt abcjs
(wie bisher) aus dem Netz.

## 9. Ablauf und Abnahme

1. Werkzeug + Stufe 1 bauen, Prüfung grün, Seite erzeugt.
2. Uli öffnet die Seite am Set, hört und spielt die Übungen, meldet je Übung
   „passt / ändern / raus / fehlt".
3. Änderungsrunde(n), bis Uli Stufe 1 freigibt.
4. Danach getrennt entscheiden: Stufe 2 schreiben, oder App-Ausgabe +
   Lehrplan-Bildschirm planen (eigene Spec).

Abnahme dieser Runde: Prüfung läuft fehlerfrei; die Seite zeigt alle
Stufe-1-Übungen mit Noten, spielt jede Zeile im gewählten Tempo mit Klick ab;
Uli hat Stufe 1 freigegeben.

## 10. Für den Bauenden offen

- Wie die Seite den Schlagzeugklang erzeugt (abcjs-Synth mit General-MIDI-
  Schlagzeug oder eigene Samples) — Hauptsache, Instrumente sind unterscheidbar.
- Genaue Aufteilung der 30–40 Übungen auf die Bereiche.
- Wie die Seite zu Uli kommt (Datei auf den PC kopieren oder über den NUC
  ausliefern).
