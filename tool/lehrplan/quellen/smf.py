"""Minimaler SMF-Leser: liefert (tpq, [(tick, note, velocity)]) für Note-On aller Spuren."""
import struct
def _vlq(b, i):
    v = 0
    while True:
        c = b[i]; i += 1; v = (v << 7) | (c & 0x7f)
        if not c & 0x80: return v, i
def lies(pfad):
    b = open(pfad, 'rb').read()
    assert b[:4] == b'MThd'
    _, ntr, tpq = struct.unpack('>HHH', b[8:14])
    i = 14; noten = []; tempo = None
    for _ in range(ntr):
        assert b[i:i+4] == b'MTrk'; n = struct.unpack('>I', b[i+4:i+8])[0]; j = i + 8; ende = j + n; t = 0; st = 0
        while j < ende:
            d, j = _vlq(b, j); t += d; c = b[j]
            if c == 0xff:
                typ = b[j+1]; l, k = _vlq(b, j+2)
                if typ == 0x51 and tempo is None: tempo = int.from_bytes(b[k:k+3], 'big')
                j = k + l; continue
            if c in (0xf0, 0xf7):
                l, k = _vlq(b, j+1); j = k + l; continue
            if c & 0x80: st = c; j += 1
            hi = st & 0xf0; nd = 1 if hi in (0xc0, 0xd0) else 2
            if hi == 0x90 and b[j+1] > 0: noten.append((t, b[j], b[j+1]))
            j += nd
        i = ende
    return tpq, tempo, sorted(noten)
