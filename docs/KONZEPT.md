Status: Gültiges Konzept. Ersetzt alle früheren Konzeptdokumente.
BERICHT_NEUKONZEPT.md, BERICHT_NEUKONZEPT_ERGAENZUNG.md, BRIEF_SONG_UEBUNGEN.md,
BRIEF_ETAPPE1_PAD.md → docs/archive/. Was dort steht und hier fehlt, gilt nicht.
Stand: 13.12.2026 · Fassung 3
1. Kern
Die App hört deine Schläge, vergleicht sie mit dem Soll und sagt dir, was du korrigieren sollst.
Alles, was dazu nicht beiträgt, steht auf dem Parkplatz (Abschnitt 7).
2. Vision
Die App begleitet einen Drummer vom Einstieg bis „100". Sie misst, wo jemand steht,
und beantwortet: „Was mache ich jetzt?" Fortschritt = bestandene Gates, nicht
konsumierte Inhalte oder Kalenderwochen.
Keine Mechanik ist auf eine Einzelperson zugeschnitten. Ziele, Stil und Niveau
bestimmt der Nutzer; die App misst Können statt Selbstauskunft.
3. Rahmen
Instrumente und Messwege (Dual-Konzept): Pad und Set mit je zwei Messwegen.
Set: E-Drum-Set per MIDI. Akustisches Set per Mikrofon ist geparkt, bis
Kick/Snare/Hi-Hat aus dem Audio sicher unterscheidbar sind.
Pad: Übungspad per Handy-/Gerätemikrofon (Hauptweg). Aufgeklebter
Piezo-Sensor (Schwingungsaufnehmer) ist zunächst nur ein Versuch.
„Null": Sitzt am Set und kann einen Takt durchhalten. Griff, Haltung und
Set-Aufbau liegen außerhalb der App. Keine Lehrerfigur.
Einstieg wird gemessen: Einstiegsübung (Platzhalter: Viertel Hi-Hat,
Bassdrum auf 1 und 3, 8 Takte bei 70 BPM ohne Abbruch). Wer sie nicht schafft,
bekommt den Hinweis „erst Grundlagen" statt eines unpassenden Pfads.
„100": Alle Gates der höchsten Stufe bestanden und ein beliebiger
importierter Song innerhalb definierter Toleranzen spielbar.
Genre-neutral: Stufen und Gates sind stilunabhängig formuliert.
Rock/Punk/Metal ist der erste Inhaltsstrang, nicht das Modell.
4. Architektur — drei Schichten, von unten gebaut
Messkern: Schlagquelle → Abgleich Ist/Soll pro Schlag. Trägt mehrere
Schlagquellen: MIDI (E-Drum, später evtl. Pad mit Piezo) und Mikrofon (Pad).
Dazu Mapping Note → Instrument (MIDI), Latenzmessung und -kompensation.
Ohne UI testbar.
Fähigkeitsmodell: Gates mit Zahlen (Tempo, Timing-Streuung, Velocity-
Konstanz, Fehlerquote, Dauer). Bestimmt Stand und nächsten Schritt.
Pfad und Inhalte: Grooves, Fills, Rudiments, Songs. Wächst langfristig;
Schicht 1 und 2 müssen von Anfang an tragen.
4a. Drei Teile, parallel
An drei Teilen wird parallel gearbeitet, ohne feste Reihenfolge — je nachdem,
wo gerade Ideen da sind. Jeder Teil hat eigene Etappen, eigene Abnahme und
eigene Branches; kein Teil wartet auf einen anderen.
Gemeinsamer Unterbau (gehört keinem Teil allein): Messkern, Klick/Metronom,
Notenmodell, Latenz-Kalibrierung, Fähigkeitsmodell mit Gates.
Teil 1 Songs — Songs aus der eigenen MP3 lernen
Noten-Extraktion auf dem eigenen Rechner, nicht auf dem Handy: Demucs trennt
die Spuren, ADTOF erkennt die Schläge.
Danach: „Song-Paket" (Einzelspuren, Taktraster, vereinfachte Stufen),
Song-Player in der App, Messung am Set per MIDI.
Stufen sind jederzeit spielbar. Ein bestandenes Gate erscheint nur als Haken
„sitzt"; es sperrt nichts.
Bekannte Grenze: Die automatische Transkription traf bei „Bring Me To Life"
nur etwa die Hälfte der Noten. Importierte Noten (MIDI/Guitar Pro aus eigener
Quelle) sind deutlich besser.
Recht: nur eigene Dateien. Kein Abgreifen von Songsterr, kein YouTube-Download.
Stand: Browser-Prototyp 3 (Wegwerf-Prototyp), Pipeline-Spike; nichts in der App.
Teil 2 Pad — Übungen am Übungspad
Ziel: Stick-Kontrolle, Schnelligkeit, Ausdauer usw.
Messung per Handy-/Gerätemikrofon ist der Hauptweg und bleibt möglich.
Piezo-Sensor ist zunächst ein Versuch; erst bei Erfolg wird er zweite Methode.
Der alte, abgenommene Mikrofon-Messweg (Sept. 2026) liegt im Git-Tag
legacy-v0 und wird als Steinbruch zurückgeholt.
Hand-Zuordnung (rechts/links) gibt es am Pad nur über das Sticking der
Sollnote; gemessen wird sie nicht.
Teil 3 Set — Übungen am E-Drum-Set per MIDI
Inhalte: Grooves, Technik, Timing, Beweglichkeit (Wege ums Set).
Groove-Vokabular (Nachschlagesammlung echter Song-Grooves mit Songname)
gehört hierher und speist sich später auch aus Teil 1.
Baut auf Etappe 1 Kit auf (Abschnitt 6). Die Übe-Werkzeuge aus Abschnitt 6a
gehören hierher und gelten für alle Teile.
5. Messgrößen pro Schlag
Timing-Abweichung in ms (latenzkompensiert)
Velocity (Anschlagstärke; per Mikrofon nicht verfügbar)
Instrument richtig / falsch
Schlag fehlend / zusätzlich
Hand-Zuordnung wird weder über MIDI noch per Mikrofon gemessen und daher
nicht behauptet.
6. Teil 3 Set, Etappe 1 — Kit-Messkern + ein Gate
Legt zugleich den gemeinsamen Messkern (Abschnitt 4a) an.
Stand: Plan = PR #40, Umsetzung = PR #41 (beide Draft); Abnahme am MegaDrum offen.
Umfang
MIDI-Eingang vom MegaDrum, Mapping-Konfiguration
Latenz messen und kompensieren
Metronom + Soll-Pattern
Abweichung pro Schlag (Abschnitt 5)
Eine Feedback-Ansicht
Eine Übung mit einem Gate: Basic Rock Beat (Achtel)
Einstiegsübung (Abschnitt 3)
Abnahme (Zahlen festzulegen in §0)
Latenz: gemessen, dokumentiert, kompensiert; Restfehler ≤ X ms
Messkern gegen aufgezeichnete MIDI-Referenzdateien: Ergebnis reproduzierbar
Gate „Basic Rock Beat" mit definierten Schwellen; Bestehen/Nichtbestehen
nachvollziehbar aus den Messwerten
Codebasis: Bestehender Code ist Steinbruch, nicht Basis.
Vor dem Neustart: Stand per Git-Tag legacy-v0 sichern (nichts wird gelöscht).
§0 enthält eine Bestandsaufnahme des Altcodes: je Modul Zweck, Zustand
(funktioniert / defekt / unbekannt), Wiederverwendung (ja / nein / später, Parkplatz).
6a. Übe-Werkzeuge (Teil 3 Set, gelten für alle Teile)
Anlass: Übung am Set mit Drumeo (Beat mit Wechsel auf Double Time und Half Time,
17.11.2026). Normaler Beat und Half Time gingen, Double Time war zu schnell.
Drumeo bot weder einen Tempo-Regler noch die Möglichkeit, den schweren Teil
einzeln zu üben. Ergebnis: Schwachstelle erkannt, aber nicht trainierbar.
Tempo selbst wählen: jede Übung auch langsamer spielbar (z. B. 60 / 80 / 100 %
des Zieltempos). Messung läuft bei jedem Tempo; das Gate gilt nur beim
Zieltempo — langsamer üben ist erlaubt, zählt aber nicht als bestanden.
Abschnitt isolieren: einen Teil einer Übung (z. B. nur die Double-Time-Takte)
herauslösen und in Schleife spielen, mit Klick und Messung.
Tempo-Treppe (Ausbau): in der Schleife steigt das Tempo automatisch, sobald
der Abschnitt bei einem Tempo sauber sitzt (Schwellen aus dem Fähigkeitsmodell).
Bewertung erst nach Abnahme von Etappe 1. Half-/Double-Time-Varianten selbst
bleiben auf dem Parkplatz (Abschnitt 7); die Werkzeuge gelten für jede Übung.

