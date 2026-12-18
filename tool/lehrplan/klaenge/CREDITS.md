# Klänge der Lehrplan-Seiten

Zwei Sets, beide unter [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/),
SFZ-Fassungen von kinwie:

- `muldjord/` — **MuldjordKit** von Lars Muldjord (Tama Superstar, aufgenommen 2010):
  https://github.com/sfzinstruments/DrumGizmo.MuldjordKit
- `drs/` — **DRSKit** vom DrumGizmo-Team (Lars Muldjord, Bent Bisballe Nyeng) mit Jes Eiler
  von DRSDrums (Paiste-Becken): https://github.com/sfzinstruments/DrumGizmo.DRSKit

Änderungen: je Instrument drei Schläge (leise/mittel/laut) ausgewählt, alle Mikrofone zu Mono
gemischt, am Anschlag beschnitten, gekürzt, normalisiert, als Opus kodiert.
Nachbauen: `python3 bau_klaenge.py <muldjord|drs> <cache-verzeichnis>` (welche Schläge: `<set>/auswahl.json`).
