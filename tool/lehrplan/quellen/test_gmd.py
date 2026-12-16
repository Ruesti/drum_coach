import unittest

from quellen import gmd
from quellen.gmd import Schlag, TAKT


class Runden(unittest.TestCase):
    def test_leicht_frueh_wird_16tel(self):
        s, f = gmd.quantisiere([(0.0, 'SN', 80), (0.24, 'SN', 80), (0.49, 'SN', 80), (0.76, 'SN', 80)])
        self.assertEqual([x.tick for x in s], [0, 6, 12, 18])
        self.assertLess(f, 0.02)

    def test_triolen_erkannt(self):
        s, _ = gmd.quantisiere([(1.0, 'SN', 80), (1.34, 'SN', 80), (1.66, 'SN', 80)])
        self.assertEqual([x.tick for x in s], [24, 32, 40])

    def test_versatz_gefunden(self):
        n = [(b / 4 + 0.1, 'SN', 80) for b in range(8)]
        self.assertAlmostEqual(gmd.bester_versatz(n) % 0.25, 0.1, delta=0.03)


class Haende(unittest.TestCase):
    def test_hihat_und_snare_ueber_kreuz(self):
        h = {x.spur: x.hand for x in gmd.haende([Schlag(0, 'HH', 80), Schlag(0, 'SN', 80), Schlag(0, 'BD', 80)])}
        self.assertEqual(h, {'HH': 'R', 'SN': 'L', 'BD': 'K'})

    def test_fill_wechselschlag(self):
        h = [x.hand for x in gmd.haende([Schlag(t, 'SN', 80) for t in (0, 6, 12, 18)])]
        self.assertEqual(h, ['R', 'L', 'R', 'L'])

    def test_snare_neben_hihat_links(self):
        h = [x.hand for x in gmd.haende([Schlag(0, 'HH', 80), Schlag(12, 'HH', 80), Schlag(6, 'SN', 40)])
             if x.spur == 'SN']
        self.assertEqual(h, ['L'])


class Zeilen(unittest.TestCase):
    def test_fill_landet_auf_der_eins(self):
        fill = gmd.haende([Schlag(t, 'SN', 90) for t in (0, 6, 12, 18, 24, 30, 36, 42)]
                          + [Schlag(48, 'C1', 120), Schlag(48, 'BD', 120)])
        z = gmd.fill_zeile(fill)
        from sheetlang import check_hands, parse_kit_line
        kl = parse_kit_line(z, repeat=True)
        check_hands(kl)
        self.assertEqual(kl.bars, 4)
        sn = next(t for t in kl.tracks if t.key == 'SN')
        self.assertIn('R16 L16 R16 L16', z.split('\n')[[l.split(':')[0] for l in z.split('\n')].index('SN')])
        self.assertTrue(sn)

    def test_beat_phrase_acht_takte(self):
        s = []
        for takt in range(12):
            b = takt * TAKT
            s += [Schlag(b + t, 'HH', 80, 'R') for t in range(0, TAKT, 12)]
            s += [Schlag(b, 'BD', 90, 'K'), Schlag(b + 30, 'BD', 90, 'K'), Schlag(b + 24, 'SN', 90, 'L'),
                  Schlag(b + 72, 'SN', 90, 'L')]
        p = gmd.phrase_aus_beat(sorted(s))
        self.assertIsNotNone(p)
        z = gmd.zeile(sorted(s), p, gmd.PHRASE)
        from sheetlang import parse_kit_line
        self.assertEqual(parse_kit_line(z, repeat=True).bars, 8)

    def test_ghost_relativ(self):
        s = [Schlag(t, 'SN', 100, 'L') for t in (24, 72)] + [Schlag(36, 'SN', 30, 'L')]
        z = gmd.zeile(s, 0, 4)
        self.assertIn('L8 L8g', z)


class Sauberkeit(unittest.TestCase):
    def test_kein_rasterspringen(self):
        # gerade 16tel, eine Note leicht triolisch verrutscht: bleibt im 16tel-Raster
        n = [(b / 4, 'HH', 80) for b in range(16)] + [(1.30, 'SN', 80)]
        s, _ = gmd.quantisiere(n)
        self.assertTrue(all(x.tick % 6 == 0 for x in s))

    def test_zu_viele_ausreisser(self):
        n = [(b / 4 + (0.12 if b % 3 == 0 else 0), 'SN', 80) for b in range(30)]
        self.assertEqual(gmd.quantisiere(n)[1], float('inf'))

    def test_leise_kick_wird_ghost(self):
        s = [Schlag(t, 'BD', 100, 'K') for t in (0, 48)] + [Schlag(42, 'BD', 40, 'K')]
        self.assertIn('K16g', gmd.zeile(s, 0, 4))
