#!/usr/bin/env python3
"""Builds !CustomMissions.big: adds the Custom Mission button to the Solo Play menu, for copies of the game that don't have it.
GeneralsX already knows what the button does; older copies of the game just never show it.
Usage: python3 build.py [output.big]"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from modkit import GAME, ini, package, read_big

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '!CustomMissions.big')
ROW = 40   # height of one menu row

WINDOWS = read_big(os.path.join(GAME, 'WindowZH.big'))
def layout(name): return WINDOWS['window\\menus\\' + name].decode('latin-1').replace('\r\n', '\n')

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

def reshape(text, name, top=0, bottom=0):
    """Move a window's top and bottom edges down."""
    m = re.search(r'(SCREENRECT = UPPERLEFT: \d+ )(\d+)(,\n[ \t]*BOTTOMRIGHT: \d+ )(\d+)(,\n[^\n]*\n[ \t]*NAME = "%s";)' % re.escape(name), text); assert m, name
    return text[:m.start()] + m.group(1) + str(int(m.group(2)) + top) + m.group(3) + str(int(m.group(4)) + bottom) + m.group(5) + text[m.end():]

# ---- the button, under Skirmish --------------------------------------------------------------------
main = layout('mainmenu.wnd')
a, b = window(main, 'MainMenu.wnd:ButtonSkirmish')
button = main[a:b].replace('MainMenu.wnd:ButtonSkirmish', 'MainMenu.wnd:ButtonCustomMission').replace('GUI:SkirmishLower', 'TOOLTIP:CustomMission').replace('"GUI:Skirmish"', '"GUI:CustomMission"')
button = reshape(button, 'MainMenu.wnd:ButtonCustomMission', ROW, ROW)
main = main[:b] + re.search(r'[ \t]*CHILD\n$', main[:a]).group(0) + button + main[b:]
main = reshape(main, 'MainMenu.wnd:ButtonSingleBack', ROW, ROW)
for name in ('MapBorder', 'EarthMap'): main = reshape(main, 'MainMenu.wnd:' + name, 0, ROW)
assert main.count('ButtonCustomMission') == 1

# ---- it appears and disappears together with the Skirmish button ---------------------------------------
transitions, groups = ini('WindowTransitions.ini'), 0
def add_button(m):
    global groups
    out, n = re.subn(r'^[ \t]*Window[ \t]*\n[ \t]*WinName[ \t]*=[ \t]*MainMenu\.wnd:ButtonSkirmish\b.*?^[ \t]*END[ \t]*\n',
                     lambda w: w.group(0) + w.group(0).replace('ButtonSkirmish', 'ButtonCustomMission'), m.group(0), flags=re.M | re.S)
    groups += n; return out
transitions = re.sub(r'^WindowTransition[ \t]+\S+.*?^END', add_button, transitions, flags=re.M | re.S); assert groups == 11, groups
back = re.search(r'^WindowTransition[ \t]+MainMenuSinglePlayerMenuBackSkirmish\b.*?^END', transitions, re.M | re.S).group(0)
transitions = transitions.rstrip('\n') + '\n\n' + back.replace('MainMenuSinglePlayerMenuBackSkirmish', 'MainMenuSinglePlayerMenuBackCustomMission', 1) + '\n'

# ---- the mission list ------------------------------------------------------------------------------
# GeneralsX lists the missions in your own Maps folder, so the old choice between two map folders goes away
pick = layout('mapselectmenu.wnd').replace('GUI:SelectAMap', 'GUI:CustomMission')
for name in ('RadioButtonSystemMaps', 'RadioButtonUserMaps', 'ButtonSinglePlayer', 'ButtonMultiplayer'):
    a, b = window(pick, 'MapSelectMenu.wnd:' + name); part, n = re.subn(r'(STATUS = )(?!HIDDEN)(\S+;)', r'\1HIDDEN+\2', pick[a:b], count=1)
    pick = pick[:a] + part + pick[b:]; assert 'HIDDEN' in part

package(HERE, OUT, {'Window/Menus/MainMenu.wnd': main, 'Window/Menus/MapSelectMenu.wnd': pick, 'Data/INI/WindowTransitions.ini': transitions},
        {'GUI:CustomMission': 'CUSTOM MISSION', 'TOOLTIP:CustomMission': 'Play missions from your Maps folder'})
