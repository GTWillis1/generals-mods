"""Mission 5, Kernel Panic: three fortresses, three superweapons whose launch codes only you still have, and one bunker that
nothing else can crack. Take them in any order. The land is Golden Oasis."""
from missionkit import *

YOU, ADMIN, USA, GLA, CHINA = 'Hacker', 'Admin', 'Coalition', 'Cell', 'Loyalists'
M = Mission('Kernel Panic', 'maps\\golden oasis\\golden oasis', 'KERNEL', YOU, [ADMIN, USA, GLA, CHINA])
rgb = lambda r, g, b: (0xff << 24 | r << 16 | g << 8 | b) - 2 ** 32
M.sides = [(ADMIN, 'FactionBossGeneral', 'The Administrator', rgb(170, 70, 255)), (USA, 'FactionAmerica', 'American Coalition', rgb(60, 110, 255)), (GLA, 'FactionGLA', 'GLA Cell', rgb(40, 190, 60)), (CHINA, 'FactionChina', 'Chinese Loyalists', rgb(255, 160, 0))]

# ---- tuning -------------------------------------------------------------------------------------------
CASH = {EASY: 30000, NORMAL: 20000, HARD: 15000}
FIRST_RAID, RAID_EVERY = {EASY: 780, NORMAL: 540, HARD: 390}, {EASY: 400, NORMAL: 300, HARD: 200}
FORT_CASH = 5000
R, D, H, C, P, W, X = 'AmericaInfantryRanger', 'AmericaInfantryMissileDefender', 'AmericaVehicleHumvee', 'AmericaTankCrusader', 'AmericaTankPaladin', 'AmericaVehicleTomahawk', 'AmericaVehicleComanche'
E, G, S, K, T, Q, B, V = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLATankScorpion', 'GLATankMarauder', 'GLAVehicleTechnical', 'GLAVehicleQuadCannon', 'GLAVehicleRocketBuggy', 'GLAVehicleScudLauncher'
U, N, A, L, O, I, J = 'ChinaInfantryRedguard', 'ChinaInfantryTankHunter', 'ChinaTankBattleMaster', 'ChinaTankGattling', 'ChinaTankOverlord', 'ChinaVehicleInfernoCannon', 'ChinaTankDragon'
# side: weapon's name and building, its power, war factory, raids with 0, 1 and 2 weapons lost, where raids gather
FORTS = {
    USA: ('Cannon', 'AmericaParticleCannonUplink', 'SuperweaponParticleUplinkCannon', 'WestFactory', ([H, H, R, R], [C, C, H, D, D], [P, P, C, W, X, X, D]), 'WestGate'),
    GLA: ('Scud', 'GLAScudStorm', 'SuperweaponScudStorm', 'NorthFactory', ([T, T, E, E, E], [S, S, S, Q, G, G], [K, K, K, S, V, B, G, G]), 'NorthGate'),
    CHINA: ('Nuke', 'ChinaNuclearMissileLauncher', 'SuperweaponNeutronMissile', 'EastFactory', ([A, U, U, U], [A, A, L, N, N], [O, O, L, I, A, N, N]), 'EastGate')}

