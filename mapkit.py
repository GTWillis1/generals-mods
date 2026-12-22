"""Read and write Zero Hour .map files: players, teams, scripts, objects, waypoints and trigger areas."""
import struct

def refpack(d):
    """Undo EA's RefPack compression (maps start with 'EAR\\0' and the real size)."""
    if d[:4] != b'EAR\0': return d
    size = struct.unpack('<I', d[4:8])[0]; p = 8; kind = d[p] << 8 | d[p+1]; p += 2
    wide = 4 if kind & 0x8000 else 3
    if kind & 0x100: p += wide
    p += wide; out = bytearray()
    while True:
        a = d[p]; p += 1; stop = False
        if a < 0x80: b = d[p]; p += 1; lit = a & 3; n = ((a & 0x1c) >> 2) + 3; back = ((a & 0x60) << 3) + b + 1
        elif a < 0xc0: b, c = d[p:p+2]; p += 2; lit = b >> 6; n = (a & 0x3f) + 4; back = ((b & 0x3f) << 8) + c + 1
        elif a < 0xe0: b, c, e = d[p:p+3]; p += 3; lit = a & 3; n = ((a & 0x0c) << 6) + e + 5; back = ((a & 0x10) << 12) + (b << 8) + c + 1
        elif a < 0xfc: lit = ((a & 0x1f) << 2) + 4; n = 0
        else: lit = a & 3; n = 0; stop = True
        out += d[p:p+lit]; p += lit
        if n:
            s = len(out) - back
            if back >= n: out += out[s:s+n]
            else:
                for i in range(n): out.append(out[s+i])
        if stop: break
    assert len(out) == size, (len(out), size); return bytes(out)

BOOL, INT, REAL, ASCII, UNICODE = range(5)

class Reader:
    def __init__(s, d, names): s.d, s.p, s.names = d, 0, names
    def get(s, f): v = struct.unpack_from('<' + f, s.d, s.p); s.p += struct.calcsize('<' + f); return v[0] if len(v) == 1 else v
    def text(s): n = s.get('H'); v = s.d[s.p:s.p+n].decode('latin-1'); s.p += n; return v
    def dict(s):
        out = {}
        for _ in range(s.get('H')):
            k = s.get('I'); t = k & 255; k = s.names[k >> 8]
            if t == BOOL: v = bool(s.get('B'))
            elif t == INT: v = s.get('i')
            elif t == REAL: v = s.get('f')
            elif t == ASCII: v = s.text()
            else: n = s.get('H'); v = s.d[s.p:s.p+2*n].decode('utf-16-le'); s.p += 2 * n
            out[k] = (t, v)
        return out
    def chunks(s):
        while s.p < len(s.d):
            i, ver, n = s.get('IHI'); yield s.names[i], ver, s.d[s.p:s.p+n]; s.p += n

class Map:
    """names: the string table. chunks: top-level (name, version, bytes), kept as they are unless replaced."""
    def __init__(s, data):
        d = refpack(data); assert d[:4] == b'CkMp'; n = struct.unpack('<I', d[4:8])[0]; p = 8; s.names = {}
        for _ in range(n): k = d[p]; s.names[struct.unpack_from('<I', d, p+1+k)[0]] = d[p+1:p+1+k].decode('latin-1'); p += 5 + k
        s.ids = {v: k for k, v in s.names.items()}; s.chunks = list(s.read(d[p:]).chunks())
    def read(s, d): return Reader(d, s.names)
    def chunk(s, name): return next(((v, d) for n, v, d in s.chunks if n == name), (0, b''))
    def replace(s, name, ver, data): s.chunks = [(n, ver, data) if n == name else (n, v, d) for n, v, d in s.chunks]
    def id(s, name):
        if name not in s.ids: i = max(s.names) + 1; s.ids[name] = i; s.names[i] = name
        return s.ids[name]
    def pack_chunk(s, name, ver, data): return struct.pack('<IHI', s.id(name), ver, len(data)) + data
    def pack_dict(s, d):
        out = struct.pack('<H', len(d))
        for k, v in d.items():
            t, v = v if isinstance(v, tuple) else ({bool: BOOL, int: INT, float: REAL, str: ASCII}[type(v)], v)
            out += struct.pack('<I', s.id(k) << 8 | t)
            out += struct.pack('<B', v) if t == BOOL else struct.pack('<i', v) if t == INT else struct.pack('<f', v) if t == REAL else text(v) if t == ASCII else struct.pack('<H', len(v)) + v.encode('utf-16-le')
        return out
    def bytes(s):
        body = b''.join(s.pack_chunk(*c) for c in s.chunks)
        return b'CkMp' + struct.pack('<I', len(s.names)) + b''.join(bytes([len(n)]) + n.encode('latin-1') + struct.pack('<I', i) for i, n in s.names.items()) + body

    def objects(s):
        """[name, x, y, z, angle, flags, properties] for everything placed on the map, waypoints and roads included."""
        out = []
        for _, ver, d in s.read(s.chunk('ObjectsList')[1]).chunks():
            r = s.read(d); x, y, z, a = r.get('4f'); f = r.get('i'); out.append([r.text(), x, y, z, a, f, r.dict()])
        return out
    def set_objects(s, objects):
        s.replace('ObjectsList', 3, b''.join(s.pack_chunk('Object', 3, struct.pack('<4fi', x, y, z, a, f) + text(n) + s.pack_dict(p)) for n, x, y, z, a, f, p in objects))
    def sides(s):
        r = s.read(s.chunk('SidesList')[1]); sides = []
        for _ in range(r.get('i')):
            d = r.dict(); build = []
            for _ in range(r.get('i')): build.append((r.text(), r.text(), r.get('4f'), r.get('B'), r.get('i'), r.text(), r.get('i'), r.get('3B')))
            sides.append((d, build))
        teams = [r.dict() for _ in range(r.get('i'))]; return sides, teams, r.d[r.p:]
    def heights(s):
        """(width, height, border, bytes): one byte per 10x10 cell corner."""
        ver, d = s.chunk('HeightMapData'); r = s.read(d); w, h, b = r.get('3i')
        if ver >= 4: k = r.get('i'); r.p += 8 * k
        n = r.get('i'); return w, h, b, d[r.p:r.p+n]

def text(v): v = v.encode('latin-1'); return struct.pack('<H', len(v)) + v
