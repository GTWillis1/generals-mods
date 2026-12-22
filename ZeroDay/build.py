#!/usr/bin/env python3
"""Zero Day: a solo mission for the China Hacking General.

Takes the land, roads and villages of Bitter Winter from your own copy of the game, and adds everything else:
players, bases, waypoints, scripts and text. Writes a map folder the game's Custom Mission menu can read.

Usage: build.py [folder to write "Zero Day" into]"""
import math, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from modkit import GAME, blocks, field, ini, read_big
import mapkit

NAME, SOURCE = 'Zero Day', 'maps\\bitter winter\\bitter winter'
OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'stage'), NAME)
YOU, FOE = 'Hacker', 'CyberCommand'
EASY, NORMAL, HARD = 'e', 'n', 'h'

# ---- tuning -------------------------------------------------------------------------------------------
CASH = {EASY: 15000, NORMAL: 10000, HARD: 8000}           # when the outpost falls
FIRST_WAVE, WAVE_EVERY = {EASY: 240, NORMAL: 180, HARD: 150}, {EASY: 200, NORMAL: 150, HARD: 110}
CANNON_FIRST, CANNON_EVERY = {EASY: 1200, NORMAL: 900, HARD: 660}, {EASY: 480, NORMAL: 360, HARD: 270}
NODE_CASH = 3000
R, M, V, C, P, T = 'AmericaInfantryRanger', 'AmericaInfantryMissileDefender', 'AmericaVehicleHumvee', 'AmericaTankCrusader', 'AmericaTankPaladin', 'AmericaVehicleTomahawk'
WAVES = [(1, 2, [V, R, R, R]), (3, 4, [C, C, V, R, R, M]), (5, 6, [C, C, C, V, V, M, M, R]), (7, 8, [P, C, C, C, T, V, M, M]), (9, 999, [P, P, P, C, C, T, T, V, V, M, M])]   # (from wave, to wave, units)
EXTRA_HARD = [C, M]

# ---- the map ------------------------------------------------------------------------------------------
WAYPOINTS = dict(InitialCameraPosition=(1610, 330), Player_1_Start=(1610, 330), OutpostView=(560, 540), Backup=(420, 380), StrikePoint=(420, 660),
                 Node1=(640, 1500), Node2=(1500, 1000), Node3=(1000, 2480), WaveSpawn=(1620, 2380), EnemyHQView=(1880, 2660), CannonView=(2110, 2860))
