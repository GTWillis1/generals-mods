"""Mission 4, Blackout: guard a satellite uplink through five transmissions. Each one starts only when Zero Day walks up to it,
so there is as much time to build as you like. The land is Hostile Dawn, at night."""
from missionkit import *

YOU, FOE = 'Hacker', 'Coalition'
M = Mission('Blackout', 'maps\\hostile dawn\\hostile dawn', 'BLACKOUT', YOU, FOE); M.night = True
M.sides = [(FOE, 'FactionBossGeneral', 'The Coalition', None)]

# ---- tuning -------------------------------------------------------------------------------------------
CASH, PAY = {EASY: 25000, NORMAL: 20000, HARD: 15000}, {EASY: 8000, NORMAL: 6000, HARD: 4000}
GIVE_UP = 300                         # if stragglers get lost, the transmission still counts after this many seconds
R, D, H, C, P, W = 'AmericaInfantryRanger', 'AmericaInfantryMissileDefender', 'AmericaVehicleHumvee', 'AmericaTankCrusader', 'AmericaTankPaladin', 'AmericaVehicleTomahawk'
E, G, S, K, T, Q, B, Y, Z, F = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLATankScorpion', 'GLATankMarauder', 'GLAVehicleTechnical', 'GLAVehicleQuadCannon', 'GLAVehicleRocketBuggy', 'GLAVehicleBombTruck', 'GLAInfantryTerrorist', 'GLAVehicleToxinTruck'
U, N, A, L, O, I, J = 'ChinaInfantryRedguard', 'ChinaInfantryTankHunter', 'ChinaTankBattleMaster', 'ChinaTankGattling', 'ChinaTankOverlord', 'ChinaVehicleInfernoCannon', 'ChinaTankDragon'
X = 'AmericaVehicleComanche'
# five transmissions, each a list of (seconds in, where from, units, what has to be standing for them to come)
PACKETS = [
    [(5, 'Center', [H, H, R, R, R, R], ''), (50, 'Center', [C, C, H, R, R, D], '')],
    [(5, 'North', [T, T, E, E, E, E, G], ''), (40, 'North', [S, S, S, Q, E, E, G, G], ''), (80, 'Center', [Y, Z, Z, Z, K, B], ''), (110, 'North', [K, S, S, F, G, G], '')],
    [(5, 'East', [C, C, H, H, D, D], ''), (35, 'Sky', [X, X, X], 'AirBase'), (70, 'Center', [P, C, C, W, R, R, D], ''), (110, 'Sky', [X, X, X], 'AirBase'), (120, 'East', [P, P, W, H, D, D], '')],
    [(5, 'Center', [A, A, A, L, U, U, U, N, N], 'TankWorks'), (45, 'North', [J, J, U, U, U, U, N, N], ''), (80, 'East', [O, L, A, A, N, N], 'TankWorks'), (120, 'Center', [O, O, I, I, L, U, U], 'TankWorks')],
    [(5, 'North', [K, K, S, S, Q, B, G, G, E, E], ''), (20, 'East', [P, P, C, C, W, H, D, D], ''), (35, 'Sky', [X, X, X, X], 'AirBase'), (60, 'Center', [O, A, A, L, I, N, N, U, U], 'TankWorks'), (100, 'North', [Y, Y, Z, Z, Z, K, K, F], ''), (120, 'East', [P, P, P, W, W, D, D, D], ''), (160, 'Center', [O, O, O, L, L, K, K, P, P, N, N], ''), (165, 'Sky', [X, X, X, X], 'AirBase')]]
EXTRA = {'Center': [C, C, D], 'North': [K, Q, G], 'East': [P, H, D], 'Sky': [X]}        # added on Hard

