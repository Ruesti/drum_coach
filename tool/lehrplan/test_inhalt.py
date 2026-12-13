import unittest

from inhalt import ALLE
from modell import BEREICHE
from pruefen import pruefe


class Inhalt(unittest.TestCase):
    def test_bereiche_stufe1(self):
        for b in BEREICHE:
            with self.subTest(bereich=b):
                us = [u for u in ALLE if u.bereich == b and u.stufe == 1]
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
