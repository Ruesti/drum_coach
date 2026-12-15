import unittest

from inhalt import ALLE
from modell import BEREICHE
from pruefen import pruefe


class Inhalt(unittest.TestCase):
    def test_bereiche_alle_stufen(self):
        for b in BEREICHE:
          for st in (1, 2, 3):
            with self.subTest(bereich=b, stufe=st):
                us = [u for u in ALLE if u.bereich == b and u.stufe == st]
                self.assertTrue(3 <= len(us) <= 5, f'{b}: {len(us)} Übungen')
                self.assertEqual(pruefe(us if b != 'groove' else [u for u in ALLE if u.bereich == 'groove']), [])

    def test_gesamt_fehlerfrei(self):
        self.assertEqual(pruefe(ALLE), [])

    def test_titel_englisch_hinweis_satz(self):
        for u in ALLE:
            with self.subTest(id=u.id):
                self.assertTrue(u.titel.isascii(), u.titel)
                self.assertTrue(u.hinweis.endswith('.'), u.hinweis)


if __name__ == '__main__':
    unittest.main()


class Hinweise(unittest.TestCase):
    def _u(self, id_):
        return next(u for u in ALLE if u.id == id_)

    def test_takt4_ausnahmen_genannt(self):
        for id_ in ('koord.1.offbeat_kick', 'koord.1.viertel_achtel'):
            self.assertIn('Takt 4', self._u(id_).hinweis, id_)

    def test_grooves_ab_stufe2_mit_zwischenschlaegen(self):
        for u in ALLE:
            if u.bereich == 'groove' and u.stufe >= 2:
                self.assertGreaterEqual(u.zwischenanteil, 0.25, u.id)

    def test_stand_tom_mit_rechts(self):
        from sheetlang import parse_kit_line
        for id_ in ('wege.1.viertel_runde', 'fill.1.toms'):
            for z in self._u(id_).zeilen:
                f1 = next(t for t in parse_kit_line(z).tracks if t.key == 'F1')
                tick, links = 0, []
                for n in f1.notes:
                    if n.hand == 'L' and not (id_ == 'wege.1.viertel_runde' and tick >= 3 * 96):
                        links.append(tick)  # Takt 4 der Runde: Achtel-Paare, beide Hände auf F1
                    tick += n.ticks()
                self.assertFalse(links, id_)
