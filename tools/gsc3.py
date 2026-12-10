"""Worms 1 (DOS) GSC3 decompressor – rebuilt from WRMS.EXE (LE obj1 0x1614B, 0x160A9, 0x160ED, checksum 0x16122)."""
import struct, sys
def unpack(d):
    assert d[:4] == b'GSC3', 'no GSC3'
    chk, size = struct.unpack_from('<II', d, 4)
    p, out = 12, bytearray()
    while len(out) < size:
        b = d[p]; p += 1
        back, v = b >> 7, b & 0x1F
        for _ in range((b >> 5) & 3): v = (v << 8) | d[p]; p += 1
        n = v + 1
        if back:
            b = d[p]; p += 1; o = b & 0x3F
            for _ in range((b >> 6) & 3): o = (o << 8) | d[p]; p += 1
            s = len(out) - (o + 1)
            for i in range(n): out.append(out[s + i])
        else:
            out += d[p:p + n]; p += n
    out = bytes(out[:size])
    h = 0
    for c in out: h = (((h << 1) | (h >> 31)) & 0xFFFFFFFF) ^ c
    return out, h == chk
if __name__ == '__main__':
    for f in sys.argv[1:]:
        try:
            o, ok = unpack(open(f, 'rb').read()); print(f, len(o), 'checksum ok' if ok else 'CHECKSUM FAIL')
        except AssertionError: print(f, 'not GSC3')