# ---- the map ------------------------------------------------------------------------------------------
DOZER, LOTUS, KIDDIE, GUARD, HUNTER = 'Hack_ChinaVehicleDozer', 'Hack_ChinaInfantryBlackLotus', 'Hack_ChinaInfantryHacker', 'Hack_ChinaInfantryRedguard', 'Hack_ChinaInfantryTankHunter'
M.waypoints = dict(InitialCameraPosition=(600, 800), Player_1_Start=(600, 800), Uplink=(720, 620), Center=(1800, 2250), North=(150, 2650), East=(2650, 1000), Sky=(3300, 3300), CityView=(2500, 2700), Plateau=(2700, 2900))
M.objects = [
    (YOU, 'Dish', 'ChinaInternetCenter', 720, 620, 0), (YOU, '', 'Hack_ChinaCommandCenter', 420, 1000, 0), (YOU, '', 'Hack_ChinaPowerPlant', 200, 700, 0), (YOU, '', 'Hack_ChinaBarracks', 520, 420, 0),
    (YOU, '', 'Hack_ChinaGattlingCannon', 980, 980, 0), (YOU, '', 'Hack_ChinaGattlingCannon', 900, 1600, 0),
    (YOU, 'ZeroDay', LOTUS, 520, 760, 0), (YOU, '', DOZER, 460, 800, 0), (YOU, '', DOZER, 460, 720, 0), *[(YOU, '', KIDDIE, 560, y, 0) for y in (720, 760, 800)],
    *[(YOU, '', GUARD, 960, y, 0) for y in (1500, 1540, 1580)], *[(YOU, '', HUNTER, 930, y, 0) for y in (1520, 1560)], *[(YOU, '', GUARD, x, 960, 0) for x in (1080, 1120)], (YOU, '', 'Hack_ChinaTankBattleMaster', 1100, 860, 0), (YOU, '', 'Hack_ChinaTankBattleMaster', 1160, 860, 0),
    # two optional targets on the far plateau
    ('Air', 'AirBase', 'AmericaAirfield', 2300, 3180, 0), *[('Air', '', 'AmericaPowerPlant', x, 3380, 0) for x in (2160, 2240, 2320)], *[('Air', '', 'AmericaPatriotBattery', x, y, 225) for x, y in ((2080, 2960), (2400, 2920), (2020, 3180))],
    *[('AirGuards', '', what, x, y, 225) for what, x, y in ((C, 2160, 2900), (C, 2300, 2880), (H, 2050, 3060), (D, 2200, 2940), (D, 2280, 2960), (R, 2120, 3020), (R, 2360, 3000))],
    ('Works', 'TankWorks', 'ChinaWarFactory', 3080, 1900, 0), ('Works', '', 'ChinaPowerPlant', 3300, 2060, 0), *[('Works', '', 'ChinaGattlingCannon', x, y, 180) for x, y in ((2800, 1800), (2820, 2040), (3000, 1660))],
    *[('WorksGuards', '', what, x, y, 180) for what, x, y in ((A, 2860, 1920), (A, 2900, 1780), (L, 2880, 2100), (U, 2780, 1880), (U, 2780, 1940), (N, 2820, 1880), (N, 2840, 1960), (O, 2960, 1960))]]
M.map_ini = '''
Object ChinaInternetCenter
  DisplayName = OBJECT:SatelliteUplink
  ReplaceModule ModuleTag_08
    Body = StructureBody ModuleTag_08_Uplink
      MaxHealth = 6000.0
      InitialHealth = 6000.0
    End
  End
End
''' + own_power('AmericaPatriotBattery', 'ChinaGattlingCannon')
M.object_names = {'SatelliteUplink': 'Satellite Uplink'}
M.keep = {'Dish'}
M.clear = {'Hack_ChinaCommandCenter': 110, 'AmericaAirfield': 120, 'ChinaInternetCenter': 90, 'AmericaPatriotBattery': 40, 'ChinaGattlingCannon': 40, 'Hack_ChinaGattlingCannon': 40, 'AmericaPowerPlant': 45}
M.teams = dict.fromkeys(['Attackers', 'Air', 'AirGuards', 'Works', 'WorksGuards'], FOE)
M.areas = {'Desk': (720, 620, 160)}