# ---- the map ------------------------------------------------------------------------------------------
M.waypoints = dict(InitialCameraPosition=(2076, 680), Player_1_Start=(2076, 680), Kernel=(1790, 2260), KernelView=(1800, 2230), WestGate=(980, 2250), NorthGate=(2250, 3100), EastGate=(3300, 2150), Cannon=(330, 2760), Scud=(2120, 3780), Nuke=(3880, 1720), SafeModeA=(1650, 2060), SafeModeB=(2100, 2300))
DOZER, LOTUS, KIDDIE, GUARD, HUNTER = 'Hack_ChinaVehicleDozer', 'Hack_ChinaInfantryBlackLotus', 'Hack_ChinaInfantryHacker', 'Hack_ChinaInfantryRedguard', 'Hack_ChinaInfantryTankHunter'
def group(team, facing, *things): return [(team, '', what, x, y, facing) for what, spots in things for x, y in spots]
M.objects = [
    (YOU, '', 'Hack_ChinaCommandCenter', 2076, 640, 0), (YOU, '', 'Hack_ChinaPowerPlant', 1880, 420, 0), (YOU, 'ZeroDay', LOTUS, 2260, 760, 90), (YOU, '', DOZER, 2220, 620, 0), (YOU, '', DOZER, 2220, 680, 0), (YOU, '', DOZER, 2220, 560, 0),
    *group(YOU, 90, (KIDDIE, [(2300, 720), (2340, 720), (2380, 720)]), (GUARD, [(2060, 900), (2100, 900), (2140, 900)]), (HUNTER, [(2080, 940), (2120, 940)]), ('Hack_ChinaTankBattleMaster', [(1960, 920), (2220, 920)])),
    # the Kernel, in the valley
    ('KernelTeam', 'Kernel', 'Boss_CommandCenter', 1790, 2260, 0), *group('KernelTeam', 270, ('Boss_PatriotBattery', [(1620, 2120), (1960, 2300), (1720, 2100)]), ('Boss_GattlingCannon', [(1660, 2200), (1840, 2110), (1960, 2210)]), ('Boss_PowerPlant', [(2040, 2180), (2100, 2180)])),
    *group('KernelGuards', 270, (O, [(1700, 2060), (1860, 2040)]), (P, [(1780, 2080), (1940, 2140)]), (K, [(1640, 2060), (2000, 2100)]), (L, [(1740, 2150)]), (Q, [(1900, 2170)]), (N, [(1680, 2130), (1800, 2140), (1880, 2100)]), (D, [(1700, 2170), (1820, 2060)])),
    # west: the Americans and their Particle Cannon
    ('West', 'Cannon', 'AmericaParticleCannonUplink', 330, 2760, 0), ('West', 'WestFactory', 'AmericaWarFactory', 640, 2400, 0), ('West', '', 'AmericaCommandCenter', 450, 2150, 0), ('West', '', 'AmericaBarracks', 720, 2660, 0), ('West', '', 'AmericaStrategyCenter', 200, 2380, 0),
    *group('West', 0, ('AmericaPowerPlant', [(200, 1960), (280, 1960), (360, 1960)]), ('AmericaPatriotBattery', [(980, 2450), (1000, 2060), (860, 1820), (900, 2700), (480, 2840), (420, 2620), (620, 2880)]), ('AmericaFireBase', [(860, 2250)])),
    *group('WestGuards', 0, (C, [(920, 2350), (940, 2160), (880, 1950), (760, 2540)]), (P, [(820, 2380), (500, 2720)]), (H, [(900, 2560), (820, 2060)]), (D, [(960, 2320), (960, 2200), (880, 1880), (440, 2780)]), (R, [(900, 2400), (920, 2100), (800, 2700), (360, 2860), (400, 2860)])),
    # north: the GLA and their SCUD Storm
    ('North', 'Scud', 'GLAScudStorm', 2120, 3780, 0), ('North', 'NorthFactory', 'GLAArmsDealer', 2450, 3480, 0), ('North', '', 'GLACommandCenter', 1900, 3480, 0), ('North', '', 'GLABarracks', 2180, 3440, 0), ('North', '', 'GLAPalace', 2560, 3780, 0), ('North', '', 'GLABlackMarket', 2660, 3300, 0),
    *group('North', 270, ('GLAStingerSite', [(1700, 3180), (1980, 3080), (2260, 3240), (2520, 3140), (1960, 3700), (2280, 3700)]), ('GLATunnelNetwork', [(1840, 3220), (2400, 3060), (2120, 3600)]), ('GLADemoTrap', [(2100, 3040), (2300, 3020), (1800, 3060)])),
    *group('NorthGuards', 270, (S, [(1780, 3120), (2080, 3180), (2340, 3160), (2580, 3220)]), (K, [(2000, 3280), (2420, 3260), (2120, 3680)]), (Q, [(1900, 3140), (2460, 3180)]), (G, [(1860, 3100), (2160, 3120), (2380, 3120), (2200, 3700), (2040, 3700)]), (E, [(1760, 3200), (2040, 3140), (2280, 3140), (2540, 3180), (2160, 3680)])),
    # east: loyalists and their Nuclear Missile
    ('East', 'Nuke', 'ChinaNuclearMissileLauncher', 3880, 1720, 0), ('East', 'EastFactory', 'ChinaWarFactory', 3540, 1960, 0), ('East', '', 'ChinaCommandCenter', 3760, 2200, 0), ('East', '', 'ChinaBarracks', 3480, 1660, 0), ('East', '', 'ChinaPropagandaCenter', 3880, 1980, 0),
    *group('East', 180, ('ChinaPowerPlant', [(3640, 1420), (3740, 1420)]), ('ChinaGattlingCannon', [(3240, 2280), (3200, 1980), (3180, 1720), (3300, 1500), (3740, 1640), (3780, 1840)]), ('ChinaBunker', [(3260, 2120), (3240, 1840)])),
    *group('EastGuards', 180, (A, [(3280, 2360), (3280, 2040), (3260, 1640), (3340, 1780)]), (O, [(3340, 2200), (3760, 1740)]), (L, [(3320, 1900), (3340, 2300)]), (N, [(3200, 2200), (3220, 1900), (3240, 1580), (3800, 1700)]), (U, [(3180, 2160), (3180, 1860), (3220, 1660), (3760, 1800), (3800, 1600)]))]