A = math.radians
OBJECTS = [  # (team, name or '', object, x, y, facing)
    (YOU, 'ZeroDay', 'Hack_ChinaInfantryBlackLotus', 1610, 330, 160),
    (YOU, '', 'Hack_ChinaInfantryHacker', 1645, 300, 160), (YOU, '', 'Hack_ChinaInfantryHacker', 1650, 330, 160), (YOU, '', 'Hack_ChinaInfantryHacker', 1645, 360, 160),
    (YOU, '', 'Hack_ChinaInfantryTankHunter', 1680, 310, 160), (YOU, '', 'Hack_ChinaInfantryTankHunter', 1680, 350, 160),
    # the outpost: everything here changes sides when its command center does
    ('Outpost', 'OutpostHQ', 'AmericaCommandCenter', 516, 565, 0), ('Outpost', '', 'AmericaPowerPlant', 340, 700, 0), ('Outpost', '', 'AmericaPowerPlant', 260, 700, 0),
    ('Outpost', '', 'AmericaBarracks', 640, 760, 0), ('Outpost', '', 'AmericaSupplyCenter', 290, 250, 0),
    ('Outpost', '', 'AmericaPatriotBattery', 850, 560, 0), ('Outpost', '', 'AmericaPatriotBattery', 740, 900, 60),
    ('OutpostGuards', '', 'AmericaVehicleHumvee', 780, 480, 0), ('OutpostGuards', '', 'AmericaInfantryRanger', 760, 520, 0), ('OutpostGuards', '', 'AmericaInfantryRanger', 780, 620, 0),
    ('OutpostGuards', '', 'AmericaInfantryRanger', 690, 640, 0), ('OutpostGuards', '', 'AmericaInfantryRanger', 560, 860, 60),
    # firewall nodes, one by each village
    ('Node1Guards', 'Node1', 'AmericaStrategyCenter', 640, 1500, 0), ('Node1Guards', '', 'AmericaPatriotBattery', 640, 1370, 270),
    ('Node1Guards', '', 'AmericaInfantryRanger', 560, 1400, 270), ('Node1Guards', '', 'AmericaInfantryRanger', 700, 1400, 270), ('Node1Guards', '', 'AmericaVehicleHumvee', 760, 1440, 270),
    ('Node2Guards', 'Node2', 'AmericaStrategyCenter', 1500, 1000, 0), ('Node2Guards', '', 'AmericaPatriotBattery', 1380, 1040, 180), ('Node2Guards', '', 'AmericaPatriotBattery', 1500, 880, 270),
    ('Node2Guards', '', 'AmericaTankCrusader', 1400, 920, 200), ('Node2Guards', '', 'AmericaInfantryMissileDefender', 1420, 980, 180), ('Node2Guards', '', 'AmericaInfantryRanger', 1440, 890, 200),
    ('Node3Guards', 'Node3', 'AmericaStrategyCenter', 1000, 2480, 0), ('Node3Guards', '', 'AmericaPatriotBattery', 1080, 2380, 300), ('Node3Guards', '', 'AmericaPatriotBattery', 900, 2390, 250),
    ('Node3Guards', '', 'AmericaTankCrusader', 1120, 2440, 300), ('Node3Guards', '', 'AmericaTankCrusader', 1000, 2360, 270), ('Node3Guards', '', 'AmericaInfantryMissileDefender', 960, 2370, 270),
    ('Node3Guards', '', 'AmericaInfantryMissileDefender', 1050, 2350, 270),
    # the main base
    ('Base', 'EnemyHQ', 'AmericaCommandCenter', 1883, 2665, 0), ('Base', 'BaseFactory', 'AmericaWarFactory', 1700, 2560, 0), ('Base', '', 'AmericaBarracks', 1720, 2800, 0),
    ('Base', '', 'AmericaSupplyCenter', 2100, 3040, 0), ('Base', 'Uplink', 'AmericaParticleCannonUplink', 2110, 2860, 0),
    *[('Base', '', 'AmericaPowerPlant', x, y, 0) for y in (2560, 2640, 2720) for x in (2110, 2180, 2250, 2320)],
    ('Base', '', 'AmericaPatriotBattery', 1480, 2420, 225), ('Base', '', 'AmericaPatriotBattery', 1560, 2260, 225), ('Base', '', 'AmericaPatriotBattery', 1760, 2320, 270),
    ('Base', '', 'AmericaPatriotBattery', 1990, 2900, 200), ('Base', '', 'AmericaPatriotBattery', 2010, 2420, 270), ('Base', '', 'AmericaFireBase', 1640, 2420, 225),
    *[('BaseGuards', '', 'AmericaTankCrusader', x, y, 225) for x, y in ((1540, 2360), (1660, 2300), (1860, 2380))], ('BaseGuards', '', 'AmericaTankPaladin', 1800, 2500, 225), ('BaseGuards', '', 'AmericaTankPaladin', 2010, 2780, 225),
    *[('BaseGuards', '', 'AmericaInfantryMissileDefender', x, y, 225) for x, y in ((1520, 2310), (1600, 2330), (1720, 2360), (1980, 2800))], *[('BaseGuards', '', 'AmericaInfantryRanger', x, y, 225) for x, y in ((1500, 2360), (1580, 2300), (1820, 2430), (2040, 2740))]]
# a cannon short of power stops firing, and the outpost can't feed one, so in this mission it needs none
MAP_INI = '''
Object AmericaParticleCannonUplink
  KindOf = PRELOAD STRUCTURE SELECTABLE IMMOBILE SCORE CAPTURABLE FS_TECHNOLOGY MP_COUNT_FOR_VICTORY FS_SUPERWEAPON
  EnergyProduction = 0
End
'''
STURDY = {'Uplink'}       # the mission can't end without it, so it can be taken but not destroyed
CLEAR = {'AmericaStrategyCenter': 95, 'AmericaCommandCenter': 110, 'AmericaPatriotBattery': 40}
TEAMS = ['Outpost', 'OutpostGuards', 'Node1Guards', 'Node2Guards', 'Node3Guards', 'Base', 'BaseGuards', 'Raiders']