# ---- text ---------------------------------------------------------------------------------------------
M.text = {
    'Title': 'Blackout',
    'Opening': 'BLACKOUT\\nSatellite uplink, somewhere quiet, 0130 hours',
    'Briefing': 'The Administrator sold his talents to a coalition of three armies. So we are switching off their lights. All of them.\\n\\nThe virus goes out through this uplink in five transmissions. Each one starts when Zero Day stands next to the uplink. Until then nobody knows we are here.\\n\\nThere is no hurry. Build, dig in, and send her over when you are ready.',
    'NextTitle': 'Transmission sent',
    'Next1': 'Transmission 1 of 5. Expect a light American patrol from the center of the valley.\\n\\nIf Zero Day dies, train another one at the Barracks once you have a Propaganda Center.',
    'Next2': 'Transmission 2 of 5. The GLA has noticed. Expect technicals, bomb trucks and tanks, mostly from the valley in the north.',
    'Next3': 'Transmission 3 of 5. American armor from the east, and Comanches from above. Bring anti-air.\\n\\nOptional: the helicopters fly from an Airfield on the far plateau, in the northeast. No Airfield, no helicopters.',
    'Next4': 'Transmission 4 of 5. Chinese loyalists: Dragon Tanks, Inferno Cannons and Overlords.\\n\\nOptional: most of their tanks come from a War Factory in the east. Take it out and they walk.',
    'Next5': 'Transmission 5 of 5, the big one. Everyone, from every side, all at once.\\n\\nTake all the time you want before this one.',
    'Go1': 'TRANSMITTING 1 OF 5\\nThey can hear us now.', 'Go2': 'TRANSMITTING 2 OF 5\\nIncoming from the north.', 'Go3': 'TRANSMITTING 3 OF 5\\nWatch the sky.', 'Go4': 'TRANSMITTING 4 OF 5\\nHeavy armor on the way.', 'Go5': 'TRANSMITTING 5 OF 5\\nAll of them. All at once.',
    'Sent1': 'TRANSMISSION 1 SENT\\nTraffic lights are failing in four countries.', 'Sent2': 'TRANSMISSION 2 SENT\\nThe GLA has lost its e-mail. Morale is up.', 'Sent3': 'TRANSMISSION 3 SENT\\nCoalition radar now shows only cat pictures.', 'Sent4': 'TRANSMISSION 4 SENT\\nThe launch codes are gone. One more to go.',
    'Progress': 'Upload finished (%)',
    'NoAir': 'The Airfield is out of action. No more helicopters.', 'NoWorks': 'The War Factory is out of action. The loyalists will have to walk.',
    'Hurt': 'Warning: the uplink is badly damaged. Have a dozer repair it.',
    'Final1': 'UPLOAD COMPLETE\\nSay good night.',
    'Final2': 'BLACKOUT\\nEvery light from here to the coast just went out.',
    'LostDish': 'MISSION FAILED\\nThe uplink is gone, and the virus with it.'}

# ---- scripts ------------------------------------------------------------------------------------------
script, say, caption, popup, mine, theirs = M.script, M.say, M.caption, M.popup, M.mine, lambda u: owned(u, FOE)
M.presence('At the uplink', YOU, LOTUS, 'Desk')
M.opening('Uplink', [('PLAYER_ADD_RANKLEVEL', YOU, 1), ('SET_COUNTER', 'Packet', 1), ('SET_COUNTER', 'Progress', 0), ('MUSIC_SET_TRACK', 'Game_CHI_07', True, True), ('SET_FLAG', 'Sending', False), ('SET_FLAG', 'Ready', False)],
          [('NAMED_FLASH', 'Dish', 8), ('DISPLAY_COUNTER', 'Progress', 'BLACKOUT:Progress'), wait('Next', 3)])
for level in CASH: script('Cash ' + level, [ALWAYS], [('PLAYER_SET_MONEY', YOU, CASH[level])], on=level)

