"""Builds solo missions: borrows the land of one of the game's own maps and adds players, objects, scripts and text.

A mission script sets up a Mission, fills in its tables, adds scripts with m.script(...) and calls m.build(folder)."""
import math, os, re, struct
from modkit import GAME, read_big
import mapkit

EASY, NORMAL, HARD = 'e', 'n', 'h'
INT, REAL, TEAM, COUNTER, FLAG, COMPARE, WAY, BOOL, AREA, STRING, SIDE, SOUND, UNIT, OBJ = 0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15
RELATION, MOOD, MUSIC, LABEL, KIND, EVENT, POWER, SHAKE, REVEAL = 19, 20, 22, 25, 27, 29, 30, 37, 48
LT, LE, EQ, GE, GT = 0, 1, 2, 3, 4
SIGNATURE = {
    'SET_FLAG': (FLAG, BOOL), 'SET_COUNTER': (COUNTER, INT), 'INCREMENT_COUNTER': (INT, COUNTER), 'DECREMENT_COUNTER': (INT, COUNTER), 'SET_MILLISECOND_TIMER': (COUNTER, REAL), 'STOP_TIMER': (COUNTER,),
    'DISPLAY_COUNTER': (COUNTER, LABEL), 'HIDE_COUNTER': (COUNTER,), 'DISPLAY_COUNTDOWN_TIMER': (COUNTER, LABEL), 'HIDE_COUNTDOWN_TIMER': (COUNTER,),
    'DISPLAY_TEXT': (LABEL,), 'SHOW_MILITARY_CAPTION': (STRING, INT), 'INGAME_POPUP_MESSAGE': (LABEL, INT, INT, INT, BOOL), 'MUSIC_SET_TRACK': (MUSIC, BOOL, BOOL),
    'RADAR_FORCE_ENABLE': (), 'NAMED_HIDE_SPECIAL_POWER_DISPLAY': (UNIT,), 'NAMED_SHOW_SPECIAL_POWER_DISPLAY': (UNIT,), 'DISABLE_INPUT': (), 'ENABLE_INPUT': (), 'CAMERA_LETTERBOX_BEGIN': (), 'CAMERA_LETTERBOX_END': (),
    'MOVE_CAMERA_TO': (WAY, REAL, REAL, REAL, REAL), 'CAMERA_FADE_MULTIPLY': (REAL, REAL, INT, INT, INT), 'SCREEN_SHAKE': (SHAKE,),
    'PLAYER_SET_MONEY': (SIDE, INT), 'PLAYER_GIVE_MONEY': (SIDE, INT), 'PLAYER_ADD_RANKLEVEL': (SIDE, INT), 'PLAYER_KILL': (SIDE,), 'PLAYER_HUNT': (SIDE,),
    'TEAM_TRANSFER_TO_PLAYER': (TEAM, SIDE), 'NAMED_TRANSFER_OWNERSHIP_PLAYER': (UNIT, SIDE), 'TEAM_HUNT': (TEAM,), 'TEAM_SET_ATTITUDE': (TEAM, MOOD), 'TEAM_KILL': (TEAM,),
    'MOVE_TEAM_TO': (TEAM, WAY), 'TEAM_GUARD_POSITION': (TEAM, WAY), 'TEAM_ATTACK_NAMED': (TEAM, UNIT), 'TEAM_ATTACK_AREA': (TEAM, AREA),
    'CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT': (OBJ, TEAM, WAY), 'CREATE_NAMED_ON_TEAM_AT_WAYPOINT': (UNIT, OBJ, TEAM, WAY), 'NAMED_FLASH': (UNIT, INT), 'OBJECT_CREATE_RADAR_EVENT': (UNIT, EVENT), 'NAMED_KILL': (UNIT,), 'NAMED_DELETE': (UNIT,),
    'MAP_REVEAL_PERMANENTLY_AT_WAYPOINT': (WAY, REAL, SIDE, REVEAL), 'NAMED_STOP_SPECIAL_POWER_COUNTDOWN': (UNIT, POWER), 'NAMED_START_SPECIAL_POWER_COUNTDOWN': (UNIT, POWER), 'NAMED_SET_SPECIAL_POWER_COUNTDOWN': (UNIT, POWER, INT),
    'NAMED_FIRE_SPECIAL_POWER_AT_WAYPOINT': (UNIT, POWER, WAY), 'VICTORY': (), 'DEFEAT': (),
    'CONDITION_TRUE': (), 'COUNTER': (COUNTER, COMPARE, INT), 'FLAG': (FLAG, BOOL), 'TIMER_EXPIRED': (COUNTER,), 'NAMED_DESTROYED': (UNIT,), 'NAMED_NOT_DESTROYED': (UNIT,),
    'NAMED_OWNED_BY_PLAYER': (UNIT, SIDE), 'PLAYER_HAS_N_OR_FEWER_FACTION_BUILDINGS': (SIDE, INT), 'PLAYER_ALL_DESTROYED': (SIDE,), 'TEAM_DESTROYED': (TEAM,), 'TEAM_HAS_UNITS': (TEAM,), 'NAMED_INSIDE_AREA': (UNIT, AREA),
    'UNIT_HEALTH': (UNIT, COMPARE, INT), 'NAMED_DAMAGE': (UNIT, INT), 'PLAYER_HAS_OBJECT_COMPARISON': (SIDE, COMPARE, INT, OBJ), 'PLAYER_HAS_COMPARISON_UNIT_TYPE_IN_TRIGGER_AREA': (SIDE, COMPARE, INT, OBJ, AREA), 'PLAYER_HAS_COMPARISON_UNIT_KIND_IN_TRIGGER_AREA': (SIDE, COMPARE, INT, KIND, AREA)}