# ---- text ---------------------------------------------------------------------------------------------
TEXT = {
    'Title': 'Zero Day',
    'Opening': 'ZERO DAY\\nCyber Command listening post, 0340 hours',
    'Briefing': 'The Americans have built a firewall to lock us out for good, and a Particle Cannon to back it up.\\n\\nObjective: capture the command center in their western outpost. Zero Day can do it from a distance and moves unseen, but Patriots can spot her up close.',
    'HintPatriots': 'Hint: Script Kiddies can shut down a Patriot. The south side of the outpost is unguarded.',
    'Outpost1': 'OUTPOST CAPTURED\\nTheir guards take orders from the network. The network is ours.',
    'Orders': 'Objective: take out the three firewall nodes, marked on your radar. Capture them or destroy them, both work.\\n\\nTheir Particle Cannon is lining up on this outpost, and it will keep firing until the firewall is down.\\n\\nA dozer team and funds are at the outpost.',
    'NodesLeft': 'Firewall nodes left', 'CannonTimer': 'Particle Cannon ready',
    'Node': 'FIREWALL NODE DOWN\\n$3,000 and a promotion for you, General.',
    'WaveComing': 'Cyber Command is sending troops to take the outpost back!',
    'Locked': 'ACCESS DENIED. The firewall took the Particle Cannon back. Take out every node first.',
    'CannonFires': 'Warning: the Particle Cannon is firing on our outpost!',
    'Open1': 'FIREWALL DOWN\\nTheir targeting is offline and we can see their whole base.',
    'Open2': 'Objective: capture the Particle Cannon in the main base. Do not worry about breaking it, it is built to last.',
    'FactoryGone': 'Their War Factory is out of action. No more counterattacks.',
    'Final1': 'ROOT ACCESS\\nThe Particle Cannon is ours. New target: their own command center.',
    'Final2': 'Cyber Command has been deleted.',
    'LostZeroDay': 'MISSION FAILED\\nZero Day is dead. Without her there is no way in.',
    'LostHQ': 'MISSION FAILED\\nThe outpost command center is rubble. We needed it in one piece.',
    'LostBase': 'MISSION FAILED\\nWe have been wiped off the network.'}

# ---- scripts ------------------------------------------------------------------------------------------
INT, REAL, TEAM, COUNTER, FLAG, COMPARE, WAY, BOOL, STRING, SIDE, UNIT, OBJ, LABEL, POWER, REVEAL, EVENT, RELATION, MOOD, MUSIC = 0, 1, 3, 4, 5, 6, 7, 8, 10, 11, 14, 15, 25, 30, 48, 29, 19, 20, 22
LE, EQ, GE = 1, 2, 3
SIGNATURE = {
    'SET_FLAG': (FLAG, BOOL), 'SET_COUNTER': (COUNTER, INT), 'INCREMENT_COUNTER': (INT, COUNTER), 'DECREMENT_COUNTER': (INT, COUNTER), 'SET_MILLISECOND_TIMER': (COUNTER, REAL), 'STOP_TIMER': (COUNTER,),
    'DISPLAY_COUNTER': (COUNTER, LABEL), 'HIDE_COUNTER': (COUNTER,), 'DISPLAY_COUNTDOWN_TIMER': (COUNTER, LABEL), 'HIDE_COUNTDOWN_TIMER': (COUNTER,),
    'DISPLAY_TEXT': (LABEL,), 'SHOW_MILITARY_CAPTION': (STRING, INT), 'INGAME_POPUP_MESSAGE': (LABEL, INT, INT, INT, BOOL), 'MUSIC_SET_TRACK': (MUSIC, BOOL, BOOL),
    'RADAR_FORCE_ENABLE': (), 'NAMED_HIDE_SPECIAL_POWER_DISPLAY': (UNIT,), 'DISABLE_INPUT': (), 'ENABLE_INPUT': (), 'CAMERA_LETTERBOX_BEGIN': (), 'CAMERA_LETTERBOX_END': (), 'MOVE_CAMERA_TO': (WAY, REAL, REAL, REAL, REAL),
    'PLAYER_SET_MONEY': (SIDE, INT), 'PLAYER_GIVE_MONEY': (SIDE, INT), 'PLAYER_ADD_RANKLEVEL': (SIDE, INT), 'PLAYER_KILL': (SIDE,),
    'TEAM_TRANSFER_TO_PLAYER': (TEAM, SIDE), 'NAMED_TRANSFER_OWNERSHIP_PLAYER': (UNIT, SIDE), 'TEAM_HUNT': (TEAM,), 'TEAM_SET_ATTITUDE': (TEAM, MOOD),
    'CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT': (OBJ, TEAM, WAY), 'NAMED_FLASH': (UNIT, INT), 'OBJECT_CREATE_RADAR_EVENT': (UNIT, EVENT),
    'MAP_REVEAL_PERMANENTLY_AT_WAYPOINT': (WAY, REAL, SIDE, REVEAL), 'NAMED_STOP_SPECIAL_POWER_COUNTDOWN': (UNIT, POWER), 'NAMED_START_SPECIAL_POWER_COUNTDOWN': (UNIT, POWER), 'NAMED_FIRE_SPECIAL_POWER_AT_WAYPOINT': (UNIT, POWER, WAY),
    'VICTORY': (), 'DEFEAT': (),
    'CONDITION_TRUE': (), 'COUNTER': (COUNTER, COMPARE, INT), 'FLAG': (FLAG, BOOL), 'TIMER_EXPIRED': (COUNTER,), 'NAMED_DESTROYED': (UNIT,), 'NAMED_NOT_DESTROYED': (UNIT,),
    'NAMED_OWNED_BY_PLAYER': (UNIT, SIDE), 'PLAYER_HAS_N_OR_FEWER_FACTION_BUILDINGS': (SIDE, INT)}
