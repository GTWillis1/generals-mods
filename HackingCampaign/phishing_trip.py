"""Mission 1, Phishing Trip: sneak Zero Day into the mailboxes around Prince Kassad's town, then take his palace.
The land is Cairo Commandos. Nothing here runs against the clock: Kassad only strikes back after a mailbox falls."""
from missionkit import *

YOU, FOE = 'Hacker', 'Kassad'
M = Mission('Phishing Trip', 'maps\\cairo commandos\\cairo commandos', 'PHISHING', YOU, FOE)
M.sides = [(FOE, 'FactionGLA', 'Prince Kassad', None)]

# ---- tuning -------------------------------------------------------------------------------------------
CASH = {EASY: 15000, NORMAL: 12000, HARD: 9000}         # with the first mailbox
NEEDED, REPLY = 4, 100                                  # passwords for the palace; seconds until Kassad answers a stolen mailbox
R, G, S, T, Q, K, J = 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLATankScorpion', 'GLAVehicleTechnical', 'GLAVehicleQuadCannon', 'GLATankMarauder', 'Slth_GLAInfantryRebel'
REPLIES = [[T, R, R, R], [S, S, R, R, G], [S, S, T, T, G, G, R, R], [K, S, S, S, Q, G, G, R, R], [K, K, K, S, S, Q, Q, T, G, G, G]]
EXTRA_HARD = [S, G, G]
DOZER, LOTUS, KIDDIE, GUARD, HUNTER = 'Hack_ChinaVehicleDozer', 'Hack_ChinaInfantryBlackLotus', 'Hack_ChinaInfantryHacker', 'Hack_ChinaInfantryRedguard', 'Hack_ChinaInfantryTankHunter'

# ---- the mailboxes: name, building, x, y, facing, guards, what it gives ---------------------------------
MAIL = {
    'Shipping': ('GLASupplyStash', 760, 1220, 0, [(R, 690, 1290, 200), (R, 840, 1300, 100), (T, 860, 1200, 0)], [('PLAYER_GIVE_MONEY', YOU, 3000)]),
    'Hiring': ('GLABarracks', 1010, 2560, 0, [(R, 940, 2470, 200), (R, 1080, 2470, 250), (G, 1000, 2460, 270)], M.spawn([R] * 6 + [G] * 3, 'team' + YOU, 'HiringDoor')),
    'Garage': ('GLAArmsDealer', 1340, 1800, 0, [(T, 1250, 1720, 200), (R, 1330, 1690, 250), (R, 1390, 1700, 280), (G, 1440, 1800, 0)], M.spawn([S, S, S, T, T], 'team' + YOU, 'GarageDoor')),
    'Billing': ('GLABlackMarket', 1300, 960, 0, [(S, 1210, 900, 200), (R, 1220, 1000, 180), (R, 1300, 1070, 90), (G, 1390, 1040, 45)], [('PLAYER_GIVE_MONEY', YOU, 5000)]),
    'Support': ('GLACommandCenter', 2843, 560, 0, [(S, 2700, 500, 180), (Q, 2720, 640, 180), (R, 2690, 570, 180), (R, 2780, 700, 120), (G, 2850, 720, 90)], [('MAP_REVEAL_PERMANENTLY_AT_WAYPOINT', 'Palace', 700.0, YOU, 'Palace grounds')])}
M.waypoints = dict(InitialCameraPosition=(300, 1700), Player_1_Start=(300, 1700), Backup=(430, 1950), Palace=(2712, 3030), PalaceView=(2712, 2950), ReplySpawn=(2380, 2650), SpamView=(2420, 1500), SpamEast=(2540, 1480), SpamWest=(2300, 1470),
                   HiringDoor=(1010, 2440), GarageDoor=(1240, 1640), **{k: v[1:3] for k, v in MAIL.items()})
