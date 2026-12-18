import unittest

from modell import Klick, Uebung
from pruefen import pruefe, uebersicht
from test_modell import ROCK8

DREI = 'SN: L4 L4 L4 L4 | L4 L4 L4 L4 | L4 L4 L4 L4'
HAND2 = 'HH: R4 R4 R4 R4 | R4 R4 R4 R4 | R4 R4 R4 R4 | R4 R4 R4 R4\nSN: R4 -4 -4 -4 | -1 | -1 | -1'


def ue(name='a', bereich='fuss', zeilen=(ROCK8,), **kw):
    base = dict(id=f'{bereich}.1.{name}', bereich=bereich, stufe=1, titel='T', hinweis='H.',
                zeilen=zeilen, tempo_start=70, tempo_ziel=90)
    base.update(kw)
    return Uebung(**base)


def satz(bereich='fuss', n=3):
    return [ue(f'u{i}', bereich, pruefung=(i == 0)) for i in range(n)]


class Pruefen(unittest.TestCase):
    def test_gueltig_leer_ohne_komplett(self):
        self.assertEqual(pruefe([ue()], stufen_komplett=()), [])

    def test_gueltiger_satz(self):
        self.assertEqual(pruefe(satz()), [])

    def test_doppelte_id(self):
        f = pruefe([ue(), ue()], stufen_komplett=())
        self.assertTrue(any('doppelt' in x for x in f), f)

    def test_id_passt_nicht(self):
        f = pruefe([ue(id='fuss.2.a')], stufen_komplett=())
        self.assertTrue(any('fuss.2.a' in x and 'ID' in x for x in f), f)

    def test_unbekannter_bereich(self):
        f = pruefe([ue(bereich='solo', id='solo.1.a')], stufen_komplett=())
        self.assertTrue(any('Bereich' in x for x in f), f)

    def test_zeile_falsche_laenge_mit_ort(self):
        f = pruefe([ue(zeilen=(ROCK8, DREI))], stufen_komplett=())
        self.assertTrue(any('fuss.1.a Zeile 2' in x and '3 Takte' in x for x in f), f)

    def test_acht_takte_erlaubt(self):
        acht = '\n'.join(f'{z.split(":")[0]}:{z.split(":")[1]} |{z.split(":")[1]}' for z in ROCK8.splitlines())
        self.assertEqual([x for x in pruefe([ue(zeilen=(acht,))], stufen_komplett=()) if 'Takte' in x], [])

    def test_zeile_unparsebar_mit_ort(self):
        f = pruefe([ue(zeilen=('SN: X4',))], stufen_komplett=())
        self.assertTrue(any('fuss.1.a Zeile 1' in x for x in f), f)

    def test_handpruefung_mit_ort(self):
        f = pruefe([ue(zeilen=(HAND2,))], stufen_komplett=())
        self.assertTrue(any('fuss.1.a Zeile 1' in x for x in f), f)

    def test_zu_viele_zeilen(self):
        f = pruefe([ue(zeilen=(ROCK8,) * 5)], stufen_komplett=())
        self.assertTrue(any('Zeilen' in x for x in f), f)

    def test_tempo_umgedreht(self):
        f = pruefe([ue(tempo_start=100, tempo_ziel=80)], stufen_komplett=())
        self.assertTrue(any('Tempo' in x for x in f), f)

    def test_tempo_ausserhalb(self):
        f = pruefe([ue(tempo_start=30, tempo_ziel=80)], stufen_komplett=())
        self.assertTrue(any('Tempo' in x for x in f), f)

    def test_klick_ungueltig(self):
        f = pruefe([ue(klick=Klick('viertel', 4, 1))], stufen_komplett=())
        self.assertTrue(any('Klick' in x for x in f), f)

    def test_zwei_pruefuebungen(self):
        s = satz()
        s[1] = ue('u1', pruefung=True)
        self.assertTrue(any('Prüfübung' in x for x in pruefe(s)))

    def test_keine_pruefuebung(self):
        s = [ue(f'u{i}') for i in range(3)]
        self.assertTrue(any('Prüfübung' in x for x in pruefe(s)))

    def test_zu_wenige_uebungen(self):
        self.assertTrue(any('3–5' in x for x in pruefe(satz(n=2))))

    def test_zu_viele_uebungen(self):
        self.assertTrue(any('3–5' in x for x in pruefe(satz(n=6))))

    def test_app_id_doppelt(self):
        f = pruefe([ue('a', app_id='x'), ue('b', app_id='x')], stufen_komplett=())
        self.assertTrue(any('app_id' in x for x in f), f)

    def test_groove_pflicht_ids(self):
        f = pruefe(satz('groove'))
        self.assertTrue(any('groove.1.einstieg' in x for x in f), f)
        self.assertTrue(any('groove.1.rock8' in x for x in f), f)

    def test_uebersicht(self):
        t = uebersicht(satz())
        self.assertIn('Füße', t)
        self.assertIn('3', t)


if __name__ == '__main__':
    unittest.main()


class AlleStufen(unittest.TestCase):
    def test_stufe2_wird_standardmaessig_geprueft(self):
        s = [ue(f'u{i}', id=f'fuss.2.u{i}', stufe=2) for i in range(2)]
        self.assertTrue(any('Stufe 2' in x for x in pruefe(s)))


class GrooveZwischen(unittest.TestCase):
    def test_groove_stufe2_ohne_zwischenschlaege_ist_fehler(self):
        us = [ue(f'u{i}', bereich='groove', id=f'groove.2.u{i}', stufe=2, pruefung=(i == 0)) for i in range(3)]
        f = pruefe(us, stufen_komplett=())
        self.assertTrue(any('Zwischenschläge' in x and 'groove.2.u0' in x for x in f), f)