CANNON = 'SuperweaponParticleUplinkCannon'
scripts = []
def script(name, when, do, once=True, on=EASY + NORMAL + HARD):
    """when: a list of conditions that must all hold, or a list of such lists where any one will do."""
    scripts.append((name, when if when and isinstance(when[0], list) else [when], do, once, on))
def after(timer): return ('TIMER_EXPIRED', timer)
def flag(f, v=True): return ('FLAG', f, v)
def wait(timer, seconds): return ('SET_MILLISECOND_TIMER', timer, float(seconds))
def say(label): return ('DISPLAY_TEXT', 'ZERODAY:' + label)
def caption(label, seconds): return ('SHOW_MILITARY_CAPTION', 'ZERODAY:' + label, seconds * 1000)
def popup(label): return ('INGAME_POPUP_MESSAGE', 'ZERODAY:' + label, 30, 20, 400, False)
def camera(where, seconds): return ('MOVE_CAMERA_TO', where, float(seconds), 0.0, 0.0, 0.0)
def fire(where):
    """The cannon's own countdown is stopped so that only the mission fires it, but it refuses to fire while stopped."""
    return [('NAMED_START_SPECIAL_POWER_COUNTDOWN', 'Uplink', CANNON), ('NAMED_FIRE_SPECIAL_POWER_AT_WAYPOINT', 'Uplink', CANNON, where), ('NAMED_STOP_SPECIAL_POWER_COUNTDOWN', 'Uplink', CANNON)]
mine, theirs = lambda u: ('NAMED_OWNED_BY_PLAYER', u, YOU), lambda u: ('NAMED_OWNED_BY_PLAYER', u, FOE)

# opening: a look at the outpost, then the briefing
script('Start', [('CONDITION_TRUE',)], [('PLAYER_SET_MONEY', YOU, 0), ('SET_COUNTER', 'Nodes', 3), ('SET_COUNTER', 'Wave', 0), ('NAMED_STOP_SPECIAL_POWER_COUNTDOWN', 'Uplink', CANNON), ('NAMED_HIDE_SPECIAL_POWER_DISPLAY', 'Uplink'), ('RADAR_FORCE_ENABLE',), ('MUSIC_SET_TRACK', 'Game_CHI_01', True, True),
    ('MAP_REVEAL_PERMANENTLY_AT_WAYPOINT', 'OutpostView', 300.0, YOU, 'Outpost'), ('DISABLE_INPUT',), ('CAMERA_LETTERBOX_BEGIN',), caption('Opening', 7), camera('OutpostView', 5), wait('Intro', 8)])