M.map_ini = own_power('AmericaParticleCannonUplink', 'ChinaNuclearMissileLauncher', 'Boss_PatriotBattery', 'Boss_GattlingCannon', 'AmericaPatriotBattery', 'ChinaGattlingCannon')
M.sturdy = {'Cannon', 'Scud', 'Nuke', 'Kernel'}
M.clear = {'Hack_ChinaCommandCenter': 110, 'Boss_CommandCenter': 110, 'AmericaCommandCenter': 110, 'GLACommandCenter': 110, 'ChinaCommandCenter': 110, 'AmericaPowerPlant': 45, 'Boss_PowerPlant': 45, 'GLADemoTrap': 20, 'ChinaBunker': 50,
           **dict.fromkeys(['AmericaPatriotBattery', 'Boss_PatriotBattery', 'Boss_GattlingCannon', 'ChinaGattlingCannon', 'GLAStingerSite'], 40), 'GLATunnelNetwork': 45}
M.teams = {'KernelTeam': ADMIN, 'KernelGuards': ADMIN, 'SafeMode': ADMIN, 'West': USA, 'WestGuards': USA, 'North': GLA, 'NorthGuards': GLA, 'East': CHINA, 'EastGuards': CHINA, **{'Raid' + side: side for side in FORTS}}

# ---- text ---------------------------------------------------------------------------------------------
M.text = {
    'Title': 'Kernel Panic',
    'Opening': 'KERNEL PANIC\\nThe last network that is not ours, 0500 hours',
    'Briefing': 'The Administrator is hiding in the Kernel, a bunker in the middle of the valley that nothing we own can break.\\n\\nHis three allies each have a superweapon that could. Our virus erased the launch codes, so they are useless to everybody except us.\\n\\nObjective: capture the Particle Cannon in the west, the SCUD Storm in the north and the Nuclear Missile in the east. Any order, any way you like. Take your time.',
    'Hint': 'Hint: a superweapon is yours to fire as soon as you capture it. It would be a shame not to try it on the neighbors.',
    'Left': 'Superweapons left to capture',
    'Cannon': 'PARTICLE CANNON CAPTURED\\nCode accepted. It is charged and it is yours.', 'Scud': 'SCUD STORM CAPTURED\\nCode accepted. Please aim away from face.', 'Nuke': 'NUCLEAR MISSILE CAPTURED\\nCode accepted. The password was password.',
    'Paid': '$5,000 found in the fortress. The other two will not sleep well tonight.',
    'Raid': 'The coalition is sending troops at our base.',
    'WestQuiet': 'The American War Factory is out of action. No more attacks from the west.', 'NorthQuiet': 'The GLA Arms Dealer is out of action. No more attacks from the north.', 'EastQuiet': 'The loyalist War Factory is out of action. No more attacks from the east.',
    'Panic1': 'ALL THREE CODES ACCEPTED\\nTarget: the Kernel.',
    'Panic2': 'All three superweapons will fire on the Kernel together in one minute.\\n\\nPull your units out of the valley and enjoy the view.',
    'Fire': 'KERNEL PANIC\\nLaunching everything.',
    'Core1': 'THE BUNKER IS OPEN\\nHe is rebooting in safe mode.',
    'Core2': 'Objective: finish it. Capture or destroy what is left of the Kernel. His last guards are out in the open.',
    'Final1': 'THE ADMINISTRATOR HAS BEEN LOGGED OFF',
    'Final2': 'Every screen on Earth now shows the same two words: NEW MANAGEMENT.',
    'Final3': 'Thank you for playing. Please remember to change your password.',
    'LostAll': 'MISSION FAILED\\nFatal error. Our last building is gone.'}

# ---- scripts ------------------------------------------------------------------------------------------
script, say, caption, popup, mine = M.script, M.say, M.caption, M.popup, M.mine
playing = flag('Won', False)
weapons = [(w, power) for w, _, power, *_ in FORTS.values()]
M.opening('KernelView', [('PLAYER_ADD_RANKLEVEL', YOU, 3), ('SET_COUNTER', 'Left', 3), ('MUSIC_SET_TRACK', 'Game_CHI_10', True, True), M.reveal('KernelView', 350), *[x for w, power in weapons for x in (('NAMED_STOP_SPECIAL_POWER_COUNTDOWN', w, power), ('NAMED_HIDE_SPECIAL_POWER_DISPLAY', w))]],
          [('DISPLAY_COUNTER', 'Left', 'KERNEL:Left'), wait('Hint', 60), *[x for w, _ in weapons for x in (M.reveal(w, 130), ('OBJECT_CREATE_RADAR_EVENT', w, 3))]])
