# Freie Quellen für den Lehrplan

## Groove MIDI Dataset (Magenta, CC BY 4.0)

1150 MIDI-Aufnahmen von zehn Drummern (Grooves und Fills, viele Stile).
`gmd.py` macht daraus Kandidaten-Übungen: runden ins 16tel-/Triolenraster, Hände zuordnen,
Grooves als typischste 8-Takt-Phrase, Fills als 3 Takte Groove + Fill-Takt mit Landung auf der Eins.

    curl -LO https://storage.googleapis.com/magentadata/datasets/groove/groove-v1.0.0-midionly.zip
    unzip groove-v1.0.0-midionly.zip -d /tmp/gmd
    cd tool/lehrplan && python3 -m quellen.gmd /tmp/gmd/groove /tmp/gmd-kandidaten.html --max 40

Die Kandidatenseite ist zum Auswählen da; ausgewählte Übungen kommen von Hand nach `inhalt/`
(mit Quellenangabe im Hinweis).

Übersicht über den ganzen Datensatz (Tabelle mit Filtern nach Art, Richtung, Tempo,
Schwierigkeit, Zwischenschlägen; Noten + Ton auf Klick):

    python3 -m quellen.uebersicht /tmp/gmd/groove /tmp/drum-coach-gmd.html

Original-Aufnahmen (Uli, 17.12.: „mit den Original-Aufnahmen überlagern“): das volle Archiv
`groove-v1.0.0.zip` (5,1 GB, mit Audio) laden, dann

    python3 -m quellen.audio groove-v1.0.0.zip /tmp/gmd/groove ~/apk-download/gmd-audio
    python3 -m quellen.uebersicht /tmp/gmd/groove ~/apk-download/drum-coach-gmd.html

Audio und MIDI sind zeitgleich (gemessen: Kick-Versatz ≤ 6 ms). Die Übersicht verweist auf
`gmd-audio/<name>.ogg` neben der Seite; der Player spielt sie im Originaltempo in Schleife.