script('Intro back', [after('Intro')], [camera('InitialCameraPosition', 3), wait('Intro done', 3.5)])
script('Intro done', [after('Intro done')], [('CAMERA_LETTERBOX_END',), ('ENABLE_INPUT',), popup('Briefing'), ('NAMED_FLASH', 'ZeroDay', 6), ('OBJECT_CREATE_RADAR_EVENT', 'OutpostHQ', 3), wait('Hint', 40)])
script('Hint', [after('Hint'), flag('Outpost taken', False)], [say('HintPatriots')])

# the outpost
script('Outpost taken', [mine('OutpostHQ')], [('SET_FLAG', 'Outpost taken', True), ('TEAM_TRANSFER_TO_PLAYER', 'Outpost', YOU), ('TEAM_TRANSFER_TO_PLAYER', 'OutpostGuards', YOU), caption('Outpost1', 8),
    *[('CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT', o, 'team' + YOU, 'Backup') for o in ('Hack_ChinaVehicleDozer', 'Hack_ChinaVehicleDozer', 'Hack_ChinaTankBattleMaster', 'Hack_ChinaTankBattleMaster')], wait('Orders', 9)])
for level in CASH: script('Outpost cash ' + level, [flag('Outpost taken')], [('PLAYER_GIVE_MONEY', YOU, CASH[level]), wait('Wave timer', FIRST_WAVE[level]), wait('Cannon timer', CANNON_FIRST[level])], on=level)
script('Orders', [after('Orders'), ('COUNTER', 'Nodes', GE, 1)], [popup('Orders'), ('DISPLAY_COUNTER', 'Nodes', 'ZERODAY:NodesLeft'), ('DISPLAY_COUNTDOWN_TIMER', 'Cannon timer', 'ZERODAY:CannonTimer'),
    *[x for n in ('Node1', 'Node2', 'Node3') for x in (('MAP_REVEAL_PERMANENTLY_AT_WAYPOINT', n, 120.0, YOU, n), ('OBJECT_CREATE_RADAR_EVENT', n, 3))]])

# counterattacks, until the War Factory is gone
raid = [after('Wave timer'), theirs('BaseFactory'), flag('Won', False)]
script('Wave count', raid, [('INCREMENT_COUNTER', 1, 'Wave'), say('WaveComing')], once=False)
for low, high, units in WAVES: script('Wave %d' % low, raid + [('COUNTER', 'Wave', GE, low), ('COUNTER', 'Wave', LE, high)], [('CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT', u, 'Raiders', 'WaveSpawn') for u in units], once=False)
script('Wave extra', raid, [('CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT', u, 'Raiders', 'WaveSpawn') for u in EXTRA_HARD], once=False, on=HARD)
script('Wave go', raid, [('TEAM_HUNT', 'Raiders')], once=False)
for level in WAVE_EVERY: script('Wave again ' + level, [after('Wave timer')], [wait('Wave timer', WAVE_EVERY[level])], once=False, on=level)
script('Factory gone', [[('NAMED_DESTROYED', 'BaseFactory'), flag('Won', False)], [mine('BaseFactory'), flag('Won', False)]], [say('FactoryGone')])

# the Particle Cannon fires on the outpost while the firewall is up
script('Cannon fires', [after('Cannon timer'), theirs('Uplink'), ('COUNTER', 'Nodes', GE, 1)], [say('CannonFires'), *fire('StrikePoint')], once=False)
for level in CANNON_EVERY: script('Cannon again ' + level, [after('Cannon timer'), ('COUNTER', 'Nodes', GE, 1)], [wait('Cannon timer', CANNON_EVERY[level])], once=False, on=level)
script('Locked out', [mine('Uplink'), ('COUNTER', 'Nodes', GE, 1)], [('NAMED_TRANSFER_OWNERSHIP_PLAYER', 'Uplink', FOE), caption('Locked', 6)], once=False)

# firewall nodes
for n in ('Node1', 'Node2', 'Node3'):
    script(n + ' down', [[('NAMED_DESTROYED', n)], [mine(n)]], [('DECREMENT_COUNTER', 1, 'Nodes'), ('PLAYER_GIVE_MONEY', YOU, NODE_CASH), ('PLAYER_ADD_RANKLEVEL', YOU, 1), caption('Node', 6)])
script('Firewall down', [flag('Outpost taken'), ('COUNTER', 'Nodes', LE, 0)], [('STOP_TIMER', 'Cannon timer'), ('HIDE_COUNTDOWN_TIMER', 'Cannon timer'), ('HIDE_COUNTER', 'Nodes'), wait('Open', 7),
    ('MAP_REVEAL_PERMANENTLY_AT_WAYPOINT', 'EnemyHQView', 500.0, YOU, 'Main base')])