M.objects = [
    (YOU, 'ZeroDay', LOTUS, 300, 1700, 0), (YOU, '', KIDDIE, 260, 1660, 0), (YOU, '', KIDDIE, 260, 1700, 0), (YOU, '', KIDDIE, 260, 1740, 0),
    (YOU, '', GUARD, 330, 1660, 0), (YOU, '', GUARD, 330, 1740, 0), (YOU, '', HUNTER, 350, 1700, 0),
    *[(FOE, name, what, x, y, facing) for name, (what, x, y, facing, _, _) in MAIL.items()],
    *[(name + 'Guards', '', what, x, y, facing) for name, box in MAIL.items() for what, x, y, facing in box[4]],
    ('ShippingGuards', '', 'GLAStingerSite', 880, 1110, 0), ('GarageGuards', '', 'GLAStingerSite', 1460, 1920, 0), ('BillingGuards', '', 'GLATunnelNetwork', 1130, 980, 0), ('SupportGuards', '', 'GLAStingerSite', 2660, 680, 180), ('SupportGuards', '', 'GLATunnelNetwork', 2960, 720, 90),   # a mailbox's defenses change sides with it
    ('PlyrCivilian', 'Prize', 'TechOilRefinery', 2420, 1500, 0),
    # the palace grounds
    ('Base', 'PrincePalace', 'GLAPalace', 2712, 3050, 0), ('Base', 'BaseCenter', 'GLACommandCenter', 3080, 3060, 0), ('Base', 'BaseFactory', 'GLAArmsDealer', 2480, 2900, 0), ('Base', '', 'GLABarracks', 2950, 2760, 0),
    ('Base', '', 'GLASupplyStash', 2330, 3230, 0), ('Base', '', 'GLABlackMarket', 3230, 2860, 0),
    *[('Base', '', 'GLAStingerSite', x, y, 225) for x, y in ((2300, 2830), (2480, 2620), (2760, 2560), (3060, 2560), (2600, 2820), (2850, 2900))],
    *[('Base', '', 'GLATunnelNetwork', x, y, 225) for x, y in ((2230, 2980), (2620, 2560), (2920, 2560))], *[('Base', '', 'GLADemoTrap', x, y, 0) for x, y in ((2400, 2600), (2700, 2470), (2880, 2460))],
    *[('BaseGuards', '', S, x, y, 225) for x, y in ((2380, 2720), (2560, 2720), (2840, 2700), (3040, 2680))], *[('BaseGuards', '', K, x, y, 225) for x, y in ((2620, 2920), (2820, 2960))], *[('BaseGuards', '', Q, x, y, 225) for x, y in ((2420, 2780), (2900, 2640))],
    *[('BaseGuards', '', G, x, y, 225) for x, y in ((2440, 2680), (2520, 2660), (2700, 2640), (2800, 2620), (2960, 2620))], *[('BaseGuards', '', R, x, y, 225) for x, y in ((2350, 2680), (2660, 2660), (2740, 2700), (2880, 2600), (3000, 2620), (2700, 2900))]]
M.map_ini = '''
Object GLAPalace
  KindOf = PRELOAD STRUCTURE SELECTABLE IMMOBILE CAPTURABLE FS_TECHNOLOGY MP_COUNT_FOR_VICTORY SCORE_CREATE FS_ADVANCED_TECH
  RemoveModule ModuleTag_10   ; its garrison: the game never hands over a building that can hold one
End
'''
M.sturdy, M.keep = {'PrincePalace'}, set(MAIL)
M.clear = {'GLACommandCenter': 110, 'GLAPalace': 110, 'GLAStingerSite': 40, 'GLATunnelNetwork': 45, 'GLADemoTrap': 20}
M.teams = dict.fromkeys(['Base', 'BaseGuards', 'Replies', 'Spam'] + [n + 'Guards' for n in MAIL], FOE)

# ---- text ---------------------------------------------------------------------------------------------
M.text = {
    'Title': 'Phishing Trip',
    'Opening': 'PHISHING TRIP\\nThe town of Prince Kassad, 2215 hours',
    'Briefing': 'Prince Kassad e-mailed us. He needs help moving ten million dollars. We are going to help him move all of it.\\n\\nObjective: get into the mailboxes around town, marked on your radar. Send Zero Day to capture one and we can set up shop.\\n\\nTake your time. Nobody here knows us yet.',
    'HintStealth': 'Hint: Zero Day is invisible while she walks. Shipping, just east of here, is lightly guarded.',
    'Left': 'Passwords still needed',
    'Shipping': 'MAILBOX: SHIPPING DEPARTMENT\\nHis next delivery now comes to us. $3,000 in goods.',
    'Hiring': 'MAILBOX: HUMAN RESOURCES\\nNine of his fighters just got a better job offer.',
    'Garage': 'MAILBOX: THE GARAGE\\nFive vehicles signed out to a Mr. Totally Real.',
    'Billing': 'MAILBOX: BILLING\\n$5,000 in unpaid invoices, now paid. To us.',
    'Support': 'MAILBOX: TECH SUPPORT\\nThey let us share their screen. We can see the palace grounds.',
    'Setup': 'We are in business. Two dozers and funds are at our camp.\\n\\nObjective: collect 4 of the 5 passwords, by capturing the mailboxes. Zero Day and Red Guards can both do it. Each one also pays out something useful.\\n\\nKassad will send people to complain after each one, so build a base worth complaining about. He is in no hurry, and neither are we.',
    'Reply': 'Kassad is replying to our last message. In person.',
    'Spam': 'YOU HAVE WON A FREE OIL REFINERY!\\n...It was spam. AMBUSH!',
    'Locked': 'WRONG PASSWORD. Collect 4 passwords before you try the palace again.',
    'Enough1': 'PASSWORD ACCEPTED\\nThe palace vault will open for us now.',
    'Enough2': 'Objective: capture the palace of Prince Kassad, in the northeast. It is built to last, so do not worry about breaking it.\\n\\nHis grounds are well defended. Bring friends. Preferably his.',
    'Final1': 'TRANSFER COMPLETE\\n$10,000,000 has left the account of Prince Kassad.',
    'Final2': 'One unread message left in his inbox: Firewall goes live Monday. Signed, The Administrator.',
    'LostZeroDay': 'MISSION FAILED\\nZero Day is dead, and nobody else knows how to type.',
    'LostAll': 'MISSION FAILED\\nMarked as junk and deleted.'}

