"""Mission 3, Botnet: six factories make tanks for whoever controls them. Take them one by one, then unplug the server in the middle.
The land is Destruction Station. The enemy's attacks come from the factories it still has, so they thin out as you go."""
from missionkit import *

YOU, FOE = 'Hacker', 'Admin'
M = Mission('Botnet', 'maps\\destruction station\\destruction station', 'BOTNET', YOU, FOE)
M.sides = [(FOE, 'FactionBossGeneral', 'The Administrator', None)]

# ---- tuning -------------------------------------------------------------------------------------------
CASH = {EASY: 20000, NORMAL: 15000, HARD: 10000}
FIRST_RAID, RAID_EVERY = {EASY: 780, NORMAL: 540, HARD: 360}, {EASY: 360, NORMAL: 270, HARD: 180}
GIFT_EVERY, RETAKE = 75, 100          # seconds between free units; seconds until he tries to take a factory back
NODE_CASH = 2500
R, D, H, C, P, W = 'AmericaInfantryRanger', 'AmericaInfantryMissileDefender', 'AmericaVehicleHumvee', 'AmericaTankCrusader', 'AmericaTankPaladin', 'AmericaVehicleTomahawk'
E, G, S, K, T, Q, B = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLATankScorpion', 'GLATankMarauder', 'GLAVehicleTechnical', 'GLAVehicleQuadCannon', 'GLAVehicleRocketBuggy'
U, N, A, L, O, I = 'ChinaInfantryRedguard', 'ChinaInfantryTankHunter', 'ChinaTankBattleMaster', 'ChinaTankGattling', 'ChinaTankOverlord', 'ChinaVehicleInfernoCannon'
X = 'AmericaVehicleComanche'
# name: building, x, y, facing, free unit, how many of those you can have, his raiders with 0-1, 2-3 and 4-5 factories lost, guards
NODES = {
    'North':  ('ChinaWarFactory', 954, 3640, 0, A, 6, ([U, U], [A, U, U], [A, A, L]), [(U, 860, 3500), (U, 1040, 3500), (N, 950, 3480), (L, 1100, 3560)], [('ChinaGattlingCannon', 820, 3460), ('ChinaBunker', 1060, 3440)]),
    'South':  ('GLAArmsDealer', 498, 800, 0, S, 6, ([T, E], [S, S, G], [S, S, B]), [(E, 400, 960), (E, 600, 960), (G, 500, 980), (T, 620, 900)], [('GLAStingerSite', 380, 1000), ('GLATunnelNetwork', 640, 1020)]),
    'Lab':    ('AmericaWarFactory', 1906, 480, 0, C, 6, ([H, R], [C, H, D], [C, C, W]), [(C, 1760, 480), (H, 1780, 600), (D, 1800, 560), (D, 1880, 640), (R, 1960, 640)], [('AmericaPatriotBattery', 1680, 440), ('AmericaPatriotBattery', 1860, 720)]),
    'Forge':  ('Tank_ChinaWarFactory', 2362, 3720, 0, O, 3, ([A], [A, A], [O, L]), [(A, 2220, 3620), (A, 2300, 3560), (L, 2440, 3560), (N, 2260, 3540), (N, 2400, 3520), (U, 2180, 3560)], [('ChinaGattlingCannon', 2140, 3700), ('ChinaGattlingCannon', 2480, 3480), ('ChinaBunker', 2280, 3440)]),
    'Hangar': ('AmericaAirfield', 3289, 480, 0, X, 4, ([R, D], [X], [X, X]), [(C, 3140, 600), (C, 3400, 640), (H, 3200, 680), (D, 3260, 680), (D, 3320, 700), (R, 3360, 700)], [('AmericaPatriotBattery', 3060, 520), ('AmericaPatriotBattery', 3480, 660), ('AmericaPatriotBattery', 3260, 780)]),
    'Bazaar': ('Chem_GLAArmsDealer', 3703, 3200, 0, K, 5, ([B], [K, Q], [K, K, B]), [(K, 3560, 3180), (K, 3700, 3020), (Q, 3600, 3060), (G, 3560, 3080), (G, 3640, 3000), (E, 3760, 3000), (E, 3540, 3260)], [('GLAStingerSite', 3500, 3300), ('GLAStingerSite', 3600, 2960), ('GLATunnelNetwork', 3820, 2980)])}
