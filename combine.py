#!/usr/bin/env python3
"""Merges any set of mods into one archive, so they can be played together.

The game loads whole files, so two mods that each ship their own copy of the same file would overwrite each other.
This puts every mod's changes into one shared copy.

Usage: combine.py OUT.big MOD [MOD...]     merge mods (folder names); builds any that are missing or out of date
       combine.py --missions [MOD ...]     put these missions in the game's Maps folder and take out the others from here
       combine.py --readme                 rewrite the feature list in README.md from the mod.json files
"""
import json, os, shutil, subprocess, sys
from modkit import MODKIT, GAME, add_side, read_big

EVA, TECH, TEXT = 'data\\ini\\eva.ini', 'data\\ini\\object\\techbuildings.ini', 'data\\patch.str'

def info(mod): return json.load(open(os.path.join(MODKIT, mod, 'mod.json'), encoding='utf-8'))
def mods():
    found = [m for m in os.listdir(MODKIT) if os.path.exists(os.path.join(MODKIT, m, 'mod.json'))]
    return sorted(found, key=lambda m: info(m).get('order', 99))

def archive(mod):
    """The mod's own .big, rebuilt first if anything it is made from is newer."""
    folder = os.path.join(MODKIT, mod); big = os.path.join(folder, '!%s.big' % mod)
    parts = [os.path.join(d, f) for d, _, fs in os.walk(folder) if 'stage' not in d.split(os.sep) and '__pycache__' not in d for f in fs if f.endswith(('.py', '.png'))]
    parts += [os.path.join(MODKIT, f) for f in ('modkit.py', 'mapkit.py', 'missionkit.py', 'w3dkit.py', 'bigtool.py')] + [os.path.join(GAME, 'INIZH.big')]
    parts += [os.path.join(MODKIT, m, 'build.py') for m in info(mod).get('requires', [])]
    if not os.path.exists(big) or any(os.path.getmtime(p) > os.path.getmtime(big) for p in parts):
        r = subprocess.run([sys.executable, os.path.join(folder, 'build.py')], capture_output=True, text=True)
        if r.returncode: raise SystemExit('Could not build %s:\n%s' % (mod, r.stderr.strip()[-600:]))
    return read_big(big)

def combine(chosen):
    files, owner, texts, eva, tech = {}, {}, [], None, None
    for mod in sorted(chosen, key=mods().index):     # a mod that builds on another one comes after it and replaces its version
        about = info(mod); side = about.get('side')
        for path, data in archive(mod).items():
            if path == TEXT: texts.append(data.strip())
            elif side and path == EVA: eva = add_side('eva', about['base'], side, eva)
            elif side and path == TECH: tech = add_side('tech', about['base'], side, tech)
            elif path in files and files[path] != data and owner[path] not in about.get('requires', []): raise SystemExit("%s and %s can't be used together: both change %s" % (owner[path], mod, path))
            else: files[path] = data; owner[path] = mod
    for path, text in ((EVA, eva), (TECH, tech)):
        if text: files[path] = (text.rstrip('\n').replace('\n', '\r\n') + '\r\n').encode('latin-1')
    files[TEXT] = b'\r\n\r\n'.join(t for t in texts if t) + b'\r\n'
    return files

def write_big(path, files):
    import struct
    names = sorted(files); head = 16 + sum(9 + len(n) for n in names); index, body, at = b'', b'', head
    for n in names: index += struct.pack('>II', at, len(files[n])) + n.encode('latin-1') + b'\0'; at += len(files[n])
    body = b''.join(files[n] for n in names)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True); tmp = path + '.part'
    open(tmp, 'wb').write(b'BIGF' + struct.pack('<I', at) + struct.pack('>II', len(names), head) + index + body); os.replace(tmp, path)

MAPS, MARK = os.path.expanduser('~/Library/Application Support/GeneralsX/GeneralsZH/Maps'), 'made-by-generals-mods.txt'
def missions(chosen):
    """A mission needs its general loaded, so it is only in the game's list while it is ticked. Folders without our mark are never touched."""
    for mod in mods():
        about = info(mod)
        if about['kind'] not in ('mission', 'campaign'): continue
        for name in about['maps'] if 'maps' in about else [about['map']]:
            there = os.path.join(MAPS, name); ours = os.path.exists(os.path.join(there, MARK))
            if os.path.exists(there) and not ours:
                if mod in chosen: raise SystemExit('There is already a map called "%s" in %s, and it is not from this launcher.' % (name, MAPS))
            elif mod in chosen:
                os.makedirs(there, exist_ok=True)     # marked first, so a build that stops halfway can still be redone or removed
                open(os.path.join(there, MARK), 'w').write('The mod launcher made this folder and removes it when the mission is unticked.\n')
            elif ours: shutil.rmtree(there)
        if mod in chosen:
            r = subprocess.run([sys.executable, os.path.join(MODKIT, mod, 'build.py')] + ['--maps'] * (about['kind'] == 'campaign') + [MAPS], capture_output=True, text=True)
            if r.returncode: raise SystemExit('Could not build %s:\n%s' % (mod, r.stderr.strip()[-600:]))

def readme():
    out = []
    for m in mods():
        a = info(m); out.append('### %s\n\n%s.' % (a['name'], a['summary']))
        out += ['**%s**\n\n%s' % (title, '\n'.join('- ' + i for i in items)) for title, items in a['features']]
        out.append('Folder: [`%s`](%s)' % (m, m))
    p = os.path.join(MODKIT, 'README.md'); s = open(p, encoding='utf-8').read(); a, b = '<!-- mods: written by combine.py --readme -->\n', '<!-- /mods -->'
    i, j = s.index(a) + len(a), s.index(b); open(p, 'w', encoding='utf-8').write(s[:i] + '\n' + '\n\n'.join(out) + '\n\n' + s[j:])

if __name__ == '__main__':
    if sys.argv[1:] == ['--readme']: readme()
    elif sys.argv[1:2] == ['--missions']: missions(sys.argv[2:])
    elif len(sys.argv) < 3: raise SystemExit(__doc__)
    else: write_big(sys.argv[1], combine(sys.argv[2:])); print('combined %s -> %s' % (', '.join(sys.argv[2:]), sys.argv[1]))
