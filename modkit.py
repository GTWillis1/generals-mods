"""Shared helpers for building custom Zero Hour generals: read the game's INI files, clone, check, pack."""
import os, re, shutil, struct, subprocess, sys, zlib

GAME = os.path.expanduser('~/GeneralsX/GeneralsZH')
MODKIT = os.path.dirname(os.path.abspath(__file__))

def read_big(path):
    d = open(path, 'rb').read(); n = struct.unpack('>I', d[8:12])[0]; p = 16; files = {}
    for _ in range(n):
        off, size = struct.unpack('>II', d[p:p+8]); e = d.index(b'\0', p + 8)
        files[d[p+8:e].decode('latin-1').lower()] = d[off:off+size]; p = e + 1
    return files

RAW = read_big(os.path.join(GAME, 'INIZH.big'))
def ini(name): return RAW['data\\ini\\' + name.lower()].decode('latin-1').replace('\r\n', '\n')

def blocks(text, kind):
    """Top-level blocks of one kind, keyed by name. EA closes them with an unindented End (or END)."""
    found = {}
    for m in re.finditer(r'^%s[ \t]+(\S+)[^\n]*\n.*?^End[ \t]*(?:;[^\n]*)?$' % kind, text, re.S | re.M | re.I):
        body = m.group(0)
        assert len(re.findall(r'^%s[ \t]+\S' % kind, body, re.M)) == 1, (kind, m.group(1), 'unclosed block')
        found[m.group(1)] = body
    return found

def field(body, name):
    m = re.search(r'^[ \t]*%s[ \t]*=[ \t]*(\S+)' % name, body, re.M); return m and m.group(1)
def put(body, name, value):
    new, n = re.subn(r'^([ \t]*%s[ \t]*=[ \t]*)\S+' % name, lambda m: m.group(1) + str(value), body, count=1, flags=re.M)
    assert n == 1, ('field not found', name); return new
def swap(body, old, new):
    assert body.count(old) == 1, (body.count(old), old); return body.replace(old, new)
def drop_module(body, tag):
    """Remove one 'Behavior = X <tag> ... End' module (modules are indented by two spaces)."""
    new, n = re.subn(r'^  Behavior[ \t]*=[ \t]*\S+[ \t]+%s\b[^\n]*\n.*?^  End[^\n]*\n' % tag, '', body, flags=re.M | re.S)
    assert n == 1, (tag, n); return new
def stats(body, **kw):
    for k, v in kw.items():
        if k == 'Health': body = put(put(body, 'MaxHealth', '%.1f' % v), 'InitialHealth', '%.1f' % v)
        else: body = put(body, k, v)
    return body
def names(items, kind): return {re.match(r'%s[ \t]+(\S+)' % kind, i).group(1) for i in items}

def add_side(text_kind, side_from, side_to, text=None):
    """Teach Eva.ini ('eva') or TechBuildings.ini ('tech') about a new side. Pass text to add to an already changed copy."""
    if text_kind == 'eva':
        out, n = re.subn(r'(^[ \t]*SideSounds[^\n]*\n[ \t]*Side[ \t]*=[ \t]*)%s([ \t]*\n.*?^[ \t]*End[^\n]*\n)' % side_from,
                         lambda m: m.group(0) + '\n' + m.group(1) + side_to + m.group(2), text or ini('Eva.ini'), flags=re.M | re.S)
        assert n > 10, n
    else:
        out, n = re.subn(r'^([ \t]*FactionOCL[ \t]*=[ \t]*Faction:)%s([ \t]+OCL:\S+[^\n]*\n)' % side_from,
                         lambda m: m.group(0) + m.group(1) + side_to + m.group(2), text or ini('Object\\TechBuildings.ini'), flags=re.M)
        assert n >= 1, n
    return out

def control_bars(side_from, side_to, prefix):
    out = []
    for b in blocks(ini('ControlBarScheme.ini'), 'ControlBarScheme').values():
        if not re.search(r'^[ \t]*Side[ \t]+%s[ \t]*$' % side_from, b, re.M): continue
        b = re.sub(r'^(ControlBarScheme[ \t]+)(\S+)', r'\1%s\2' % prefix, b, count=1)
        out.append(re.sub(r'^([ \t]*Side[ \t]+)%s[ \t]*$' % side_from, r'\g<1>' + side_to, b, flags=re.M))
    assert out; return out

def check(objects, sets, buttons, all_objects, all_sets, all_buttons, prefix):
    known_o = set(all_objects) | names(objects, 'Object'); known_b = set(all_buttons) | names(buttons, 'CommandButton')
    known_s = set(all_sets) | names(sets, 'CommandSet')
    for s in sets:
        seen = set()
        for slot, b in re.findall(r'^[ \t]*(\d+)[ \t]*=[ \t]*(\S+)', s, re.M):
            assert b in known_b, ('missing button', b); assert slot not in seen, ('slot used twice', s[:60], slot); seen.add(slot)
    for b in buttons:
        o = field(b, 'Object'); assert not o or o in known_o, ('missing object', o)
    for o in objects:
        for s in re.findall(r'^[ \t]*CommandSet[ \t]*=[ \t=]*(\S+)', o, re.M): assert s in known_s, ('missing set', s)
        pre = re.search(r'^  Prerequisites[^\n]*\n(.*?)^  End', o, re.M | re.S)
        for q in re.findall(r'Object[ \t]*=[ \t]*([^;\n]+)', pre.group(1)) if pre else []:
            for t in q.split(): assert t.startswith(prefix) and t in known_o, ('prerequisite outside faction', o[:50], t)

