#!/usr/bin/env python3
"""Builds !HackingGeneral.big: a China general who doesn't build an army, he steals yours.
His command center trains every other general's workers, so in time he can build everything in the game.
Usage: python3 build.py [output.big]"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from modkit import *

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '!HackingGeneral.big')
P, SIDE, FACTION = 'Hack_', 'ChinaHackingGeneral', 'FactionChinaHackingGeneral'

# ---- balance knobs -------------------------------------------------------------------------------
STATS = {
    'ChinaInfantryHacker':         dict(BuildCost=350, BuildTime=10.0, Health=70),     # Script Kiddie
    'ChinaInfantryBlackLotus':     dict(BuildCost=1500, BuildTime=20.0, Health=240),   # Zero Day
    'ChinaInternetCenter':         dict(BuildCost=2000, MaxSimultaneousOfType=3),      # Server Farm
    'ChinaNuclearMissileLauncher': dict(BuildCost=5000),                               # Blue Screen
}
KIDDIE_CASH = dict(RegularCashAmount=3, VeteranCashAmount=4, EliteCashAmount=5, HeroicCashAmount=7)
ZERO_DAY_RANGE, ZERO_DAY_CAPTURE_MS, ZERO_DAY_CASH, ZERO_DAY_VEHICLE_MS = 250, 4000, 1500, 25000
FARM_CASH, FARM_CASH_MS, FARM_HACKERS = 20, 3000, 6
BACKDOOR_MS, BLUE_MS, BLUE_RADIUS, BLUE_DISABLE_MS = 240000, 360000, 400, 60000
NETWORK_COST, NETWORK_TIME = 2500, 45.0
DROPPED = {'ChinaTankOverlord', 'ChinaTankDragon', 'ChinaVehicleInfernoCannon', 'ChinaVehicleNukeLauncher', 'ChinaVehicleHelix'}

# what each network upgrade steals: the powers' sciences, and the buttons that fire them
NETWORKS = {
    'USA':   dict(sciences=['SCIENCE_A10ThunderboltMissileStrike1', 'SCIENCE_A10ThunderboltMissileStrike2', 'SCIENCE_SpectreGunshipSolo'],
                  source='AmericaCommandCenter', powers=['SuperweaponA10ThunderboltMissileStrike', 'SuperweaponSpectreGunship'],
                  label='&USA Network', text='A10 Strike and Spectre Gunship', image='SSObserverUSA'),
    'GLA':   dict(sciences=['SCIENCE_RebelAmbush1', 'SCIENCE_RebelAmbush2', 'SCIENCE_SneakAttack'],
                  source='GLACommandCenter', powers=['SuperweaponRebelAmbush', 'SuperweaponSneakAttack'],
                  label='&GLA Network', text='Rebel Ambush and Sneak Attack', image='SSObserverGLA'),
    'China': dict(sciences=['SCIENCE_ArtilleryBarrage1', 'SCIENCE_ArtilleryBarrage2', 'Early_SCIENCE_ChinaCarpetBomb'],
                  source=None, powers=[], label='&China Network', text='Artillery Barrage and Carpet Bomb', image='SSObserverChina'),
}
WORKERS = ['Hack_Command_ConstructChinaDozer', 'Tank_Command_ConstructChinaDozer', 'Infa_Command_ConstructChinaDozer', 'Nuke_Command_ConstructChinaDozer',
           'Command_ConstructAmericaDozer', 'SupW_Command_ConstructAmericaDozer', 'Lazr_Command_ConstructAmericaDozer', 'AirF_Command_ConstructAmericaDozer',
           'Command_ConstructGLAWorker', 'Chem_Command_ConstructGLAWorker', 'Demo_Command_ConstructGLAWorker', 'Slth_Command_ConstructGLAWorker']

# ---- source data ---------------------------------------------------------------------------------
OBJECTS = {}
for f in ('FactionBuilding', 'ChinaInfantry', 'ChinaVehicle', 'ChinaAir'): OBJECTS.update(blocks(ini('Object\\%s.ini' % f), 'Object'))
SETS, BUTTONS = blocks(ini('CommandSet.ini'), 'CommandSet'), blocks(ini('CommandButton.ini'), 'CommandButton')
SCIENCES, POWERS = blocks(ini('Science.ini'), 'Science'), blocks(ini('SpecialPower.ini'), 'SpecialPower')
refs = lambda cs: re.findall(r'^[ \t]*\d+[ \t]*=[ \t]*(\S+)', cs, re.M)
builds = lambda b: field(BUTTONS.get(b, ''), 'Command') in ('UNIT_BUILD', 'DOZER_CONSTRUCT')
cut = lambda s: re.split(r'^E[Nn][Dd]', s, flags=re.M)[0] + 'End'

clone, todo, used = set(), ['ChinaCommandCenter'], set()
while todo:
    n = todo.pop()
    if n in clone or n in DROPPED: continue
    clone.add(n)
    for cs in set(re.findall(r'\w+', re.sub(r';[^\n]*', '', OBJECTS[n]))) & set(SETS):
        used.add(cs)
        todo += [field(BUTTONS[b], 'Object') for b in refs(SETS[cs]) if builds(b)]
buttons = {b for s in used for b in refs(SETS[s]) if builds(b) and field(BUTTONS[b], 'Object') in clone}
sets = {s for s in used if any(b in buttons for b in refs(SETS[s]))} | {s for s in used if re.match('China(InternetCenter|NuclearMissile)CommandSet', s)}
pattern = re.compile(r'(?<![\w:])(%s)(?!\w)' % '|'.join(sorted(clone | buttons | sets, key=len, reverse=True)))
cloned = lambda t: pattern.sub(lambda m: P + m.group(1), t)
own_side = lambda t: re.sub(r'^([ \t]*Side[ \t]*=[ \t]*)China\b', r'\g<1>' + SIDE, t, flags=re.M)
new = {n: own_side(cloned(OBJECTS[n])) for n in sorted(clone)}

def modules(body): return re.findall(r'^  Behavior[ \t]*=[^\n]*\n.*?^  End[^\n]*\n', body, re.M | re.S)
def add_modules(body, text):  # before the first unindented-by-two Geometry line, where every object ends its modules
    out, n = re.subn(r'^(  Geometry[ \t]*=)', lambda m: text + '\n' + m.group(1), body, count=1, flags=re.M); assert n == 1; return out
def retitle(body, label): return put(body, 'DisplayName', label)
def in_module(body, tag, **kw):
    m = re.search(r'^  Behavior[ \t]*=[ \t]*\S+[ \t]+%s\b.*?^  End' % tag, body, re.M | re.S); assert m, tag
    part = m.group(0)
    for k, v in kw.items(): part = put(part, k, v)
    return body[:m.start()] + part + body[m.end():]

# ---- units and buildings -------------------------------------------------------------------------
new['ChinaCommandCenter'] = add_modules(new['ChinaCommandCenter'], '''  ; steals one enemy unit for good
  Behavior = DefectorSpecialPower ModuleTag_Backdoor
    SpecialPowerTemplate = Hack_SuperweaponBackdoor
  End
  ; the workers fill the menu, so the radar comes free
  Behavior = GrantUpgradeCreate ModuleTag_FreeRadar
    UpgradeToGrant = Upgrade_ChinaRadar
    ExemptStatus   = UNDER_CONSTRUCTION
  End
''')

k = retitle(new['ChinaInfantryHacker'], 'OBJECT:Hack_ScriptKiddie')
k, n = re.subn(r'^[ \t]*Object[ \t]*=[ \t]*Hack_ChinaPropagandaCenter[^\n]*\n', '', k, flags=re.M); assert n == 1
new['ChinaInfantryHacker'] = in_module(k, 'ModuleTag_03', **KIDDIE_CASH)

z = retitle(new['ChinaInfantryBlackLotus'], 'OBJECT:Hack_ZeroDay')
z = in_module(z, 'ModuleTag_09', StartAbilityRange='%d.0' % ZERO_DAY_RANGE, PreparationTime=ZERO_DAY_CAPTURE_MS)
z = in_module(z, 'ModuleTag_11', StartAbilityRange='%d.0' % ZERO_DAY_RANGE, EffectDuration=ZERO_DAY_VEHICLE_MS)
new['ChinaInfantryBlackLotus'] = in_module(z, 'ModuleTag_13', StartAbilityRange='%d.0' % ZERO_DAY_RANGE, EffectValue=ZERO_DAY_CASH)

farm = retitle(new['ChinaInternetCenter'], 'OBJECT:Hack_ServerFarm')
farm = in_module(farm, 'ModuleTag_10', Slots=FARM_HACKERS)
farm, n = re.subn(r'(Prerequisites[^\n]*\n[ \t]*Object[ \t]*=[ \t]*)Hack_ChinaWarFactory', r'\1Hack_ChinaSupplyCenter', farm); assert n == 1
extra = '''  Behavior = AutoDepositUpdate ModuleTag_FarmCash
    DepositTiming       = %d
    DepositAmount       = %d
    InitialCaptureBonus = 0
  End
''' % (FARM_CASH_MS, FARM_CASH)
for net, d in NETWORKS.items():
    for i, s in enumerate(d['sciences']):
        assert s in SCIENCES, s
        extra += '  Behavior = GrantScienceUpgrade ModuleTag_Steal%s%d\n    GrantScience = %s\n    TriggeredBy  = Upgrade_Hack%sNetwork\n  End\n' % (net, i, s, net)
    for p in d['powers']:
        found = [m for m in modules(OBJECTS[d['source']]) if re.search(r'SpecialPowerTemplate[ \t]*=[ \t]*%s\b' % p, m)]; assert found, p
        for i, m in enumerate(found): extra += re.sub(r'ModuleTag_\w+', 'ModuleTag_%s%d' % (p, i), m, count=1)
new['ChinaInternetCenter'] = add_modules(farm, extra)

b = retitle(new['ChinaNuclearMissileLauncher'], 'OBJECT:Hack_BlueScreen')
b = drop_module(drop_module(b, 'ModuleTag_09'), 'ModuleTag_12').replace('FX_NukeGLA', 'FX_StructureMediumDeath')
b = in_module(b, 'ModuleTag_07', SpecialPowerTemplate='Hack_SuperweaponBlueScreen', OCL='Hack_SUPERWEAPON_BlueScreen')
b, n = re.subn(r'^([ \t]*OCL[ \t]*=[ \t]*Hack_SUPERWEAPON_BlueScreen)', r'\1\n    CreateLocation = CREATE_AT_LOCATION', b, flags=re.M); assert n == 1
assert 'NeutronMissile' not in re.sub(r';[^\n]*', '', b)
new['ChinaNuclearMissileLauncher'] = b
for name, s in STATS.items(): new[name] = stats(new[name], **s)

pulse = blocks(ini('Object\\System.ini'), 'Object')['EMPPulseEffectSpheroid'].replace('Object EMPPulseEffectSpheroid', 'Object Hack_BlueScreenPulse', 1)
pulse = stats(pulse, DisabledDuration=BLUE_DISABLE_MS, Lifetime=5000, TargetScaleMin='9.00', TargetScaleMax='9.00', DoesNotAffectMyOwnBuildings='Yes')
new['BlueScreenPulse'] = swap(pulse, '    DisableFXParticleSystem', '    EffectRadius        = %d\n    DisableFXParticleSystem' % BLUE_RADIUS)

# ---- command sets --------------------------------------------------------------------------------
gone = lambda b: builds(b) and field(BUTTONS[b], 'Object') in DROPPED
keep = lambda cs: '\n'.join(l for l in cs.split('\n') if not any(gone(b) for b in refs(l)))
cs = {s: cloned(keep(SETS[s])) for s in sorted(sets)}
for s in ('ChinaCommandCenterCommandSet', 'ChinaCommandCenterCommandSetUpgrade'):
    cs[s] = 'CommandSet %s%s\n%s\n  13 = Command_SetRallyPoint\n  14 = Command_Sell\nEnd' % (P, s, '\n'.join('  %d = %s' % kv for kv in enumerate(WORKERS, 1)))
for s in [s for s in cs if s.startswith('ChinaInternetCenter')]:
    slot = dict((int(a), b) for a, b in re.findall(r'^[ \t]*(\d+)[ \t]*=[ \t]*(\S+)', cs[s], re.M))
    out = {i: 'Command_StructureExit' for i in range(1, FARM_HACKERS + 1)}; out[7] = 'Command_Evacuate'
    for i, net in enumerate(NETWORKS): out[8 + i] = 'Hack_Command_Upgrade%sNetwork' % net
    if 10 in slot: out[11] = slot[10]
    out.update({i: slot[i] for i in (12, 14)})
    cs[s] = 'CommandSet %s%s\n%s\nEnd' % (P, s, '\n'.join('  %d = %s' % kv for kv in sorted(out.items())))
for s in [s for s in cs if s.startswith('ChinaNuclearMissile')]:
    cs[s] = swap(cs[s], 'Command_NeutronMissile', 'Hack_Command_BlueScreen')
    cs[s] = '\n'.join(l for l in cs[s].split('\n') if not re.search('Uranium|NuclearTanks|NeutronShells', l))

def make_set(name, items): return 'CommandSet Hack_%s\n%s\nEnd' % (name, '\n'.join('  %d = %s' % kv for kv in items.items()))
buy = 'Command_PurchaseScience'
extra_sets = [
    make_set('SCIENCE_CHINA_CommandSetRank1', {1: 'Hack_%sBackdoor' % buy, 2: buy + 'StealthFighter', 3: buy + 'MarauderTank', 4: buy + 'ScudLauncher'}),
    make_set('SCIENCE_CHINA_CommandSetRank3', {1: buy + 'Pathfinder', 2: buy + 'Hijacker', 3: buy + 'PaladinTank',
        **{3 + i: buy + 'CashHack%d' % i for i in (1, 2, 3)}, **{6 + i: buy + 'EmergencyRepair%d' % i for i in (1, 2, 3)}, 10: buy + 'NukeLauncher'}),
    make_set('SCIENCE_CHINA_CommandSetRank8', {1: buy + 'DaisyCutter', 2: buy + 'AnthraxBomb', 3: buy + 'GPSScrambler'}),
    make_set('SpecialPowerShortcutChina', dict(enumerate(['Hack_Command_BackdoorFromShortcut', 'Command_CashHackFromShortcut', 'Hack_Command_BlueScreenFromShortcut',
        'Command_EmergencyRepairFromShortcut', 'Command_A10ThunderboltMissileStrikeFromShortcut', 'Command_SpectreGunshipFromShortcut', 'Command_AmbushFromShortcut',
        'Command_SneakAttackFromShortcut', 'Command_ArtilleryBarrageFromShortcut', 'Early_Command_ChinaCarpetBombFromShortcut'], 1)))]

# ---- buttons -------------------------------------------------------------------------------------
btn = {b: cloned(BUTTONS[b]) for b in sorted(buttons)}
for b, label, tip in (('ChinaInfantryHacker', 'ScriptKiddie', None), ('ChinaInfantryBlackLotus', 'ZeroDay', None), ('ChinaInternetCenter', 'ServerFarm', None), ('ChinaNuclearMissileLauncher', 'BlueScreen', None)):
    key = 'Command_Construct' + b
    btn[key] = put(put(btn[key], 'TextLabel', 'CONTROLBAR:Hack_Construct' + label), 'DescriptLabel', 'CONTROLBAR:Hack_ToolTipBuild' + label)
btn['Command_ConstructChinaNuclearMissileLauncher'] = put(btn['Command_ConstructChinaNuclearMissileLauncher'], 'ButtonImage', 'SSEMP')
btn['Command_ConstructChinaInfantryBlackLotus'] = put(btn['Command_ConstructChinaInfantryBlackLotus'], 'ButtonImage', 'SNSprLotus')
btn = list(btn.values())
btn.append('''CommandButton Hack_Command_BackdoorFromShortcut
  Command           = SPECIAL_POWER_FROM_SHORTCUT
  SpecialPower      = Hack_SuperweaponBackdoor
  Options           = NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_ENEMY_OBJECT CONTEXTMODE_COMMAND
  Science           = SCIENCE_HackBackdoor
  TextLabel         = GUI:Hack_Backdoor
  ButtonImage       = SSVehicleHack
  CursorName        = Hack
  InvalidCursorName = GenericInvalid
  DescriptLabel     = CONTROLBAR:Hack_ToolTipBackdoor
End''')
btn.append('''CommandButton Hack_Command_PurchaseScienceBackdoor
  Command          = PURCHASE_SCIENCE
  Science          = SCIENCE_HackBackdoor
  ButtonImage      = SSVehicleHack
  ButtonBorderType = UPGRADE
End''')
for suffix, command in (('', 'SPECIAL_POWER'), ('FromShortcut', 'SPECIAL_POWER_FROM_SHORTCUT')):
    btn.append('''CommandButton Hack_Command_BlueScreen%s
  Command           = %s
  SpecialPower      = Hack_SuperweaponBlueScreen
  Options           = NEED_TARGET_POS CONTEXTMODE_COMMAND
  TextLabel         = GUI:Hack_BlueScreen
  ButtonImage       = SSEMP
  ButtonBorderType  = ACTION
  DescriptLabel     = CONTROLBAR:Hack_ToolTipBlueScreen
  RadiusCursorType  = EMPPULSE
  InvalidCursorName = GenericInvalid
End''' % (suffix, command))
for net, d in NETWORKS.items():
    btn.append('''CommandButton Hack_Command_Upgrade%sNetwork
  Command          = PLAYER_UPGRADE
  Upgrade          = Upgrade_Hack%sNetwork
  TextLabel        = CONTROLBAR:Hack_%sNetwork
  ButtonImage      = %s
  ButtonBorderType = UPGRADE
  DescriptLabel    = CONTROLBAR:Hack_ToolTip%sNetwork
End''' % (net, net, net, d['image'], net))

# ---- sciences, powers, upgrades ------------------------------------------------------------------
science = '''Science SCIENCE_HackBackdoor
  PrerequisiteSciences = SCIENCE_CHINA SCIENCE_Rank1
  SciencePurchasePointCost = 1
  IsGrantable = Yes
  DisplayName = SCIENCE:Hack_Backdoor
  Description = CONTROLBAR:Hack_ToolTipScienceBackdoor
End'''
power = ['''SpecialPower Hack_SuperweaponBackdoor
  Enum                    = SPECIAL_DEFECTOR
  ReloadTime              = %d
  RequiredScience         = SCIENCE_HackBackdoor
  PublicTimer             = No
  SharedSyncedTimer       = Yes
  DetectionTime           = 0
  InitiateAtLocationSound = CashHackActivate
  ShortcutPower           = Yes
  AcademyClassify         = ACT_SUPERPOWER
End''' % BACKDOOR_MS, '''SpecialPower Hack_SuperweaponBlueScreen
  Enum                    = SPECIAL_EMP_PULSE
  ReloadTime              = %d
  InitiateAtLocationSound = AirRaidSiren
  PublicTimer             = Yes
  ViewObjectDuration      = 40000
  ViewObjectRange         = %d
  RadiusCursorRadius      = %d
  ShortcutPower           = Yes
  AcademyClassify         = ACT_SUPERPOWER
End''' % (BLUE_MS, BLUE_RADIUS, BLUE_RADIUS)]
upgrade = ['''Upgrade Upgrade_Hack%sNetwork
  DisplayName       = UPGRADE:Hack_%sNetwork
  BuildTime         = %.1f
  BuildCost         = %d
  ButtonImage       = %s
  UnitSpecificSound = CIAIntelligenceActivate
End''' % (net, net, NETWORK_TIME, NETWORK_COST, d['image']) for net, d in NETWORKS.items()]
ocl = '''ObjectCreationList Hack_SUPERWEAPON_BlueScreen
  CreateObject
    ObjectNames = Hack_BlueScreenPulse
    Count = 1
  End
End'''

# ---- the faction ---------------------------------------------------------------------------------
pt = blocks(ini('PlayerTemplate.ini'), 'PlayerTemplate')['FactionChina'].replace('PlayerTemplate FactionChina', 'PlayerTemplate ' + FACTION, 1)
for f, v in {'Side': SIDE, 'IntrinsicSciences': 'SCIENCE_CHINA SCIENCE_AMERICA SCIENCE_GLA',
             **{'PurchaseScienceCommandSetRank%d' % r: 'Hack_SCIENCE_CHINA_CommandSetRank%d' % r for r in (1, 3, 8)},
             'SpecialPowerShortcutCommandSet': 'Hack_SpecialPowerShortcutChina', 'DisplayName': 'INI:' + FACTION,
             'StartingBuilding': P + 'ChinaCommandCenter', 'StartingUnit0': P + 'ChinaVehicleDozer', 'OldFaction': 'No',
             'ArmyTooltip': 'TOOLTIP:BioStrategyLong_Hack', 'Features': 'GUI:BioFeatures_Hack'}.items(): pt = put(pt, f, v)

clock = lambda ms: '%d:%02d' % divmod(ms // 1000, 60)
TEXT = {
    'SIDE:' + SIDE: 'China Hacking General', 'INI:' + FACTION: 'China Hacking General',
    'TOOLTIP:BioStrategyLong_Hack': "The Hacking General doesn't build an army. He steals yours",
    'GUI:BioFeatures_Hack': r"Trains every general's workers \n Backdoor steals enemy units \n Script Kiddies and Zero Day \n Server Farm steals powers \n Blue Screen superweapon \n No heavy tanks of his own",
    'OBJECT:Hack_ScriptKiddie': 'Script Kiddie', 'CONTROLBAR:Hack_ConstructScriptKiddie': 'Script &Kiddie',
    'CONTROLBAR:Hack_ToolTipBuildScriptKiddie': r'Cheap hacker who earns a little cash or shuts down enemy buildings \n \n Unarmed',
    'OBJECT:Hack_ZeroDay': 'Zero Day', 'CONTROLBAR:Hack_ConstructZeroDay': '&Zero Day',
    'CONTROLBAR:Hack_ToolTipBuildZeroDay': r'Stealthy master hacker \n \n Captures buildings, steals cash and disables vehicles from long range',
    'OBJECT:Hack_ServerFarm': 'Server Farm', 'CONTROLBAR:Hack_ConstructServerFarm': 'Server &Farm',
    'CONTROLBAR:Hack_ToolTipBuildServerFarm': r"Earns cash, houses %d hackers and steals other factions' powers \n \n Limit: 3" % FARM_HACKERS,
    'OBJECT:Hack_BlueScreen': 'Blue Screen', 'CONTROLBAR:Hack_ConstructBlueScreen': '&Blue Screen',
    'CONTROLBAR:Hack_ToolTipBuildBlueScreen': r'Superweapon that shuts down a whole base \n \n Countdown Timer: %s' % clock(BLUE_MS),
    'GUI:Hack_BlueScreen': 'Blue Screen',
    'CONTROLBAR:Hack_ToolTipBlueScreen': r'Disables all vehicles and enemy buildings in a huge area for %d seconds \n \n Power plants keep running \n Your own vehicles are not safe' % (BLUE_DISABLE_MS // 1000),
    'GUI:Hack_Backdoor': 'Backdoor', 'SCIENCE:Hack_Backdoor': 'Backdoor',
    'CONTROLBAR:Hack_ToolTipBackdoor': r'Takes over one enemy unit for good \n \n Countdown Timer: %s' % clock(BACKDOOR_MS),
    'CONTROLBAR:Hack_ToolTipScienceBackdoor': r'Take over one enemy unit for good \n \n Deploy from: Command Center',
}
for net, d in NETWORKS.items():
    TEXT['UPGRADE:Hack_%sNetwork' % net] = 'Hack %s Network' % net
    TEXT['CONTROLBAR:Hack_%sNetwork' % net] = 'Hack ' + d['label']
    TEXT['CONTROLBAR:Hack_ToolTip%sNetwork' % net] = 'Steals the %s powers' % d['text']

all_sets = list(cs.values()) + extra_sets
check(new.values(), all_sets, btn, OBJECTS, SETS, BUTTONS, P)
images = set(re.findall(r'^MappedImage[ \t]+(\S+)', '\n'.join(v.decode('latin-1') for k, v in RAW.items() if 'mappedimages' in k), re.M))
for b in btn: assert field(b, 'ButtonImage') in images, ('missing picture', field(b, 'ButtonImage'))
D, F = 'Data/INI/', '/HackingGeneral.ini'
package(HERE, OUT, {D+'Object'+F: new.values(), D+'Object/TechBuildings.ini': add_side('tech', 'China', SIDE), D+'Eva.ini': add_side('eva', 'China', SIDE),
    D+'CommandSet'+F: all_sets, D+'CommandButton'+F: btn, D+'Science'+F: science, D+'SpecialPower'+F: power, D+'Upgrade'+F: upgrade,
    D+'ObjectCreationList'+F: ocl, D+'PlayerTemplate'+F: pt, D+'ControlBarScheme'+F: control_bars('China', SIDE, P),
    **portrait(FACTION, os.path.join(HERE, 'art', 'portrait.png'))}, TEXT)
print('%d objects, %d buttons, %d command sets -> %s' % (len(new), len(btn), len(all_sets), OUT)); print(' '.join(sorted(new)))