script('Open orders', [after('Open'), flag('Won', False)], [caption('Open1', 7), popup('Open2'), ('OBJECT_CREATE_RADAR_EVENT', 'Uplink', 3), ('NAMED_FLASH', 'Uplink', 10)])

# the end: their own cannon, on their own command center
script('Won', [mine('Uplink'), flag('Outpost taken'), ('COUNTER', 'Nodes', LE, 0)], [('SET_FLAG', 'Won', True), ('DISABLE_INPUT',), ('CAMERA_LETTERBOX_BEGIN',), caption('Final1', 8), camera('CannonView', 2), wait('Aim', 5)])
script('Aim', [after('Aim')], [camera('EnemyHQView', 2), *fire('EnemyHQView'), wait('Burn', 14)])
script('Burn', [after('Burn')], [('PLAYER_KILL', FOE), caption('Final2', 6), wait('Victory', 7)])
script('Victory', [after('Victory')], [('CAMERA_LETTERBOX_END',), ('ENABLE_INPUT',), ('VICTORY',)])

# defeat
script('Zero Day lost', [('NAMED_DESTROYED', 'ZeroDay'), flag('Outpost taken', False)], [caption('LostZeroDay', 5), wait('Defeat', 5)])
script('Outpost lost', [('NAMED_DESTROYED', 'OutpostHQ'), flag('Outpost taken', False)], [caption('LostHQ', 5), wait('Defeat', 5)])
script('Base lost', [flag('Outpost taken'), flag('Won', False), ('PLAYER_HAS_N_OR_FEWER_FACTION_BUILDINGS', YOU, 0)], [caption('LostBase', 5), wait('Defeat', 5)])
script('Defeat', [after('Defeat')], [('DEFEAT',)])