# each factory also powers one group of defenses around the server, and they change sides with it
YARD = {'North': [('Boss_PatriotBattery', 2020, 2400), ('Boss_GattlingCannon', 2110, 2460)], 'South': [('Boss_PatriotBattery', 1960, 1980), ('Boss_GattlingCannon', 2080, 1900)], 'Lab': [('Boss_PatriotBattery', 2230, 1780), ('Boss_GattlingCannon', 2350, 1760)],
        'Forge': [('Boss_PatriotBattery', 2260, 2490), ('Boss_GattlingCannon', 2380, 2400)], 'Hangar': [('Boss_PatriotBattery', 2480, 1840), ('Boss_GattlingCannon', 2560, 1900)], 'Bazaar': [('Boss_PatriotBattery', 2580, 2200), ('Boss_GattlingCannon', 2560, 2080)]}

M.waypoints = dict(InitialCameraPosition=(518, 2271), Player_1_Start=(518, 2271), Yard=(2230, 2130), YardView=(2260, 2080), RetakeSpawn=(2300, 1900), **{n: v[1:3] for n, v in NODES.items()}, **{n + 'Door': (v[1] - 20, v[2] - 150 if v[2] > 2000 else v[2] + 170) for n, v in NODES.items()})
DOZER, LOTUS, KIDDIE, GUARD, HUNTER = 'Hack_ChinaVehicleDozer', 'Hack_ChinaInfantryBlackLotus', 'Hack_ChinaInfantryHacker', 'Hack_ChinaInfantryRedguard', 'Hack_ChinaInfantryTankHunter'
M.objects = [
    (YOU, '', 'Hack_ChinaCommandCenter', 480, 2300, 0), (YOU, 'ZeroDay', LOTUS, 660, 2280, 0), (YOU, '', DOZER, 640, 2360, 0), (YOU, '', DOZER, 640, 2200, 0), (YOU, '', KIDDIE, 680, 2320, 0), (YOU, '', KIDDIE, 680, 2240, 0),
    (YOU, '', GUARD, 720, 2320, 0), (YOU, '', GUARD, 720, 2280, 0), (YOU, '', GUARD, 720, 2240, 0), (YOU, '', HUNTER, 750, 2300, 0), (YOU, '', HUNTER, 750, 2260, 0),
    *[(FOE, n, v[0], v[1], v[2], v[3]) for n, v in NODES.items()],
    *[(n + 'Guards', '', what, x, y, 270 if y > 2000 else 90) for n, v in NODES.items() for what, x, y in v[7] + v[8]],
    *[(n + 'Yard', '', what, x, y, 0) for n, group in YARD.items() for what, x, y in group],
    ('Core', 'Server', 'ChinaInternetCenter', 2230, 2130, 0), *[('Core', '', 'Boss_PowerPlant', x, y, 0) for x in (2170, 2240) for y in (2290, 2350)], *[('Core', '', 'Boss_PowerPlant', x, y, 0) for x in (2060, 2130) for y in (2030, 2090)],
    *[('CoreGuards', '', what, x, y, 180) for what, x, y in ((O, 2120, 2180), (O, 2330, 2060), (P, 2180, 1960), (P, 2340, 2230), (Q, 2280, 1990), (K, 2090, 2250), (D, 2150, 1990), (D, 2320, 2140), (N, 2160, 2240), (N, 2250, 1960), (G, 2300, 2250))],
    # generators for the captured-later American and Chinese outposts
    ('LabGuards', '', 'AmericaPowerPlant', 2060, 380, 0), ('LabGuards', '', 'AmericaPowerPlant', 2060, 460, 0), ('HangarGuards', '', 'AmericaPowerPlant', 3480, 400, 0), ('HangarGuards', '', 'AmericaPowerPlant', 3550, 400, 0), ('HangarGuards', '', 'AmericaPowerPlant', 3620, 400, 0),
    ('NorthGuards', '', 'ChinaPowerPlant', 760, 3640, 0), ('ForgeGuards', '', 'ChinaPowerPlant', 2560, 3760, 0)]
