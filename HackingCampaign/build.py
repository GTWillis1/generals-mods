#!/usr/bin/env python3
"""Builds the Hacking General campaign: five missions in a row, with their own button in the Solo Play menu.
The land comes from maps in your own copy of the game, so the missions are made on your Mac and nothing of the game's is stored here.
Usage: python3 build.py [output.big]           the campaign: menu button, mission order and all five missions
       python3 build.py --maps FOLDER [NAME]   only the missions, each as a map folder, to play from Custom Mission"""
import importlib.util, os, re, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import combine
from modkit import MODKIT, move_window, package, window

def mission(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(os.path.dirname(path)) + '_' + os.path.basename(path)[:-3], path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module.M
OWN = ['phishing_trip', 'botnet', 'blackout', 'kernel_panic']
own = lambda name: mission(os.path.join(HERE, name + '.py'))

if sys.argv[1:2] == ['--maps']:
    for M in map(own, sys.argv[3:] or OWN): M.build(sys.argv[2])
    raise SystemExit
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '!HackingCampaign.big')

# ---- the missions, in order, with what the loading screen says ---------------------------------------
ORDER = [
    (own('phishing_trip'), 'Prince Kassad, the Desert', ['Get into the mailboxes around town', 'Collect four of the five passwords', 'Capture the palace']),
    (mission(os.path.join(MODKIT, 'ZeroDay', 'build.py')), 'Cyber Command, East Coast', ['Break into the outpost', 'Take down the firewall', 'Capture the Particle Cannon']),
    (own('botnet'), 'The Private Network', ['Capture all six factories', 'Keep what they build', 'Take over the server']),
    (own('blackout'), 'The Uplink, after dark', ['Dig in for as long as you like', 'Send five transmissions, one at a time', 'Keep the uplink standing']),
    (own('kernel_panic'), 'The Last Network', ['Capture all three superweapons', 'Crack the Kernel', 'Log The Administrator off'])]
files, text, campaign = {}, {'CAMPAIGN:HackingGeneral': 'The Hacking General', 'GUI:HackingGeneralCaps': 'HACKING GENERAL', 'TOOLTIP:HackingGeneralCampaign': 'Five missions with Zero Day and the China Hacking General', 'HACKCAMP:Objectives': 'Objectives:'}, []
work = tempfile.mkdtemp()
for i, (M, place, goals) in enumerate(ORDER, 1):
    M.build(work)
    for f in os.listdir(os.path.join(work, M.name)): files['Maps/%s/%s' % (M.name, f)] = open(os.path.join(work, M.name, f), 'rb').read()
    text['HACKCAMP:Place%d' % i] = place; text.update({'HACKCAMP:Goal%d%d' % (i, k): '%d. %s' % (k, g) for k, g in enumerate(goals, 1)})
    campaign.append('  Mission Mission%02d\n    Map "Maps\\%s\\%s.map"\n%s    ObjectiveLine0 HACKCAMP:Objectives\n%s    LocationNameLabel HACKCAMP:Place%d\n  END' % (
        i, M.name, M.name, '    NextMission Mission%02d\n' % (i + 1) if i < len(ORDER) else '', ''.join('    ObjectiveLine%d HACKCAMP:Goal%d%d\n' % (k, i, k) for k in range(1, len(goals) + 1)), i))
shutil.rmtree(work)
files['Data/INI/Campaign/HackingGeneral.ini'] = 'Campaign HackingGeneral\n  CampaignNameLabel CAMPAIGN:HackingGeneral\n  FirstMission Mission01\n' + '\n'.join(campaign) + '\nEND'

# ---- the button, under China, on top of the menu the Custom Missions mod makes ------------------------
menu = {path.replace('\\', '/'): data.decode('latin-1').replace('\r\n', '\n') for path, data in combine.archive('CustomMissions').items()}
main, moves = menu['window/menus/mainmenu.wnd'], menu['data/ini/windowtransitions.ini']
a, b = window(main, 'MainMenu.wnd:ButtonChina')
button = main[a:b].replace('MainMenu.wnd:ButtonChina', 'MainMenu.wnd:ButtonHackingGeneral').replace('GUI:CHINA_Caps', 'GUI:HackingGeneralCaps')
button = re.sub(r'TOOLTIPTEXT = "[^"]*"', 'TOOLTIPTEXT = "TOOLTIP:HackingGeneralCampaign"', button); assert 'GUI:HackingGeneralCaps' in button
main = main[:b] + re.search(r'[ \t]*CHILD\n$', main[:a]).group(0) + button + main[b:]
# one more row than the menu has room for, so all of them sit closer together, clear of the logos below
old = {'USA': 0, 'GLA': 1, 'China': 2, 'HackingGeneral': 2, 'Challenge': 3, 'Skirmish': 4, 'CustomMission': 5, 'SingleBack': 6}
for i, (name, row) in enumerate(old.items()): main = move_window(main, 'MainMenu.wnd:Button' + name, i * 37 - row * 40)
for name in ('MapBorder', 'EarthMap'): main = move_window(main, 'MainMenu.wnd:' + name, 0, 7 * 37 - 6 * 40)
assert main.count('MainMenu.wnd:ButtonHackingGeneral') == 1
moves, n = re.subn(r'^[ \t]*Window[ \t]*\n[ \t]*WinName[ \t]*=[ \t]*MainMenu\.wnd:ButtonChina\b.*?^[ \t]*END[ \t]*\n', lambda w: w.group(0) + w.group(0).replace('ButtonChina', 'ButtonHackingGeneral'), moves, flags=re.M | re.S)
assert n == 12, n     # it appears and disappears together with the China button
package(HERE, OUT, {**files, 'Window/Menus/MainMenu.wnd': main, 'Data/INI/WindowTransitions.ini': moves}, text)