def read_png(path):
    """Decode a plain 8-bit RGB or RGBA PNG into (width, height, rows of RGB bytes)."""
    d = open(path, 'rb').read(); p = 8; data = b''
    while p < len(d):
        n, kind = struct.unpack('>I4s', d[p:p+8]); body = d[p+8:p+8+n]; p += 12 + n
        if kind == b'IHDR':
            w, h, depth, color, _, _, lace = struct.unpack('>IIBBBBB', body); assert depth == 8 and color in (2, 6) and not lace, path
        elif kind == b'IDAT': data += body
    c = 3 if color == 2 else 4; raw = zlib.decompress(data); last = bytearray(w * c); rows = []
    for y in range(h):
        f = raw[y * (w * c + 1)]; line = bytearray(raw[y * (w * c + 1) + 1:(y + 1) * (w * c + 1)])
        for i in range(w * c if f else 0):
            a = line[i - c] if i >= c else 0; b = last[i]; e = last[i - c] if i >= c else 0
            if f == 4:
                pa, pb, pc = abs(b - e), abs(a - e), abs(a + b - 2 * e); add = a if pa <= pb and pa <= pc else b if pb <= pc else e
            else: add = (a, b, (a + b) // 2)[f - 1]
            line[i] = (line[i] + add) & 255
        rows.append(bytes(line) if c == 3 else bytes(v for i, v in enumerate(line) if i % 4 != 3)); last = line
    return w, h, rows

def portrait(faction, png):
    """Files that give a faction its loading-screen portrait. The cheats app looks for <faction>_Portrait."""
    if not os.path.exists(png): print('no portrait: %s is missing' % png); return {}
    w, h, rows = read_png(png); assert w <= 512 and h <= 512, (w, h)
    pixels = b''.join(b''.join(bytes((r[i+2], r[i+1], r[i], 255)) for i in range(0, w * 3, 3)) + bytes(4 * (512 - w)) for r in reversed(rows))
    tga = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 512, 512, 32, 8) + bytes(512 * 4 * (512 - h)) + pixels
    return {'Art/Textures/%s_Portrait.tga' % faction: tga, 'Data/INI/MappedImages/HandCreated/%s.ini' % faction: '''MappedImage %s_Portrait
  Texture = %s_Portrait.tga
  TextureWidth = 512
  TextureHeight = 512
  Coords = Left:0 Top:0 Right:%d Bottom:%d
  Status = NONE
End''' % (faction, faction, w, h)}

def window(text, name):
    """Start and end of one window's own block."""
    at = text.index('NAME = "%s";' % name); lines = text[:at].split('\n')
    i = max(k for k, l in enumerate(lines) if l.strip() == 'WINDOW'); start = len('\n'.join(lines[:i])) + 1
    depth, end = 0, start
    for line in text[start:].split('\n'):
        end += len(line) + 1
        if line.strip() == 'WINDOW': depth += 1
        elif line.strip() == 'END':
            depth -= 1
            if not depth: return start, end
    raise AssertionError(name)

def move_window(text, name, down, taller=0):
    """Move a window down (up if negative) and make it taller, in the menu's own 800 by 600 units."""
    m = re.search(r'(SCREENRECT = UPPERLEFT: \d+ )(\d+)(,\n[ \t]*BOTTOMRIGHT: \d+ )(\d+)(,\n[^\n]*\n[ \t]*NAME = "%s";)' % re.escape(name), text); assert m, name
    return text[:m.start()] + m.group(1) + str(int(m.group(2)) + down) + m.group(3) + str(int(m.group(4)) + down + taller) + m.group(5) + text[m.end():]

def package(folder, out, files, text):
    """files: {path inside the archive: text or list of blocks}; text: {label: string} for the patch.str overlay."""
    stage = os.path.join(folder, 'stage'); shutil.rmtree(stage, ignore_errors=True)
    files = dict(files); files['Data/patch.str'] = ['%s\n"%s"\nEND' % kv for kv in text.items()]
    for rel, content in files.items():
        path = os.path.join(stage, rel); os.makedirs(os.path.dirname(path), exist_ok=True)
        if isinstance(content, bytes): open(path, 'wb').write(content); continue
        if not isinstance(content, str): content = '\n\n'.join(content)
        open(path, 'w', encoding='latin-1', newline='').write(content.rstrip('\n').replace('\n', '\r\n') + '\r\n')
    if os.path.exists(out): os.remove(out)
    subprocess.run([sys.executable, os.path.join(MODKIT, "bigtool.py"), 'pack', stage, out], check=True)