M.map_ini = '''
Object ChinaInternetCenter
  DisplayName = OBJECT:BotnetServer
  KindOf = PRELOAD STRUCTURE SELECTABLE IMMOBILE SCORE CAPTURABLE MP_COUNT_FOR_VICTORY FS_INTERNET_CENTER
End
''' + own_power('Boss_PatriotBattery', 'Boss_GattlingCannon', 'AmericaPatriotBattery', 'ChinaGattlingCannon')
M.sturdy = set(NODES) | {'Server'}
M.clear = {'Hack_ChinaCommandCenter': 110, 'AmericaAirfield': 120, 'ChinaInternetCenter': 90, 'Boss_PatriotBattery': 35, 'Boss_GattlingCannon': 35, 'Boss_PowerPlant': 45, 'AmericaPatriotBattery': 40, 'ChinaGattlingCannon': 40, 'GLAStingerSite': 40, 'GLATunnelNetwork': 45, 'ChinaBunker': 50}
M.teams = dict.fromkeys(['Raiders', 'Core', 'CoreGuards'] + [n + x for n in NODES for x in ('Guards', 'Yard', 'Retake')], FOE)
M.areas = {n + 'Area': (v[1], v[2], 230) for n, v in NODES.items()}

# ---- text ---------------------------------------------------------------------------------------------
M.text = {
    'Title': 'Botnet',
    'Opening': 'BOTNET\\nThe Administrator, private network, 0600 hours',
    'Briefing': 'Cyber Command is gone. The man who built their firewall is not. He calls himself The Administrator, and he runs six factories by remote control.\\n\\nObjective: capture all six. Each one sends its owner free units for as long as they own it. Right now that is him.\\n\\nFor every factory we take, one group of defenses around his server starts working for us.',
    'Hint': 'Hint: the factories in the north and south are the weakest. He knows where we are, but his first attack is a while away.',
    'Left': 'Factories left to capture',
    'North': 'BOT ACQUIRED: NORTH PLANT\\nBattlemasters, free of charge.', 'South': 'BOT ACQUIRED: SOUTH GARAGE\\nScorpions, slightly used.', 'Lab': 'BOT ACQUIRED: THE LAB\\nCrusaders. Keyboard not included.',
    'Forge': 'BOT ACQUIRED: THE FORGE\\nOverlords. Yes, really.', 'Hangar': 'BOT ACQUIRED: THE HANGAR\\nComanches, now with a new admin password.', 'Bazaar': 'BOT ACQUIRED: THE BAZAAR\\nMarauders, no questions asked.',
    'Paid': '$2,500 for the factory. A group of defenses around his server just changed sides.',
    'Raid': 'The Administrator is sending his bots at us.', 'Retake': 'He wants his factory back. Expect a visit.', 'Lost': 'A factory was hacked back! Clear his units out and capture it again.',
    'Locked': 'ACCESS DENIED. His server stays locked while any factory still answers to him.',
    'Open1': 'BOTNET COMPLETE\\nSix factories, one owner. His server is wide open.',
    'Open2': 'Objective: capture the server in the walled yard at the center of the map. It is built to last, so bring everything.',
    'LastStand': 'He has noticed. Everything he has left is coming out of the yard.',
    'Final1': 'CONNECTION TAKEN OVER\\nThe Administrator has been removed from his own network.',
    'Final2': 'His last message: You have the bots. I have three armies. See you at the uplink.',
    'LostAll': 'MISSION FAILED\\nOur last machine has gone offline.'}

# ---- scripts ------------------------------------------------------------------------------------------
script, say, caption, popup, mine, theirs = M.script, M.say, M.caption, M.popup, M.mine, lambda u: owned(u, FOE)
playing = flag('Won', False)
M.opening('YardView', [('PLAYER_ADD_RANKLEVEL', YOU, 1), ('SET_COUNTER', 'Left', 6), ('SET_COUNTER', 'Lost', 0), ('MUSIC_SET_TRACK', 'Game_CHI_04', True, True), M.reveal('Yard', 300)],
          [('NAMED_FLASH', 'ZeroDay', 6), ('DISPLAY_COUNTER', 'Left', 'BOTNET:Left'), wait('Gifts', GIFT_EVERY), wait('Hint', 40), *[x for n in NODES for x in (M.reveal(n, 130), ('OBJECT_CREATE_RADAR_EVENT', n, 3))]])
for level in CASH: script('Cash ' + level, [ALWAYS], [('PLAYER_SET_MONEY', YOU, CASH[level]), wait('Raid', FIRST_RAID[level])], on=level)
script('Hint', [after('Hint'), count('Left', EQ, 6)], [say('Hint')])