7. Parkplatz
Nicht Teil der aktuellen Arbeit in einem der drei Teile.
Pad-Training und Song-Import sind keine Parkplatz-Themen mehr (jetzt Teil 2 und Teil 1).
Akustisches Set per Mikrofon (bis Kick/Snare/Hi-Hat sicher unterscheidbar)
Off-Kit-Übungen (Widerstandstrainer)
ComfyUI-Bilder/-Videos
Hybrid-Rudiments
Weitere Genres
Half-/Double-Time-Varianten als eigene Inhalte
8. Offene Fragen
MIDI-Routing neben Superior Drummer: gleicher Rechner? Betriebssystem?
(Windows: ggf. virtueller Splitter nötig; Linux/ALSA: unkritisch — Einschätzung)
Abgrenzung zu Melodics: Melodics bietet E-Kit-Feedback via MIDI am
Desktop. Unterscheidungsmerkmal (Fähigkeitsmodell mit Gates? Linux?)
konkret prüfen und festhalten — Einschätzung, nicht verifiziert.
Abgrenzung zu Drumeo: Drumeo bietet inzwischen eine Mikrofon-Option mit
Feedback (Beobachtung 17.11.2026, nicht im Detail geprüft). Was genau dort
gemessen wird, ist offen. Mögliche Unterscheidung: Tempo-Regler, Abschnitt-
Schleife und Tempo-Treppe (Abschnitt 6a), Gates statt konsumierter Inhalte.
Stufen-Modell: Anzahl Stufen und Gates bis „100"
Gates je Messquelle: gelten dieselben Schwellen für MIDI und Mikrofon?
(Mikrofon: ±8 ms Restunsicherheit, keine Anschlagstärke)
Piezo-Weg: über den MegaDrum als MIDI oder eigener Eingang? Klärt der Versuch.