# Zero Day has to walk up to it: standing there from the last transmission does not count
script('Step back', [flag('Sending', False), flag('Told'), flag('At the uplink', False)], [('SET_FLAG', 'Ready', True)], once=False)
for i, waves in enumerate(PACKETS, 1):
    script('Next %d' % i, [after('Next'), count('Packet', EQ, i)], [popup('Next%d' % i), ('SET_FLAG', 'Told', True)])
    script('Go %d' % i, [flag('Ready'), flag('Sending', False), count('Packet', EQ, i), flag('At the uplink')],
           [('SET_FLAG', 'Sending', True), ('SET_FLAG', 'Ready', False), ('SET_FLAG', 'Told', False), ('SET_FLAG', 'All out', False), caption('Go%d' % i, 6), *[wait('P%dW%d' % (i, k), s) for k, (s, *_) in enumerate(waves)], wait('Rally', 15), wait('Give up', waves[-1][0] + GIVE_UP)])
    for k, (seconds, where, units, need) in enumerate(waves):
        timer = 'P%dW%d' % (i, k); when = [after(timer)] + ([theirs(need)] if need else [])
        for level, some in ((EASY, units[:max(1, round(len(units) * 0.65))]), (NORMAL, units), (HARD, units + EXTRA[where])): script(timer + ' ' + level, when, M.spawn(some, 'Attackers', where), on=level)
        script(timer + ' go', [after(timer)], [('TEAM_HUNT', 'Attackers')] + ([('SET_FLAG', 'All out', True)] if k == len(waves) - 1 else []))
    script('Beaten %d' % i, [[flag('Sending'), count('Packet', EQ, i), flag('All out'), ('TEAM_DESTROYED', 'Attackers')], [flag('Sending'), count('Packet', EQ, i), after('Give up')]],
           [('SET_FLAG', 'Sending', False), ('SET_COUNTER', 'Packet', i + 1), ('SET_COUNTER', 'Progress', i * 20), ('STOP_TIMER', 'Give up')] + ([caption('Sent%d' % i, 7), wait('Next', 10), wait('Paid', 1)] if i < 5 else [('SET_FLAG', 'Won', True), wait('Ending', 3)]), every=1)
    if i in (2, 4): script('Promotion %d' % i, [count('Packet', EQ, i + 1)], [('PLAYER_ADD_RANKLEVEL', YOU, 1)])
script('Rally', [after('Rally'), flag('Sending')], [('TEAM_HUNT', 'Attackers'), wait('Rally', 15)], once=False)      # nobody stops halfway
for level in PAY: script('Pay ' + level, [after('Paid')], [('PLAYER_GIVE_MONEY', YOU, PAY[level]), ('STOP_TIMER', 'Paid')], once=False, on=level)

# optional targets
script('See the airfield', [flag('Told'), count('Packet', GE, 3)], [M.reveal('Plateau', 100), ('OBJECT_CREATE_RADAR_EVENT', 'AirBase', 3)])
script('See the works', [flag('Told'), count('Packet', GE, 4)], [('OBJECT_CREATE_RADAR_EVENT', 'TankWorks', 3)])
script('No air', [[('NAMED_DESTROYED', 'AirBase')], [mine('AirBase')]], [say('NoAir')])
script('No works', [[('NAMED_DESTROYED', 'TankWorks')], [mine('TankWorks')]], [say('NoWorks')])
script('Hurt', [('UNIT_HEALTH', 'Dish', LE, 40), flag('Won', False)], [say('Hurt')])

# lights out
script('Ending', [after('Ending')], M.ending('Final1', [('HIDE_COUNTER', 'Progress'), ('PLAYER_ADD_RANKLEVEL', YOU, 1), camera('CityView', 6), wait('Dark', 8)]))
script('Dark', [after('Dark')], [('CAMERA_FADE_MULTIPLY', 1.0, 0.0, 45, 210, 30), ('SCREEN_SHAKE', 2), caption('Final2', 7), ('PLAYER_KILL', FOE), wait('Victory', 10)])
M.victory('Victory')
M.lose('Uplink lost', [('NAMED_DESTROYED', 'Dish'), flag('Won', False)], 'LostDish')
M.defeat()