for n, v in NODES.items():
    door, area = n + 'Door', n + 'Area'
    # taken: the first time also pays, and brings one attempt to take it back
    script(n + ' first', [mine(n)], [caption(n, 7), ('PLAYER_GIVE_MONEY', YOU, NODE_CASH), ('TEAM_TRANSFER_TO_PLAYER', n + 'Guards', YOU), ('TEAM_TRANSFER_TO_PLAYER', n + 'Yard', YOU), ('INCREMENT_COUNTER', 1, 'Lost'), wait(n + ' paid', 8), wait(n + ' retake', RETAKE)])
    script(n + ' paid', [after(n + ' paid')], [say('Paid')])
    script(n + ' ours', [mine(n), flag(n, False)], [('SET_FLAG', n, True), ('DECREMENT_COUNTER', 1, 'Left')], once=False)
    script(n + ' retake', [after(n + ' retake'), playing, flag('Open', False)], [say('Retake'), *M.spawn([C, S, A, U, U, G], n + 'Retake', 'RetakeSpawn'), ('MOVE_TEAM_TO', n + 'Retake', door)])
    M.presence(n + ' attacked', FOE, 'CAN_ATTACK', area); M.presence(n + ' defended', YOU, 'CAN_ATTACK', area)
    script(n + ' hacked back', [mine(n), playing, flag(n + ' attacked'), flag(n + ' defended', False)],
           [('NAMED_TRANSFER_OWNERSHIP_PLAYER', n, FOE), ('SET_FLAG', n, False), ('INCREMENT_COUNTER', 1, 'Left'), say('Lost')], once=False, every=3)
    # whoever owns it gets the units
    script(n + ' gift', [after('Gifts'), mine(n), ('PLAYER_HAS_OBJECT_COMPARISON', YOU, LT, v[5], v[4])], M.spawn([v[4]], 'team' + YOU, door), once=False)
    for i, units in enumerate(v[6]): script('%s raid %d' % (n, i), [after('Raid'), theirs(n), playing, count('Lost', GE, i * 2), count('Lost', LE, i * 2 + 1)], M.spawn(units, 'Raiders', door), once=False)
script('Gifts again', [after('Gifts')], [wait('Gifts', GIFT_EVERY)], once=False)
script('Raid go', [after('Raid'), count('Left', GE, 1), playing], [say('Raid'), ('TEAM_HUNT', 'Raiders')], once=False)
for level in RAID_EVERY: script('Raid again ' + level, [after('Raid')], [wait('Raid', RAID_EVERY[level])], once=False, on=level)

# the server
script('Locked out', [mine('Server'), flag('Open', False)], [('NAMED_TRANSFER_OWNERSHIP_PLAYER', 'Server', FOE), caption('Locked', 6)], once=False)
script('Open', [count('Left', LE, 0)], [('SET_FLAG', 'Open', True), ('HIDE_COUNTER', 'Left'), wait('Open', 9), wait('Last stand', 60), M.reveal('YardView', 600)])
script('Open orders', [after('Open'), playing], [caption('Open1', 7), popup('Open2'), ('OBJECT_CREATE_RADAR_EVENT', 'Server', 3), ('NAMED_FLASH', 'Server', 10)])
script('Last stand', [after('Last stand'), playing], [say('LastStand'), *M.spawn([O, P, P, K, K, A, A, L, Q, D, D, N, N], 'Raiders', 'RetakeSpawn'), ('TEAM_HUNT', 'Raiders')])
script('Won', [mine('Server'), flag('Open')], M.ending('Final1', [('SET_FLAG', 'Won', True), camera('YardView', 2), ('TEAM_TRANSFER_TO_PLAYER', 'Core', YOU), ('TEAM_TRANSFER_TO_PLAYER', 'CoreGuards', YOU), wait('Message', 9)]))
script('Message', [after('Message')], [('PLAYER_KILL', FOE), caption('Final2', 7), wait('Victory', 9)])
M.victory('Victory')
M.lose('All lost', [('PLAYER_HAS_N_OR_FEWER_FACTION_BUILDINGS', YOU, 0), flag('Won', False)], 'LostAll')
M.defeat()
M.object_names = {'BotnetServer': 'Botnet Server'}
