import json
import re
import unittest

from build_seite import PLAYER_JS, baue_seite, main
from modell import Klick
from test_modell import ROCK8
from test_pruefen import ue

CRASH = ROCK8.replace('HH: R8 R8', 'HH: -8 R8', 1) + '\nC1: R8 -8 -4 -2 | -1 | -1 | -1'


def fixtures():
    return [ue('a', pruefung=True, hinweis='Zähl laut mit.', klingt_wie='Back in Black'),
            ue('b', zeilen=(ROCK8, CRASH), klick=Klick('zwei_vier')),
            ue('c', zeilen=(CRASH,))]


class Seite(unittest.TestCase):
    def setUp(self):
        self.html = baue_seite(fixtures())

    def test_jede_uebung_und_zeile_auf_seite(self):
        for u in fixtures():
            self.assertIn(f'id="{u.id}"', self.html)
            for n in range(1, len(u.zeilen) + 1):
                self.assertIn(f'data-zeile="{u.id}:{n}"', self.html)
        self.assertIn('Zähl laut mit.', self.html)
        self.assertIn('Back in Black', self.html)

    def test_json_ereignisse_parsebar(self):
        blocks = re.findall(r'<script type="application/json" id="d-([^"]+)">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 4)
        d = json.loads(dict(blocks)['fuss.1.b:2'])
        self.assertEqual(d['takte'], 4)
        self.assertEqual(d['klick'][:2], [24, 72])
        self.assertIn([0, 'C1', 0, 0, 0], d['ereignisse'])
        self.assertIn('abc', d)

    def test_deterministisch(self):
        self.assertEqual(self.html, baue_seite(fixtures()))

    def test_selbsturteil_marke(self):
        karte_c = self.html.split('id="fuss.1.c"')[1].split('<article')[0]
        self.assertNotIn('Selbsturteil', karte_c)  # keine Prüfübung
        self.assertIn('noch nicht messbar: C1', karte_c)
        p = baue_seite([ue('p', zeilen=(CRASH,), pruefung=True)])
        self.assertIn('Gate: Selbsturteil', p)
        karte_a = self.html.split('id="fuss.1.a"')[1].split('<article')[0]
        self.assertIn('Gate: gemessen', karte_a)
        self.assertIn('Prüfübung', karte_a)

    def test_stufenziele_und_raster(self):
        self.assertIn('Einstieg', self.html)
        self.assertIn('href="#b-fuss"', self.html)

    def test_player_js_hat_stop_vor_start(self):
        body = PLAYER_JS.split('function start(')[1]
        self.assertLess(body.index('stop()'), body.index('plane()'))
        self.assertIn(PLAYER_JS, self.html)

    def test_abbruch_bei_fehlern(self):
        import io
        import tempfile
        from contextlib import redirect_stdout
        kaputt = [ue('a', tempo_start=100, tempo_ziel=80)]
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            self.assertEqual(main([f'{d}/x.html'], uebungen=kaputt, stufen_komplett=()), 1)
            self.assertEqual(main([f'{d}/x.html'], uebungen=fixtures(), stufen_komplett=()), 0)


if __name__ == '__main__':
    unittest.main()


class PlayerBus(unittest.TestCase):
    def test_jede_wiedergabe_hat_eigenen_bus(self):
        start = PLAYER_JS.split('function start(')[1].split('function folgeAufnahme')[0]
        self.assertIn('bus = ', start)
        self.assertIn('gruppen[g]', start)  # Mischpult-Kanäle hängen am Bus der Wiedergabe

    def test_stop_schaltet_bus_stumm(self):
        stop = PLAYER_JS.split('function stop(')[1].split('\n  }')[0]
        self.assertIn('disconnect', stop)


class Fortschritt(unittest.TestCase):
    def test_noten_mit_klassen_fuer_taktstriche(self):
        from build_seite import _SEITEN_SKRIPT
        self.assertIn('add_classes: true', _SEITEN_SKRIPT)

    def test_player_zeichnet_cursor_und_balken(self):
        self.assertIn('requestAnimationFrame', PLAYER_JS)
        self.assertIn('abcjs-bar', PLAYER_JS)
        self.assertIn("'f-'", PLAYER_JS)
        html = baue_seite(fixtures())
        self.assertIn('class="fortschritt" id="f-fuss.1.a:1"', html)
        self.assertIn('id="z-fuss.1.a:1"', html)


class Klaenge(unittest.TestCase):
    def test_seite_bettet_alle_samples_ein(self):
        html = baue_seite(fixtures())
        m = re.search(r'<script type="application/json" id="klaenge">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m)
        daten = json.loads(m.group(1))
        self.assertEqual(set(daten), {'muldjord', 'drs'})
        for kit, stimmen in (('muldjord', ('BD', 'SN', 'HH', 'HO', 'T1', 'T2', 'F1', 'C1', 'C2', 'RD', 'RB', 'CH')),
                             ('drs', ('BD', 'SN', 'SR', 'HH', 'HO', 'HP', 'T1', 'T2', 'F1', 'C1', 'C2', 'RD', 'RB'))):
            for stimme in stimmen:
                self.assertEqual(len(daten[kit][stimme]), 3, (kit, stimme))
                self.assertTrue(all(len(s) > 1000 for s in daten[kit][stimme]), (kit, stimme))

    def test_namensnennung_auf_seite(self):
        html = baue_seite(fixtures())
        self.assertIn('MuldjordKit', html)
        self.assertIn('DRSKit', html)
        self.assertIn('CC BY 4.0', html)

    def test_player_dekodiert_samples_mit_synth_als_ersatz(self):
        self.assertIn('decodeAudioData', PLAYER_JS)
        self.assertIn('PROBEN', PLAYER_JS)
        self.assertIn('KLANG[', PLAYER_JS)  # Synth bleibt für Stimmen ohne Sample


class ZwischenAnzeige(unittest.TestCase):
    def test_karte_zeigt_zwischenschlaege(self):
        self.assertIn('Zwischenschläge 0 %', baue_seite(fixtures()))


class Umbruch(unittest.TestCase):
    def test_acht_takte_zwei_notenzeilen(self):
        from build_seite import umbrechen
        abc = '[V:H] |: a | b | c | d | e | f | g | h :|\n[V:F] |: 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 :|\n'
        self.assertEqual(umbrechen(abc),
                         '[V:H] |: a | b | c | d |\n[V:F] |: 1 | 2 | 3 | 4 |\n'
                         '[V:H] e | f | g | h :|\n[V:F] 5 | 6 | 7 | 8 :|\n')

    def test_vier_takte_unveraendert(self):
        from build_seite import umbrechen
        abc = '[V:H] |: a | b | c | d :|\n[V:F] |: 1 | 2 | 3 | 4 :|\n'
        self.assertEqual(umbrechen(abc), abc)

    def test_player_cursor_kennt_notenzeilen(self):
        self.assertIn('reihen', PLAYER_JS)


class Original(unittest.TestCase):
    def test_aufnahme_in_zeilendaten_und_schalter(self):
        import dataclasses
        u = dataclasses.replace(fixtures()[0], aufnahme={'datei': 'gmd-audio/x.ogg', 'bpm': 96})
        html = baue_seite([u])
        self.assertIn('"aufnahme":{"bpm":96,"datei":"gmd-audio/x.ogg"}', html)
        self.assertIn('Original-Aufnahme (96 BPM)', html)

    def test_player_spielt_aufnahme(self):
        self.assertIn('preservesPitch = true', PLAYER_JS)  # Tempo ohne Tonänderung
        self.assertIn('playbackRate', PLAYER_JS)
        for live in ('setzeTempo', 'setzeOriginal', 'setzeKlick', 'setzeLaut'):
            self.assertIn(live, PLAYER_JS)


class NurHell(unittest.TestCase):
    def test_seite_lehnt_erzwungenen_dunkelmodus_ab(self):
        html = baue_seite(fixtures())
        self.assertIn('<meta name="color-scheme" content="only light">', html)
        self.assertIn('color-scheme: only light', html)