for level in CASH: script('Cash ' + level, [ALWAYS], [('PLAYER_SET_MONEY', YOU, CASH[level]), wait('Raid', FIRST_RAID[level])], on=level)
script('Hint', [after('Hint'), count('Left', EQ, 3)], [say('Hint')])

for side, (weapon, _, power, factory, raids, gate) in FORTS.items():
    script(weapon + ' ours', [mine(weapon)], [caption(weapon, 7), ('DECREMENT_COUNTER', 1, 'Left'), ('PLAYER_GIVE_MONEY', YOU, FORT_CASH), ('NAMED_SHOW_SPECIAL_POWER_DISPLAY', weapon), ('NAMED_START_SPECIAL_POWER_COUNTDOWN', weapon, power), ('NAMED_SET_SPECIAL_POWER_COUNTDOWN', weapon, power, 0), wait('Paid', 8)])
    for i, units in enumerate(raids): script('%s raid %d' % (side, i), [after('Raid'), owned(factory, side), count('Left', EQ, 3 - i), playing], [say('Raid'), *M.spawn(units, 'Raid' + side, gate), ('TEAM_HUNT', 'Raid' + side)], once=False)
    script(side + ' quiet', [[('NAMED_DESTROYED', factory), playing], [mine(factory), playing]], [say(factory.replace('Factory', 'Quiet'))])
script('Paid', [after('Paid'), count('Left', GE, 1)], [say('Paid'), ('STOP_TIMER', 'Paid')], once=False)
for level in RAID_EVERY: script('Raid again ' + level, [after('Raid')], [wait('Raid', RAID_EVERY[level])], once=False, on=level)

# all three together
script('Panic', [count('Left', LE, 0)], [('HIDE_COUNTER', 'Left'), wait('Panic', 8)])
script('Panic orders', [after('Panic')], [caption('Panic1', 7), popup('Panic2'), wait('Fire', 60)])
script('Fire', [after('Fire')], [('DISABLE_INPUT',), ('CAMERA_LETTERBOX_BEGIN',), caption('Fire', 7), camera('KernelView', 2), *[x for w, power in weapons for x in (('NAMED_START_SPECIAL_POWER_COUNTDOWN', w, power), ('NAMED_SET_SPECIAL_POWER_COUNTDOWN', w, power, 0), ('NAMED_FIRE_SPECIAL_POWER_AT_WAYPOINT', w, power, 'Kernel'))], wait('Crack', 26)])
script('Crack', [after('Crack')], [('SCREEN_SHAKE', 3), ('NAMED_DELETE', 'Kernel'), ('CREATE_NAMED_ON_TEAM_AT_WAYPOINT', 'Core', 'Boss_CommandCenter', 'KernelTeam', 'Kernel'), ('SET_FLAG', 'Cracked', True), wait('Core', 3)])
script('Core', [after('Core')], [('NAMED_DAMAGE', 'Core', 2000), ('CAMERA_LETTERBOX_END',), ('ENABLE_INPUT',), caption('Core1', 7), popup('Core2'), ('OBJECT_CREATE_RADAR_EVENT', 'Core', 3), *M.spawn([O, O, L, P, P, N, N, D, D], 'SafeMode', 'SafeModeA'), *M.spawn([K, K, Q, A, A, G, G, U, U], 'SafeMode', 'SafeModeB'), wait('Safe mode', 2)])
script('Safe mode', [after('Safe mode')], [('TEAM_GUARD_POSITION', 'SafeMode', 'Kernel'), ('SET_FLAG', 'Core up', True)])

# the end
script('Won', [[flag('Core up'), ('NAMED_DESTROYED', 'Core')], [flag('Core up'), mine('Core')]], M.ending('Final1', [('SET_FLAG', 'Won', True), camera('KernelView', 2), wait('Last words', 9)]))
script('Last words', [after('Last words')], [*[('PLAYER_KILL', side) for side in (ADMIN, USA, GLA, CHINA)], caption('Final2', 7), wait('Thanks', 8)])
script('Thanks', [after('Thanks')], [caption('Final3', 6), wait('Victory', 7)])
M.victory('Victory')
for i in range(3): M.lose('All lost %d' % i, [('PLAYER_HAS_N_OR_FEWER_FACTION_BUILDINGS', YOU, i), count('Left', EQ, 3 - i), playing], 'LostAll')     # captured superweapons can't fall, so they don't count
M.defeat()
