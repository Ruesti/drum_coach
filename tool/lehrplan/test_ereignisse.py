import unittest

from ereignisse import Ereignis, ereignisse
from sheetlang import parse_kit_line

ROCK8 = 'HH: R8 R8 R8 R8 R8 R8 R8 R8\nSN: -4 L4 -4 L4\nBD: K4 -4 K4 -4'


def ticks(evs, spur):
    return [e.tick for e in evs if e.spur == spur]


class Ereignisse(unittest.TestCase):
    def test_events_rock8(self):
        evs = ereignisse(parse_kit_line(ROCK8, repeat=False))
        self.assertEqual(len(evs), 12)
        self.assertEqual(ticks(evs, 'HH'), list(range(0, 96, 12)))
        self.assertEqual(ticks(evs, 'SN'), [24, 72])
        self.assertEqual(ticks(evs, 'BD'), [0, 48])
        self.assertEqual(evs, sorted(evs, key=lambda e: (e.tick, e.spur)))

    def test_events_triole(self):
        evs = ereignisse(parse_kit_line('SN: 3(R8 L8 R8) -4 -2', repeat=False))
        self.assertEqual(ticks(evs, 'SN'), [0, 8, 16])

    def test_events_flags(self):
        evs = ereignisse(parse_kit_line('SN: R4> L4g R4f -4', repeat=False))
        self.assertEqual(len(evs), 3)
        self.assertEqual([(e.akzent, e.ghost, e.vorschlaege) for e in evs],
                         [(True, False, 0), (False, True, 0), (False, False, 1)])

    def test_fussseite(self):
        evs = ereignisse(parse_kit_line('BD: K8r K8l -4 -2', repeat=False))
        self.assertEqual([e.seite for e in evs], ['R', 'L'])
        self.assertIsInstance(evs[0], Ereignis)


if __name__ == '__main__':
    unittest.main()
