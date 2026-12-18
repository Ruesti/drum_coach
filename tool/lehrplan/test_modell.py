import unittest

from modell import BEREICHE, STUFEN, Klick, Uebung

ROCK8 = 'HH: R8 R8 R8 R8 R8 R8 R8 R8 | R8 R8 R8 R8 R8 R8 R8 R8 | R8 R8 R8 R8 R8 R8 R8 R8 | R8 R8 R8 R8 R8 R8 R8 R8\n' \
        'SN: -4 L4 -4 L4 | -4 L4 -4 L4 | -4 L4 -4 L4 | -4 L4 -4 L4\n' \
        'BD: K4 -4 K4 -4 | K4 -4 K4 -4 | K4 -4 K4 -4 | K4 -4 K4 -4'


def ue(zeile=ROCK8, **kw):
    base = dict(id='groove.1.test', bereich='groove', stufe=1, titel='Test', hinweis='Test.',
                zeilen=(zeile,), tempo_start=70, tempo_ziel=90)
    base.update(kw)
    return Uebung(**base)


class Modell(unittest.TestCase):
    def test_bereiche_und_stufen(self):
        self.assertEqual(list(BEREICHE), ['groove', 'fill', 'fuss', 'koord', 'timing', 'dynamik', 'wege', 'lesen'])
        self.assertEqual(sorted(STUFEN), [1, 2, 3])

    def test_messbar_nur_hh_sn_bd(self):
        u = ue()
        self.assertTrue(u.messbar)
        self.assertEqual(u.fehlende_spuren, [])
        self.assertEqual(u.gate_art, 'gemessen')
        self.assertEqual(u.spuren, {'HH', 'SN', 'BD'})
        self.assertEqual(u.kitlines[0].bars, 4)

    def test_crash_macht_selbsturteil(self):
        u = ue(ROCK8.replace('HH: R8 R8', 'HH: -8 R8', 1) + '\nC1: R8 -8 -4 -2 | -1 | -1 | -1')
        self.assertFalse(u.messbar)
        self.assertEqual(u.fehlende_spuren, ['C1'])
        self.assertEqual(u.gate_art, 'selbsturteil')

    def test_klick_viertel(self):
        self.assertEqual(Klick().schlaege(1), [0, 24, 48, 72])

    def test_klick_zwei_vier(self):
        self.assertEqual(Klick('zwei_vier').schlaege(1), [24, 72])

    def test_klick_eins_und_achtel(self):
        self.assertEqual(Klick('eins').schlaege(2), [0, 96])
        self.assertEqual(len(Klick('achtel').schlaege(1)), 8)

    def test_klick_pause(self):
        s = Klick('viertel', 2, 1).schlaege(4)
        self.assertFalse([t for t in s if 96 <= t < 192])
        self.assertEqual(len(s), 12)

    def test_klick_pause_zu_lang(self):
        with self.assertRaises(ValueError):
            Klick('viertel', 3, 2).schlaege(4)

    def test_klick_unbekannt(self):
        with self.assertRaises(ValueError):
            Klick('halbe').schlaege(4)


if __name__ == '__main__':
    unittest.main()


class Zwischenschlaege(unittest.TestCase):
    def _u(self, zeile):
        from modell import Uebung
        return Uebung('groove.2.x', 'groove', 2, 'T', 'H.', (zeile,), 70, 90)

    def test_rock_beat_hat_keine(self):
        self.assertEqual(self._u(ROCK8).zwischenanteil, 0.0)

    def test_offbeat_hihat_alles_dazwischen(self):
        z = 'HH: -8 R8 -8 R8 -8 R8 -8 R8 | -8 R8 -8 R8 -8 R8 -8 R8 | -8 R8 -8 R8 -8 R8 -8 R8 | -8 R8 -8 R8 -8 R8 -8 R8\n' \
            'SN: -4 L4 -4 L4 | -4 L4 -4 L4 | -4 L4 -4 L4 | -4 L4 -4 L4\nBD: K4 -4 K4 -4 | K4 -4 K4 -4 | K4 -4 K4 -4 | K4 -4 K4 -4'
        self.assertEqual(self._u(z).zwischenanteil, 1.0)

    def test_ohne_becken_kein_wert(self):
        z = 'SN: R4 L4 R4 L4 | R4 L4 R4 L4 | R4 L4 R4 L4 | R4 L4 R4 L4\nBD: K4 K4 K4 K4 | K4 K4 K4 K4 | K4 K4 K4 K4 | K4 K4 K4 K4'
        self.assertIsNone(self._u(z).zwischenanteil)