# ---- writing it all down -------------------------------------------------------------------------------
def build():
    maps = read_big(os.path.join(GAME, 'MapsZH.big')); m = mapkit.Map(maps[SOURCE + '.map']); t = mapkit.text
    def params(call):
        kinds = SIGNATURE[call[0]]; assert len(kinds) == len(call) - 1, call; out = b''
        for kind, v in zip(kinds, call[1:]):
            if kind == LABEL or (kind == STRING and v.startswith('ZERODAY:')): assert v.split(':')[1] in TEXT, v
            if kind == WAY: assert v in WAYPOINTS, v
            if kind == TEAM: assert v in TEAMS or v == 'team' + YOU, v
            if kind == UNIT: assert v in {o[1] for o in OBJECTS}, v
            whole = isinstance(v, (int, bool)); out += struct.pack('<iif', kind, int(v) if whole else 0, v if isinstance(v, float) else 0.0) + t(v if isinstance(v, str) else '')
        # number 0 is never right for these, so the game looks each one up by name
        return struct.pack('<iIi', 0, m.id(call[0]) << 8 | mapkit.ASCII, len(kinds)) + out
    def pack(s):
        name, ways, do, once, on = s; body = t(name) + t('') * 3 + bytes([1, once, EASY in on, NORMAL in on, HARD in on, 0]) + struct.pack('<i', 0)
        body += b''.join(m.pack_chunk('OrCondition', 1, b''.join(m.pack_chunk('Condition', 4, params(c)) for c in w)) for w in ways)
        return m.pack_chunk('Script', 2, body + b''.join(m.pack_chunk('ScriptAction', 2, params(a)) for a in do))
    assert len({s[0] for s in scripts}) == len(scripts)

    # players: nobody, civilians, you, them
    def player(name, faction, human=False, shown=None, enemies=''):
        return {'playerName': name, 'playerIsHuman': human, 'playerDisplayName': (mapkit.UNICODE, shown or name or 'Neutral'), 'playerFaction': faction, 'playerAllies': '', 'playerEnemies': enemies}
    sides = [player('', ''), player('PlyrCivilian', 'FactionCivilian'), player(YOU, 'FactionChinaHackingGeneral', True, 'Zero Day', FOE), player(FOE, 'FactionAmerica', False, 'Cyber Command', YOU)]
    teams = [{'teamName': 'team' + p['playerName'], 'teamOwner': p['playerName'], 'teamIsSingleton': True} for p in sides] + [{'teamName': n, 'teamOwner': FOE, 'teamIsSingleton': True} for n in TEAMS]
    lists = b''.join(m.pack_chunk('ScriptList', 1, b''.join(map(pack, scripts)) if p['playerName'] == YOU else b'') for p in sides)
    m.replace('SidesList', 3, struct.pack('<i', len(sides)) + b''.join(m.pack_dict(p) + struct.pack('<i', 0) for p in sides) + struct.pack('<i', len(teams)) + b''.join(map(m.pack_dict, teams)) + m.pack_chunk('PlayerScriptsList', 1, lists))

    # keep the land's own objects, minus skirmish waypoints and whatever stands where a building goes
    spots = [(x, y, CLEAR.get(o, 75)) for _, _, o, x, y, _ in OBJECTS if o.startswith('America') and 'Vehicle' not in o and 'Infantry' not in o and 'Tank' not in o]
    kept, removed = [], 0
    for o in m.objects():
        if 'waypointID' in o[6]: continue
        if not o[5] & 0x1fe and not o[0].startswith('Amb_') and any(math.hypot(o[1] - x, o[2] - y) < r for x, y, r in spots): assert 'Supply' not in o[0], o; removed += 1; continue
        kept.append(o)
    base = {'objectInitialHealth': 100, 'objectEnabled': True, 'objectIndestructible': False, 'objectUnsellable': False, 'objectPowered': True, 'objectRecruitableAI': True}
    for i, (name, (x, y)) in enumerate(WAYPOINTS.items(), 1):
        kept.append(['*Waypoints/Waypoint', float(x), float(y), 0.0, 0.0, 0, {**base, 'originalOwner': 'team', 'uniqueID': name, 'waypointID': i, 'waypointName': name, 'waypointPathLabel1': '', 'waypointPathLabel2': '', 'waypointPathLabel3': ''}])
    for i, (team, name, what, x, y, facing) in enumerate(OBJECTS, 1):
        p = {**base, 'objectIndestructible': name in STURDY, 'objectUnsellable': name in STURDY, 'originalOwner': team if team in TEAMS else 'team' + team, 'uniqueID': '%s %d' % (what, 9000 + i)}
        if name: p['objectName'] = name
        kept.append([what, float(x), float(y), 0.0, A(facing), 0, p])
    m.set_objects(kept); m.replace('WaypointsList', 1, struct.pack('<i', 0)); m.replace('WorldInfo', 1, m.pack_dict({'weather': 1, 'mapName': 'ZERODAY:Title', 'compression': 0}))

    # with too little power their Patriots switch off, so check they can spare the outpost and still run
    made = blocks(ini('Object\\FactionBuilding.ini'), 'Object')
    power = lambda teams: sum(int(field(made[o], 'EnergyProduction') or 0) for team, _, o, *_ in OBJECTS if team in teams and o in made)
    assert power(TEAMS) > 0 and power(set(TEAMS) - {'Outpost'}) > 0 and power({'Outpost'}) > 0, [power(TEAMS), power({'Outpost'})]

    # buildings need level ground
    w, h, b, high = m.heights()
    for x, y, r in spots:
        around = [high[(b + int(y + dy) // 10) * w + b + int(x + dx) // 10] for dx in range(-r // 2, r // 2 + 1, 10) for dy in range(-r // 2, r // 2 + 1, 10)]
        if max(around) - min(around) > 12: print('uneven ground at %d,%d: %d' % (x, y, max(around) - min(around)))
    os.makedirs(OUT, exist_ok=True)
    def write(name, data): open(os.path.join(OUT, name), 'wb').write(data)
    write(NAME + '.map', m.bytes()); write('map.ini', maps[SOURCE.rsplit('\\', 1)[0] + '\\map.ini'].rstrip() + MAP_INI.replace('\n', '\r\n').encode()); write(NAME + '.tga', maps[SOURCE + '.tga'])
    write('map.str', '\r\n\r\n'.join('ZERODAY:%s\r\n"%s"\r\nEND' % kv for kv in TEXT.items()).encode('latin-1') + b'\r\n')
    print('%d scripts, %d objects added, %d props cleared -> %s' % (len(scripts), len(OBJECTS), removed, OUT))

if __name__ == '__main__': build()
