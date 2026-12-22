"""Combine existing W3D models: graft scaled turrets from one tank onto another tank's hull."""
import glob, math, os, struct, zlib
from modkit import read_big, GAME

FILES = {}
for folder in (os.path.join(os.path.dirname(GAME), 'Generals'), GAME):
    for n in ('W3D.big', 'W3DZH.big'):
        p = os.path.join(folder, n)
        if os.path.exists(p): FILES.update({k.split('\\')[-1]: v for k, v in read_big(p).items()})

def parse(d, a=0, e=None):
    out, e = [], len(d) if e is None else e
    while a < e:
        t, s = struct.unpack('<II', d[a:a+8]); n = s & 0x7fffffff; assert a + 8 + n <= e
        out.append([t, s >> 31, d[a+8:a+8+n]]); a += 8 + n
    return out
def join(cs): return b''.join(struct.pack('<II', t, len(b) | f << 31) + b for t, f, b in cs)
z = lambda b: b.split(b'\0')[0].decode('latin-1')
def fixed(s, n): b = s.encode('latin-1'); assert len(b) < n, s; return b.ljust(n, b'\0')
def floats(b, f): return struct.pack('<%df' % (len(b) // 4), *[f(x) for x in struct.unpack('<%df' % (len(b) // 4), b)])

class Model:
    def __init__(self, name):
        self.meshes, self.pivots, self.subs = {}, [], []
        self.top = parse(FILES[name.lower() + '.w3d'])
        for t, f, b in self.top:
            if t == 0:
                cs = parse(b); h = next(c[2] for c in cs if c[0] == 0x1f); self.meshes[z(h[8:24])] = cs
            elif t == 0x100:
                for t2, _, b2 in parse(b):
                    if t2 == 0x101: self.hhead = b2
                    elif t2 == 0x102: self.pivots = [b2[i:i+60] for i in range(0, len(b2), 60)]
                    else: assert t2 == 0x103, 'hierarchy chunk %x' % t2   # exporter-only pivot fixups, unused by the game
            elif t == 0x700:
                for t2, _, b2 in parse(b):
                    if t2 == 0x701: self.lhead = b2
                    elif t2 == 0x702:
                        for t3, _, b3 in parse(b2):
                            if t3 == 0x703: self.ahead = b3
                            else: assert t3 == 0x704; self.subs.append((struct.unpack('<I', b3[:4])[0], z(b3[4:36]).split('.')[-1]))
                    else: raise ValueError('hlod chunk %x' % t2)
            else: raise ValueError('chunk %x' % t)
    def index(self, bone): return next(i for i, p in enumerate(self.pivots) if z(p[:16]).upper() == bone.upper())

def scale_mesh(cs, k):
    out, mul = [], lambda x: x * k
    for t, f, b in cs:
        if t == 0x1f: b = b[:76] + floats(b[76:116], mul)                  # box corners, sphere centre and radius
        elif t == 0x02: b = floats(b, mul)                                 # vertices
        elif t == 0x20: b = b''.join(b[i:i+28] + floats(b[i+28:i+32], mul) for i in range(0, len(b), 32))  # plane distance
        elif t == 0x90: b = join([[t2, f2, b''.join(floats(b2[i:i+24], mul) + b2[i+24:i+32] for i in range(0, len(b2), 32)) if t2 == 0x93 else b2] for t2, f2, b2 in parse(b)])
        else: assert t in (0x03, 0x0c, 0x0e, 0x22, 0x28, 0x29, 0x2a, 0x30, 0x38, 0x0d, 0x23), 'mesh chunk %x' % t
        out.append([t, f, b])
    assert [len(c[2]) for c in out] == [len(c[2]) for c in cs], 'scaling changed a chunk size'
    return out

def graft(model, donor, bone, scale, mount, rename):
    """Copy a donor bone, all its children and their meshes under the model's chassis bone."""
    take, new = [donor.index(bone)], {}
    for i, p in enumerate(donor.pivots):
        if struct.unpack('<I', p[16:20])[0] in take and i not in take: take.append(i)
    for i in take:
        p = donor.pivots[i]; name = rename.get(z(p[:16]).upper(), z(p[:16])); top = i == take[0]
        assert name.upper() not in [z(q[:16]).upper() for q in model.pivots], name
        parent = model.index('CHASSIS') if top else new[struct.unpack('<I', p[16:20])[0]]
        pos = struct.pack('<3f', *mount) if top else floats(p[20:32], lambda x: x * scale)
        new[i] = len(model.pivots); model.pivots.append(fixed(name, 16) + struct.pack('<I', parent) + pos + p[32:])
    for i, mesh in donor.subs:
        if i in new:
            name = z(model.pivots[new[i]][:16]); cs = scale_mesh(donor.meshes[mesh], scale)
            for c in cs:
                if c[0] == 0x1f: c[2] = c[2][:8] + fixed(name, 16) + c[2][24:]
            model.meshes[name] = cs; model.subs.append((new[i], name))

def write(model, name):
    out = []
    head = model.hhead
    out.append([0x100, 1, join([[0x101, 0, head[:4] + fixed(name, 16) + struct.pack('<I', len(model.pivots)) + head[24:]], [0x102, 0, b''.join(model.pivots)]])])
    for cs in model.meshes.values():
        out.append([0, 1, join([[t, f, b[:24] + fixed(name, 16) + b[40:] if t == 0x1f else b] for t, f, b in cs])])
    array = [[0x703, 0, struct.pack('<I', len(model.subs)) + model.ahead[4:]]] + [[0x704, 0, struct.pack('<I', i) + fixed(name + '.' + n, 32)] for i, n in model.subs]
    out.append([0x700, 1, join([[0x701, 0, model.lhead[:8] + fixed(name, 16) + fixed(name, 16)], [0x702, 1, join(array)]])])
    data = join(out); FILES[name.lower() + '.w3d'] = data; Model(name); return data

def render(name, hidden, path, size=(420, 300), yaw=-35, pitch=28, zoom=9.0):
    """Shaded picture coloured by part, for checking that things fit together."""
    m = Model(name); W, H = size; world = []
    def mat(q): x, y, zz, w = q; return ((1-2*(y*y+zz*zz), 2*(x*y-zz*w), 2*(x*zz+y*w)), (2*(x*y+zz*w), 1-2*(x*x+zz*zz), 2*(y*zz-x*w)), (2*(x*zz-y*w), 2*(y*zz+x*w), 1-2*(x*x+y*y)))
    mv = lambda M, v: tuple(sum(M[r][c]*v[c] for c in range(3)) for r in range(3))
    gone = set()
    for i, p in enumerate(m.pivots):
        par = struct.unpack('<I', p[16:20])[0]; T = struct.unpack('<3f', p[20:32]); R = mat(struct.unpack('<4f', p[44:60]))
        if z(p[:16]).upper() in hidden or par in gone or 'FX' in z(p[:16]).upper(): gone.add(i)
        if par < 9999:
            PR, PT = world[par]; o = mv(PR, T); T = tuple(o[k]+PT[k] for k in range(3)); R = tuple(tuple(sum(PR[r][k]*R[k][c] for k in range(3)) for c in range(3)) for r in range(3))
        world.append((R, T))
    img = [[(214, 206, 190)]*W for _ in range(H)]; zb = [[-1e9]*W for _ in range(H)]
    cy, sy, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    def view(v): x, y, h = v; a, b = x*cy-y*sy, x*sy+y*cy; return a, h*cp+b*sp, -b*cp+h*sp   # right, up, toward viewer
    for i, mesh in m.subs:
        if i in gone: continue
        cs = {t: b for t, f, b in m.meshes[mesh]}; R, T = world[i]; vb = cs[2]
        V = [view(tuple(a+b for a, b in zip(mv(R, struct.unpack('<3f', vb[k:k+12])), T))) for k in range(0, len(vb), 12)]
        base = (60, 150, 60) if 'HOUSE' in mesh.upper() else (120, 110, 90) if mesh.upper() in ('CHASSIS', 'TURRET01', 'BARREL01') else (165, 105, 60)
        for k in range(0, len(cs[0x20]), 32):
            a, b, c = (V[q] for q in struct.unpack('<3I', cs[0x20][k:k+12]))
            u, w = [b[j]-a[j] for j in range(3)], [c[j]-a[j] for j in range(3)]
            n = (u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0]); L = math.sqrt(sum(q*q for q in n)) or 1
            lit = .35+.65*max(0, abs((n[0]*-.4+n[1]*.7+n[2]*.6)/L)); col = tuple(min(255, int(q*lit*1.3)) for q in base)
            P = [(W/2+q[0]*zoom, H*.62-q[1]*zoom, q[2]) for q in (a, b, c)]; (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = P
            D = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(D) < 1e-6: continue
            for y in range(max(0, int(min(y0, y1, y2))), min(H, int(max(y0, y1, y2))+2)):
                for x in range(max(0, int(min(x0, x1, x2))), min(W, int(max(x0, x1, x2))+2)):
                    l0 = ((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/D; l1 = ((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/D; l2 = 1-l0-l1
                    if min(l0, l1, l2) >= -1e-3:
                        d = l0*z0+l1*z1+l2*z2
                        if d > zb[y][x]: zb[y][x] = d; img[y][x] = col
    return img
def png(rows, path):
    H, W = len(rows), len(rows[0]); raw = b''.join(b'\0' + bytes(c for px in r for c in px) for r in rows)
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))