# ---- scripts ------------------------------------------------------------------------------------------
script, say, caption, popup, mine = M.script, M.say, M.caption, M.popup, M.mine
M.opening('PalaceView', [('PLAYER_SET_MONEY', YOU, 0), ('SET_COUNTER', 'Passwords', NEEDED), ('SET_COUNTER', 'Opened', 0), ('MUSIC_SET_TRACK', 'Game_GLA_03', True, True), M.reveal('PalaceView', 250)],
          [('NAMED_FLASH', 'ZeroDay', 6), ('DISPLAY_COUNTER', 'Passwords', 'PHISHING:Left'), *[x for n in MAIL for x in (M.reveal(n, 90), ('OBJECT_CREATE_RADAR_EVENT', n, 3))], wait('Hint', 30)])
script('Hint', [after('Hint'), count('Opened', EQ, 0)], [say('HintStealth')])

for name, box in MAIL.items():
    script(name + ' opened', [[mine(name)], [('NAMED_DESTROYED', name)]], [caption(name, 7), ('INCREMENT_COUNTER', 1, 'Opened'), ('DECREMENT_COUNTER', 1, 'Passwords'), ('TEAM_TRANSFER_TO_PLAYER', name + 'Guards', YOU), *box[5], wait('Reply', REPLY)])
for level in CASH: script('First cash ' + level, [count('Opened', GE, 1)], [('PLAYER_GIVE_MONEY', YOU, CASH[level])], on=level)
script('Set up shop', [count('Opened', GE, 1)], [('SET_FLAG', 'Camp', True), *M.spawn([DOZER, DOZER], 'team' + YOU, 'Backup'), wait('Setup', 8)])
script('Set up orders', [after('Setup')], [popup('Setup')])

# Kassad only answers what you do, so there is no rush between mailboxes
reply = [after('Reply'), flag('Won', False)]
script('Reply', reply, [say('Reply')], once=False)
for i, units in enumerate(REPLIES, 1): script('Reply %d' % i, reply + [count('Opened', EQ, i)], M.spawn(units, 'Replies', 'ReplySpawn'), once=False)
script('Reply extra', reply, M.spawn(EXTRA_HARD, 'Replies', 'ReplySpawn'), once=False, on=HARD)
script('Reply go', reply, [('TEAM_HUNT', 'Replies'), ('STOP_TIMER', 'Reply')], once=False)

# too good to be true
script('Spam', [mine('Prize')], [caption('Spam', 7), *M.spawn([J] * 4 + [T], 'Spam', 'SpamEast'), *M.spawn([J] * 4 + [T], 'Spam', 'SpamWest'), ('TEAM_HUNT', 'Spam')])

# the palace
script('Locked out', [mine('PrincePalace'), count('Passwords', GE, 1)], [('NAMED_TRANSFER_OWNERSHIP_PLAYER', 'PrincePalace', FOE), caption('Locked', 6)], once=False)
script('Enough', [count('Passwords', LE, 0)], [('HIDE_COUNTER', 'Passwords'), wait('Enough', 9), M.reveal('Palace', 350)])
script('Enough orders', [after('Enough'), flag('Won', False)], [caption('Enough1', 7), popup('Enough2'), ('OBJECT_CREATE_RADAR_EVENT', 'PrincePalace', 3), ('NAMED_FLASH', 'PrincePalace', 10)])
script('Won', [mine('PrincePalace'), count('Passwords', LE, 0)], M.ending('Final1', [('SET_FLAG', 'Won', True), camera('PalaceView', 2), ('TEAM_TRANSFER_TO_PLAYER', 'Base', YOU), ('TEAM_TRANSFER_TO_PLAYER', 'BaseGuards', YOU), wait('Unread', 9)]))
script('Unread', [after('Unread')], [('PLAYER_KILL', FOE), caption('Final2', 7), wait('Victory', 9)])
M.victory('Victory')
M.lose('Zero Day lost', [('NAMED_DESTROYED', 'ZeroDay'), flag('Camp', False)], 'LostZeroDay')
M.lose('All lost', [('PLAYER_ALL_DESTROYED', YOU), flag('Camp')], 'LostAll')
M.defeat()