BUILDING = ('Vehicle', 'Infantry', 'Tank', 'Jet')      # object names with one of these are units, not buildings

# ---- conditions and actions that read better with a name of their own ------------------------------------
ALWAYS = ('CONDITION_TRUE',)
def after(timer): return ('TIMER_EXPIRED', timer)
def flag(f, v=True): return ('FLAG', f, v)
def count(c, how, n): return ('COUNTER', c, how, n)
def wait(timer, seconds): return ('SET_MILLISECOND_TIMER', timer, float(seconds))
def camera(where, seconds): return ('MOVE_CAMERA_TO', where, float(seconds), 0.0, 0.0, 0.0)
def owned(unit, side): return ('NAMED_OWNED_BY_PLAYER', unit, side)
def fire(building, power, where):
    """The building's own countdown is stopped so that only the mission fires it, but it refuses to fire while stopped."""
    return [('NAMED_START_SPECIAL_POWER_COUNTDOWN', building, power), ('NAMED_FIRE_SPECIAL_POWER_AT_WAYPOINT', building, power, where), ('NAMED_STOP_SPECIAL_POWER_COUNTDOWN', building, power)]

class Mission:
    def __init__(s, name, source, prefix, you, foe):
        s.name, s.source, s.prefix, s.you = name, source, prefix, you
        s.foes = foe if isinstance(foe, list) else [foe]        # every computer player
        s.waypoints, s.objects, s.areas, s.teams, s.text, s.map_ini, s.scripts = {}, [], {}, {}, {}, '', []
        s.sides = []            # (name, faction, shown name, color or None) for each computer player
        s.player_name = 'Zero Day'; s.sturdy, s.clear, s.night, s.snow, s.drop = set(), {}, False, False, ()
        s.object_names = {}; s.keep = set()                # sturdy: can't be destroyed or sold. keep: can't be sold
    def script(s, name, when, do, once=True, on=EASY + NORMAL + HARD, every=0):
        """when: a list of conditions that must all hold, or a list of such lists where any one will do. every: seconds between checks."""
        s.scripts.append((name, when if when and isinstance(when[0], list) else [when], do, once, on, every))
    def presence(s, name, side, what, area):
        """Keeps the flag `name` true while `side` has any `what` (an object, or a KindOf in capitals) in the area. The game only looks
        again when somebody crosses the edge, so this has to be asked every frame, on its own: build() rejects any other use."""
        test = 'PLAYER_HAS_COMPARISON_UNIT_%s_IN_TRIGGER_AREA' % ('KIND' if what.isupper() else 'TYPE')
        s.script(name + ' yes', [(test, side, GE, 1, what, area)], [('SET_FLAG', name, True)], once=False)
        s.script(name + ' no', [(test, side, LE, 0, what, area)], [('SET_FLAG', name, False)], once=False)
    def say(s, label): return ('DISPLAY_TEXT', s.prefix + ':' + label)
    def caption(s, label, seconds): return ('SHOW_MILITARY_CAPTION', s.prefix + ':' + label, seconds * 1000)
    def popup(s, label): return ('INGAME_POPUP_MESSAGE', s.prefix + ':' + label, 30, 20, 400, False)

    def opening(s, view, start, then, look=5):
        """A look at a place, back to you, then the briefing. Needs the texts Opening and Briefing."""
        s.script('Start', [ALWAYS], [*start, ('RADAR_FORCE_ENABLE',), ('DISABLE_INPUT',), ('CAMERA_LETTERBOX_BEGIN',), s.caption('Opening', look + 2), camera(view, look), wait('Intro', look + 3)])
        s.script('Intro back', [after('Intro')], [camera('InitialCameraPosition', 3), wait('Intro done', 3.5)])
        s.script('Intro done', [after('Intro done')], [('CAMERA_LETTERBOX_END',), ('ENABLE_INPUT',), s.popup('Briefing'), *then])
    def spawn(s, units, team, where): return [('CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT', u, team, where) for u in units]
    def reveal(s, where, size): return ('MAP_REVEAL_PERMANENTLY_AT_WAYPOINT', where, float(size), s.you, 'See ' + where)
    def mine(s, unit): return owned(unit, s.you)
    def ending(s, message, then=()):
        """Lock the controls and say goodbye; the last script is up to the mission."""
        return [('DISABLE_INPUT',), ('CAMERA_LETTERBOX_BEGIN',), s.caption(message, 8), *then]
    def victory(s, timer): s.script('Victory', [after(timer)], [('CAMERA_LETTERBOX_END',), ('ENABLE_INPUT',), ('VICTORY',)])
    def lose(s, name, when, message): s.script(name, when, [s.caption(message, 5), wait('Defeat', 5)])
    def defeat(s): s.script('Defeat', [after('Defeat')], [('DEFEAT',)])

    def build(s, folder):
        """Write the mission's own folder into this folder."""
        maps = read_big(os.path.join(GAME, 'MapsZH.big')); m = mapkit.Map(maps[s.source + '.map']); t = mapkit.text; out_dir = os.path.join(folder, s.name)
        named = {o[1] for o in s.objects} | {a[1] for x in s.scripts for a in x[2] if a[0] == 'CREATE_NAMED_ON_TEAM_AT_WAYPOINT'}
        counters = {a[2] if a[0] in ('INCREMENT_COUNTER', 'DECREMENT_COUNTER') else a[1] for x in s.scripts for a in x[2] if a[0] in ('SET_COUNTER', 'INCREMENT_COUNTER', 'DECREMENT_COUNTER', 'SET_MILLISECOND_TIMER')}
        flags = {a[1] for x in s.scripts for a in x[2] if a[0] == 'SET_FLAG'}; known = catalog()
        def params(call):
            kinds = SIGNATURE[call[0]]; assert len(kinds) == len(call) - 1, call; out = b''
            for kind, v in zip(kinds, call[1:]):
                if kind == LABEL or (kind == STRING and v.startswith(s.prefix + ':')): assert v.split(':')[1] in s.text, v
                if kind == WAY: assert v in s.waypoints, v
                if kind == TEAM: assert v in s.teams or v == 'team' + s.you, v
                if kind == UNIT: assert v in named, v
                if kind == AREA: assert v in s.areas, v
                if kind == COUNTER: assert v in counters, call
                if kind == FLAG: assert v in flags, call
                if kind == OBJ: assert v in known, v
                if kind == SIDE: assert v in [s.you] + s.foes, v
                whole = isinstance(v, (int, bool)); out += struct.pack('<iif', kind, int(v) if whole else 0, v if isinstance(v, float) else 0.0) + t(v if isinstance(v, str) else '')
            # number 0 is never right for these, so the game looks each one up by name
            return struct.pack('<iIi', 0, m.id(call[0]) << 8 | mapkit.ASCII, len(kinds)) + out
        def pack(x):
            name, ways, do, once, on, every = x; body = t(name) + t('') * 3 + bytes([1, once, EASY in on, NORMAL in on, HARD in on, 0]) + struct.pack('<i', every)
            body += b''.join(m.pack_chunk('OrCondition', 1, b''.join(m.pack_chunk('Condition', 4, params(c)) for c in w)) for w in ways)
            return m.pack_chunk('Script', 2, body + b''.join(m.pack_chunk('ScriptAction', 2, params(a)) for a in do))
        assert len({x[0] for x in s.scripts}) == len(s.scripts)

        # players: nobody, civilians, you, them
        def player(name, faction, human=False, shown=None, enemies='', allies='', color=None):
            p = {'playerName': name, 'playerIsHuman': human, 'playerDisplayName': (mapkit.UNICODE, shown or name or 'Neutral'), 'playerFaction': faction, 'playerAllies': allies, 'playerEnemies': enemies}
            if color is not None: p['playerColor'] = color
            return p
        sides = [player('', ''), player('PlyrCivilian', 'FactionCivilian'), player(s.you, 'FactionChinaHackingGeneral', True, s.player_name, ' '.join(s.foes))]
        sides += [player(name, faction, False, shown, s.you, ' '.join(f for f in s.foes if f != name), color) for name, faction, shown, color in s.sides]
        teams = [{'teamName': 'team' + p['playerName'], 'teamOwner': p['playerName'], 'teamIsSingleton': True} for p in sides] + [{'teamName': n, 'teamOwner': owner, 'teamIsSingleton': True} for n, owner in s.teams.items()]
        lists = b''.join(m.pack_chunk('ScriptList', 1, b''.join(map(pack, s.scripts)) if p['playerName'] == s.you else b'') for p in sides)
        m.replace('SidesList', 3, struct.pack('<i', len(sides)) + b''.join(m.pack_dict(p) + struct.pack('<i', 0) for p in sides) + struct.pack('<i', len(teams)) + b''.join(map(m.pack_dict, teams)) + m.pack_chunk('PlayerScriptsList', 1, lists))

        # keep the land's own objects, minus skirmish waypoints and whatever stands where a building goes
        spots = [(x, y, s.clear.get(o, 75)) for _, _, o, x, y, _ in s.objects if is_building(o)]
        kept, removed = [], 0
        for o in m.objects():
            if 'waypointID' in o[6]: continue
            if o[0] in s.drop or (not o[5] & 0x1fe and not o[0].startswith('Amb_') and any(math.hypot(o[1] - x, o[2] - y) < r for x, y, r in spots)): assert 'Supply' not in o[0], o; removed += 1; continue
            kept.append(o)
        base = {'objectInitialHealth': 100, 'objectEnabled': True, 'objectIndestructible': False, 'objectUnsellable': False, 'objectPowered': True, 'objectRecruitableAI': True}
        for i, (name, (x, y)) in enumerate(s.waypoints.items(), 1):
            kept.append(['*Waypoints/Waypoint', float(x), float(y), 0.0, 0.0, 0, {**base, 'originalOwner': 'team', 'uniqueID': name, 'waypointID': i, 'waypointName': name, 'waypointPathLabel1': '', 'waypointPathLabel2': '', 'waypointPathLabel3': ''}])
        for i, (team, name, what, x, y, facing) in enumerate(s.objects, 1):
            assert what in known, what; assert team in s.teams or team in ['PlyrCivilian', s.you] + s.foes, team
            p = {**base, 'objectIndestructible': name in s.sturdy, 'objectUnsellable': name in s.sturdy or name in s.keep, 'originalOwner': team if team in s.teams else 'team' + team, 'uniqueID': '%s %d' % (what, 9000 + i)}
            if name: p['objectName'] = name
            kept.append([what, float(x), float(y), 0.0, math.radians(facing), 0, p])
        m.set_objects(kept); m.replace('WaypointsList', 1, struct.pack('<i', 0)); m.replace('WorldInfo', 1, m.pack_dict({'weather': int(s.snow), 'mapName': s.prefix + ':Title', 'compression': 0}))
        if s.areas:             # name: (x, y, radius), an eight-sided ring the scripts can watch
            ver, d = m.chunk('PolygonTriggers'); assert ver == 4, ver; n = struct.unpack_from('<i', d)[0]; more = b''
            for i, (name, (x, y, r)) in enumerate(s.areas.items()):
                more += t(name) + t('') + struct.pack('<iBBii', 900 + i, 0, 0, 0, 8) + b''.join(struct.pack('<3i', int(x + r * math.cos(k * math.pi / 4)), int(y + r * math.sin(k * math.pi / 4)), 0) for k in range(8))
            m.replace('PolygonTriggers', 4, struct.pack('<i', n + len(s.areas)) + d[4:] + more)
        if s.night: ver, d = m.chunk('GlobalLighting'); m.replace('GlobalLighting', ver, struct.pack('<i', 4) + d[4:])

        # with too little power defenses switch off, so check every side can run its own
        for side in s.foes:
            power = sum(energy(o, s.map_ini) for team, _, o, *_ in s.objects if s.teams.get(team, team) == side)
            assert power >= 0, (side, power)
        for name, ways, _, once, _, every in s.scripts:
            assert not any('TRIGGER_AREA' in c[0] for way in ways for c in way) or (len(ways[0]) == 1 and not once and not every), name + ': use presence()'
        # everything a script waits for you to own has to be something you can take
        for x in s.scripts:
            for c in sum(x[1], []):
                if c[0] == 'NAMED_OWNED_BY_PLAYER' and c[2] == s.you:
                    for o in s.objects:
                        if o[1] == c[1] and is_building(o[2]): assert 'CAPTURABLE' in kind_of(o[2], s.map_ini) and (not garrison(o[2]) or 'RemoveModule ' + garrison(o[2]) in s.map_ini), o

        # buildings need level ground
        w, h, b, high = m.heights()
        for x, y, r in spots:
            around = [high[(b + int(y + dy) // 10) * w + b + int(x + dx) // 10] for dx in range(-r // 2, r // 2 + 1, 10) for dy in range(-r // 2, r // 2 + 1, 10)]
            if max(around) - min(around) > 12: print('uneven ground at %d,%d: %d' % (x, y, max(around) - min(around)))
        os.makedirs(out_dir, exist_ok=True)
        def write(name, data): open(os.path.join(out_dir, name), 'wb').write(data)
        own = maps.get(s.source.rsplit('\\', 1)[0] + '\\map.ini', b'').rstrip()
        write(s.name + '.map', m.bytes()); write('map.ini', own + s.map_ini.replace('\n', '\r\n').encode()); write(s.name + '.tga', maps[s.source + '.tga'])
        write('map.str', '\r\n\r\n'.join('%s:%s\r\n"%s"\r\nEND' % (p, k, v) for p, d in ((s.prefix, s.text), ('OBJECT', s.object_names)) for k, v in d.items()).encode('latin-1') + b'\r\n')
        print('%s: %d scripts, %d objects added, %d props cleared -> %s' % (s.name, len(s.scripts), len(s.objects), removed, out_dir))

def is_building(o): return not any(w in o for w in BUILDING) and not o.startswith(('Amb_', 'Supply'))
_catalog = {}
def catalog():
    """Every object the game and the China Hacking General define, with its own text."""
    if not _catalog:
        for big in (os.path.join(GAME, 'INIZH.big'), hacking_general()):
            for name, data in read_big(big).items():
                if name.lower().startswith('data\\ini\\object\\'):
                    for o in re.finditer(r'^Object(?:Reskin)?[ \t]+(\S+).*?(?=^Object|\Z)', data.decode('latin-1').replace('\r\n', '\n'), re.M | re.S): _catalog[o.group(1)] = o.group(0)
    return _catalog
def setting(o, name, map_ini):
    """An object's own setting, as changed by the mission."""
    changed = re.search(r'^Object %s$.*?^End$' % re.escape(o), map_ini, re.M | re.S)
    for text in ([changed.group(0)] if changed else []) + [catalog()[o]]:
        found = re.search(r'^[ \t]*%s[ \t]*=[ \t]*([^;\n]*)' % name, text, re.M)
        if found: return found.group(1).strip()
    return ''
def own_power(*names):
    """Text for map.ini: defenses that change sides bring their own power, so they never drain yours."""
    return ''.join('\nObject %s\n  EnergyProduction = 0\nEnd\n' % n for n in names)
def garrison(o): return (re.findall(r'^[^;\n]*GarrisonContain[ \t]+(\S+)', catalog()[o], re.M) or [''])[0]
def energy(o, map_ini): return int(setting(o, 'EnergyProduction', map_ini) or 0)
def kind_of(o, map_ini): return setting(o, 'KindOf', map_ini).replace('IMMUNE_TO_CAPTURE', '')
def hacking_general():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'HackingGeneral', '!HackingGeneral.big')
    if not os.path.exists(p): import combine; combine.archive('HackingGeneral')
    return p
