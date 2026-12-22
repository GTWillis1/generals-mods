"""Shared helpers for building custom Zero Hour generals: read the game's INI files, clone, check, pack."""
import os, re, shutil, struct, subprocess, sys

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

def add_side(text_kind, side_from, side_to):
    if text_kind == 'eva':
        out, n = re.subn(r'(^[ \t]*SideSounds[^\n]*\n[ \t]*Side[ \t]*=[ \t]*)%s([ \t]*\n.*?^[ \t]*End[^\n]*\n)' % side_from,
                         lambda m: m.group(0) + '\n' + m.group(1) + side_to + m.group(2), ini('Eva.ini'), flags=re.M | re.S)
        assert n > 10, n
    else:
        out, n = re.subn(r'^([ \t]*FactionOCL[ \t]*=[ \t]*Faction:)%s([ \t]+OCL:\S+[^\n]*\n)' % side_from,
                         lambda m: m.group(0) + m.group(1) + side_to + m.group(2), ini('Object\\TechBuildings.ini'), flags=re.M)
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
