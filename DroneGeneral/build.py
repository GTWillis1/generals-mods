#!/usr/bin/env python3
"""Builds !DroneGeneral.big: a new USA "Drone General" for Zero Hour.

It clones the plain USA faction's buildings and units under a Dron_ prefix (the way EA built its own
generals), then applies the drone changes below. Everything new goes in its own files, except Eva.ini and
TechBuildings.ini, which the engine cannot extend, so patched copies are shipped.

Usage: python3 build.py [output.big]
"""
import os, re, shutil, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.expanduser('~/GeneralsX/GeneralsZH')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '!DroneGeneral.big')
STAGE = os.path.join(HERE, 'stage')
P, SIDE = 'Dron_', 'AmericaDroneGeneral'

# ---- balance knobs -------------------------------------------------------------------------------
STATS = {  # object: {field: value}
    'AmericaVehicleSentryDrone':       {'BuildCost': 700, 'BuildTime': 8.0, 'Health': 400},
    'AmericaVehicleGuardianDrone':     {'BuildCost': 800, 'BuildTime': 9.0, 'Health': 380},
    'AmericaVehicleRepairDrone':       {'BuildCost': 600, 'BuildTime': 8.0, 'Health': 200},
    'AmericaInfantryRanger':           {'BuildCost': 300, 'HealthScale': 0.75},
    'AmericaInfantryMissileDefender':  {'BuildCost': 400, 'HealthScale': 0.75},
}
DROP = {1: dict(sentry=2, guardian=0), 2: dict(sentry=2, guardian=1), 3: dict(sentry=3, guardian=2)}
DROP_RELOAD_MS = 240000
REPAIR_PER_SECOND, REPAIR_RADIUS = 10, 120

# ---- read the game's INI files -------------------------------------------------------------------
def read_big(path):
    d = open(path, 'rb').read(); n = struct.unpack('>I', d[8:12])[0]; p = 16; files = {}
    for _ in range(n):
        off, size = struct.unpack('>II', d[p:p+8]); e = d.index(b'\0', p + 8)
        files[d[p+8:e].decode('latin-1').lower()] = d[off:off+size]; p = e + 1
    return files

RAW = read_big(os.path.join(GAME, 'INIZH.big'))
def ini(name): return RAW['data\\ini\\' + name.lower()].decode('latin-1').replace('\r\n', '\n')

def blocks(text, kind):
    """Top-level blocks of one kind. EA's files close them with an unindented End."""
    found = {}
    for m in re.finditer(r'^%s[ \t]+(\S+)[^\n]*\n.*?^End[ \t]*(?:;[^\n]*)?$' % kind, text, re.S | re.M | re.I):
        body = m.group(0)
        assert len(re.findall(r'^%s[ \t]+\S' % kind, body, re.M)) == 1, (kind, m.group(1), 'unclosed block')
        found[m.group(1)] = body
    return found

OBJECTS = {}
for name in ('FactionBuilding', 'AmericaVehicle', 'AmericaInfantry', 'AmericaAir', 'AmericaMiscUnit'):
    OBJECTS.update(blocks(ini('Object\\%s.ini' % name), 'Object'))
SETS = blocks(ini('CommandSet.ini'), 'CommandSet')
BUTTONS = blocks(ini('CommandButton.ini'), 'CommandButton')

def field(body, name):
    m = re.search(r'^[ \t]*%s[ \t]*=[ \t]*(\S+)' % name, body, re.M); return m and m.group(1)
def put(body, name, value):
    new, n = re.subn(r'^([ \t]*%s[ \t]*=[ \t]*)\S+' % name, lambda m: m.group(1) + str(value), body, count=1, flags=re.M)
    assert n == 1, ('field not found', name); return new
def swap(body, old, new):
    assert body.count(old) == 1, (body.count(old), old); return body.replace(old, new)

# ---- find everything the USA can build, starting at the command center ---------------------------
clone, todo, sets_used = set(), ['AmericaCommandCenter', 'AmericaVehicleGuardianDrone', 'AmericaVehicleRepairDrone'], set()
while todo:
    name = todo.pop()
    if name in clone: continue
    assert name in OBJECTS, name
    clone.add(name)
    for cs in re.findall(r'^[ \t]*CommandSet[ \t]*=[ \t]*(\S+)', OBJECTS[name], re.M):
        if cs not in SETS: continue
        sets_used.add(cs)
        for b in re.findall(r'=[ \t]*(\S+)', SETS[cs]):
            o = field(BUTTONS.get(b, ''), 'Object')
            if o and o.startswith('America'): todo.append(o)
DROPPED = {'AmericaTankCrusader', 'AmericaTankPaladin', 'AmericaTankMicrowave', 'AmericaVehicleMedic'}
clone -= DROPPED

buttons = {b for b, t in BUTTONS.items() if b.startswith('Command_') and field(t, 'Object') in clone}
buttons = {b for b in buttons if any(re.search(r'=[ \t]*%s\b' % b, SETS[s]) for s in sets_used)}
sets = {s for s in sets_used if any(re.search(r'=[ \t]*%s\b' % b, SETS[s]) for b in buttons)} | {'AmericaCommandCenterCommandSet'}
rename = clone | buttons | sets
pattern = re.compile(r'(?<![\w:])(%s)(?![\w])' % '|'.join(sorted(map(re.escape, rename), key=len, reverse=True)))
def cloned(text): return pattern.sub(lambda m: P + m.group(1), text)

# ---- objects -------------------------------------------------------------------------------------
new = {}
for name in sorted(clone):
    new[name] = re.sub(r'^([ \t]*Side[ \t]*=[ \t]*)America\b', r'\g<1>' + SIDE, cloned(OBJECTS[name]), flags=re.M)

cc = new['AmericaCommandCenter']
cc = swap(cc, '  Behavior = ProductionUpdate ModuleTag_11', '''  ; Sentry Drones come armed: the player owns the gun upgrade from the start
  Behavior = GrantUpgradeCreate ModuleTag_DroneGun
    UpgradeToGrant    = Upgrade_AmericaSentryDroneGun
    ExemptStatus      = UNDER_CONSTRUCTION
  End
  Behavior = ProductionUpdate ModuleTag_11''')
cc = swap(cc, 'SpecialPowerTemplate = SuperweaponParadropAmerica', 'SpecialPowerTemplate = Dron_SuperweaponDroneDrop')
for n in (1, 2, 3): cc = cc.replace('SCIENCE_Paradrop%d SUPERWEAPON_Paradrop%d' % (n, n), 'SCIENCE_DroneDrop%d Dron_SUPERWEAPON_DroneDrop%d' % (n, n))
cc = re.sub(r'(OCL[ \t]*=[ \t]*)SUPERWEAPON_Paradrop1', r'\1Dron_SUPERWEAPON_DroneDrop1', cc)
assert 'Paradrop' not in cc
new['AmericaCommandCenter'] = cc

VOICE = '''  VoiceSelect = SentryDroneVoiceSelect
  VoiceMove = SentryDroneVoiceMove
  VoiceGuard = SentryDroneVoiceMove
  VoiceAttack = SentryDroneVoiceMove
  SoundMoveStart = SentryDroneMoveStart
'''
SILENT = '''  VoiceSelect = NoSound
  VoiceMove = NoSound
  VoiceAttack = NoSound
  SoundMoveStart = NoSound
'''
CAMEO = '''  SelectPortrait = %s
  ButtonImage    = %s
  UpgradeCameo1  = Upgrade_AmericaDroneArmor

  Draw = W3DTankDraw ModuleTag_01
'''
g = new['AmericaVehicleGuardianDrone']
g = swap(g, '  Draw = W3DTankDraw ModuleTag_01\n', CAMEO % ('SASentryUpgr_L', 'SASentryUpgr'))
g = swap(g, 'WeaponFireFXBone = PRIMARY TurretMS', 'HideSubObject = TURRETUP01\n      WeaponFireFXBone = PRIMARY TurretMS\n      WeaponLaunchBone = PRIMARY TurretMS')
g = swap(g, SILENT, VOICE)
g = swap(g, '  IsTrainable     = No\n', '  IsTrainable     = No\n  CrusherLevel    = 1\n  CrushableLevel  = 2\n  CommandSet      = AmericaVehicleSentryDroneCommandSet\n')
g = swap(g, 'VEHICLE SCORE', 'VEHICLE SCORE ATTACK_NEEDS_LINE_OF_SIGHT DRONE')
new['AmericaVehicleGuardianDrone'] = g

r = new['AmericaVehicleRepairDrone']
r = swap(r, '  Draw = W3DTankDraw ModuleTag_01\n', CAMEO % ('SSRepairDrone', 'SSRepairDrone'))
r = swap(r, SILENT, VOICE)
r = re.sub(r'  WeaponSet\n.*?\n  End\n', '', r, count=1, flags=re.S)
r = swap(r, '  IsTrainable     = Yes  ;Can gain experience\n', '  IsTrainable     = No\n  CrushableLevel  = 2\n  CommandSet      = Dron_RepairDroneCommandSet\n')
r = swap(r, 'SELECTABLE CAN_ATTACK CAN_CAST_REFLECTIONS VEHICLE SCORE DRONE NO_SELECT', 'SELECTABLE CAN_CAST_REFLECTIONS VEHICLE SCORE DRONE')
r = re.sub(r'(Behavior = AIUpdateInterface ModuleTag_03\n).*?(\n  End\n)', r'\1    AutoAcquireEnemiesWhenIdle = No\2', r, count=1, flags=re.S)
r = swap(r, 'BasicTankLocomotor', 'HumveeLocomotor')
r = swap(r, '  Geometry = BOX', '''  Behavior = AutoHealBehavior ModuleTag_RepairField
    HealingAmount     = %d
    HealingDelay      = 1000 ; msec
    Radius            = %d.0
    StartsActive      = Yes
    KindOf            = VEHICLE
    ForbiddenKindOf   = AIRCRAFT
    SkipSelfForHealing = Yes
  End

  Geometry = BOX''' % (REPAIR_PER_SECOND, REPAIR_RADIUS))
new['AmericaVehicleRepairDrone'] = r

for name, stats in STATS.items():
    b = new[name]
    for k, v in stats.items():
        if k == 'Health': b = put(put(b, 'MaxHealth', '%.1f' % v), 'InitialHealth', '%.1f' % v)
        elif k == 'HealthScale':
            h = float(field(b, 'MaxHealth')) * v; b = put(put(b, 'MaxHealth', '%.1f' % h), 'InitialHealth', '%.1f' % h)
        else: b = put(b, k, v)
    new[name] = b

# ---- command sets and buttons --------------------------------------------------------------------
cs = {s: cloned(SETS[s]) for s in sorted(sets)}
cs['AmericaCommandCenterCommandSet'] = swap(cs['AmericaCommandCenterCommandSet'], 'Command_Paradrop', 'Dron_Command_DroneDrop')
cs['AmericaWarFactoryCommandSet'] = '''CommandSet Dron_AmericaWarFactoryCommandSet
  1  = Dron_Command_ConstructAmericaVehicleGuardianDrone
  2  = Dron_Command_ConstructAmericaVehicleTomahawk
  3  = Dron_Command_ConstructAmericaVehicleSentryDrone
  4  = Dron_Command_ConstructAmericaVehicleHumvee
  5  = Dron_Command_ConstructAmericaVehicleRepairDrone
  6  = Dron_Command_ConstructAmericaVehicleAvenger
  11 = Command_UpgradeAmericaTOWMissile
  13 = Command_SetRallyPoint
  14 = Command_Sell
End'''
rank3 = SETS['SCIENCE_AMERICA_CommandSetRank3']; shortcut = SETS['SpecialPowerShortcutUSA']
# these EA blocks end in END, so cut them at the first one
cut = lambda s: re.split(r'^END', s, flags=re.M)[0] + 'End'
rank3 = re.sub(r'Command_PurchaseScienceParadrop(\d)', r'Dron_Command_PurchaseScienceDroneDrop\1', cut(rank3))
shortcut = swap(cut(shortcut), 'Command_ParadropFromShortcut', 'Dron_Command_DroneDropFromShortcut')
extra_sets = [
    '''CommandSet Dron_RepairDroneCommandSet
  13 = Command_Guard
  14 = Command_Stop
End''',
    '''CommandSet Dron_SCIENCE_AMERICA_CommandSetRank1
  1 = Command_PurchaseScienceStealthFighter
  2 = Command_PurchaseScienceSpyDrone
End''',
    rank3.replace('CommandSet SCIENCE_', 'CommandSet Dron_SCIENCE_'),
    shortcut.replace('CommandSet SpecialPower', 'CommandSet Dron_SpecialPower')]

btn = [cloned(BUTTONS[b]) for b in sorted(buttons)]
for unit, image in (('GuardianDrone', 'SASentryUpgr'), ('RepairDrone', 'SSRepairDrone')):
    btn.append('''CommandButton Dron_Command_ConstructAmericaVehicle%s
  Command       = UNIT_BUILD
  Object        = Dron_AmericaVehicle%s
  TextLabel     = CONTROLBAR:Dron_Construct%s
  ButtonImage   = %s
  ButtonBorderType        = BUILD
  DescriptLabel           = CONTROLBAR:Dron_ToolTipBuild%s
End''' % (unit, unit, unit, image, unit))
for suffix, command, label, border in (('', 'SPECIAL_POWER', 'CONTROLBAR:Dron_DroneDrop', '  ButtonBorderType    = ACTION\n'),
                                       ('FromShortcut', 'SPECIAL_POWER_FROM_SHORTCUT', 'GUI:Dron_SuperweaponDroneDrop', '')):
    btn.append('''CommandButton Dron_Command_DroneDrop%s
  Command             = %s
  SpecialPower        = Dron_SuperweaponDroneDrop
  Options             = NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND
  Science             = SCIENCE_DroneDrop1 SCIENCE_DroneDrop2 SCIENCE_DroneDrop3
  TextLabel           = %s
  ButtonImage         = SASoloDrone
%s  DescriptLabel       = CONTROLBAR:Dron_ToolTipDroneDrop
  RadiusCursorType    = PARADROP
  InvalidCursorName   = GenericInvalid
End''' % (suffix, command, label, border))
for n in (1, 2, 3):
    btn.append('''CommandButton Dron_Command_PurchaseScienceDroneDrop%d
  Command           = PURCHASE_SCIENCE
  Science           = SCIENCE_DroneDrop%d
  ButtonImage       = SASoloDrone
  ButtonBorderType  = UPGRADE
End''' % (n, n))

# ---- the Drone Drop power ------------------------------------------------------------------------
science = '\n\n'.join('''Science SCIENCE_DroneDrop%d
  PrerequisiteSciences = %s SCIENCE_Rank3
  SciencePurchasePointCost = 1
  IsGrantable = Yes
  DisplayName = SCIENCE:Dron_DroneDrop%d
  Description = CONTROLBAR:Dron_ToolTipScienceDroneDrop
End''' % (n, 'SCIENCE_AMERICA' if n == 1 else 'SCIENCE_DroneDrop%d' % (n - 1), n) for n in (1, 2, 3))
power = '''SpecialPower Dron_SuperweaponDroneDrop
  Enum                = SPECIAL_TANK_PARADROP
  ReloadTime          = %d   ; in milliseconds
  RequiredScience     = SCIENCE_DroneDrop1
  PublicTimer         = No
  SharedSyncedTimer   = Yes
  RadiusCursorRadius  = 50
  ShortcutPower       = Yes
  AcademyClassify     = ACT_SUPERPOWER
End''' % DROP_RELOAD_MS
def payload(d):
    lines = ['    Payload = Dron_AmericaVehicle%s %d' % (u, d[k]) for k, u in (('guardian', 'GuardianDrone'), ('sentry', 'SentryDrone')) if d[k]]
    return '\n'.join(lines)
tank_ocl = blocks(ini('ObjectCreationList.ini'), 'ObjectCreationList')['Tank_SUPERWEAPON_TankParadrop2']
ocl = []
for n, d in DROP.items():
    t = tank_ocl.replace('Tank_SUPERWEAPON_TankParadrop2', 'Dron_SUPERWEAPON_DroneDrop%d' % n).replace('ChinaJetCargoPlane', 'AmericaJetCargoPlane')
    t, k = re.subn(r'^[ \t]*Payload[ \t]*=.*$', payload(d), t, flags=re.M); assert k == 1
    ocl.append(t)

# ---- the faction itself --------------------------------------------------------------------------
pt = blocks(ini('PlayerTemplate.ini'), 'PlayerTemplate')['FactionAmerica']
pt = pt.replace('PlayerTemplate FactionAmerica', 'PlayerTemplate FactionAmericaDroneGeneral', 1)
for k, v in {'Side': SIDE, 'PurchaseScienceCommandSetRank1': 'Dron_SCIENCE_AMERICA_CommandSetRank1',
             'PurchaseScienceCommandSetRank3': 'Dron_SCIENCE_AMERICA_CommandSetRank3',
             'SpecialPowerShortcutCommandSet': 'Dron_SpecialPowerShortcutUSA', 'DisplayName': 'INI:FactionAmericaDroneGeneral',
             'StartingBuilding': P + 'AmericaCommandCenter', 'StartingUnit0': P + 'AmericaVehicleDozer', 'OldFaction': 'No',
             'ArmyTooltip': 'TOOLTIP:BioStrategyLong_Dron', 'Features': 'GUI:BioFeatures_Dron'}.items(): pt = put(pt, k, v)

schemes = [b for b in blocks(ini('ControlBarScheme.ini'), 'ControlBarScheme').values() if re.search(r'^[ \t]*Side[ \t]+America[ \t]*$', b, re.M)]
assert schemes, 'no USA control bar'
scheme = []
for b in schemes:
    b = re.sub(r'^(ControlBarScheme[ \t]+)(\S+)', r'\1Dron_\2', b, count=1)
    scheme.append(re.sub(r'^([ \t]*Side[ \t]+)America[ \t]*$', r'\g<1>' + SIDE, b, flags=re.M))

eva, n_eva = re.subn(r'(^[ \t]*SideSounds[^\n]*\n[ \t]*Side[ \t]*=[ \t]*)America([ \t]*\n.*?^[ \t]*End[^\n]*\n)',
                     lambda m: m.group(0) + '\n' + m.group(1) + SIDE + m.group(2), ini('Eva.ini'), flags=re.M | re.S)
tech, n_tech = re.subn(r'^([ \t]*FactionOCL[ \t]*=[ \t]*Faction:)America([ \t]+OCL:\S+[^\n]*\n)',
                       lambda m: m.group(0) + m.group(1) + SIDE + m.group(2), ini('Object\\TechBuildings.ini'), flags=re.M)
assert n_eva > 10 and n_tech >= 1, (n_eva, n_tech)

TEXT = {
    'SIDE:' + SIDE: 'USA Drone General', 'INI:FactionAmericaDroneGeneral': 'USA Drone General',
    'TOOLTIP:BioStrategyLong_Dron': 'The Drone General fights with cheap, tough machines and has little use for infantry',
    'GUI:BioFeatures_Dron': r'Guardian Drone \n Repair Drone \n Sentry Drones start armed \n Drone Drop \n No heavy tanks \n Weaker, costlier infantry',
    'CONTROLBAR:Dron_ConstructGuardianDrone': '&Guardian Drone', 'CONTROLBAR:Dron_ConstructRepairDrone': '&Repair Drone',
    'CONTROLBAR:Dron_ToolTipBuildGuardianDrone': r'Unmanned light tank \n \n Strong vs. vehicles \n Weak vs. infantry',
    'CONTROLBAR:Dron_ToolTipBuildRepairDrone': r'Repairs all nearby ground vehicles \n \n Unarmed',
    'CONTROLBAR:Dron_DroneDrop': 'Drone Dro&p', 'GUI:Dron_SuperweaponDroneDrop': 'Drone Drop',
    'CONTROLBAR:Dron_ToolTipDroneDrop': r'Drops combat drones by plane \n \n Countdown Timer: %d:%02d' % divmod(DROP_RELOAD_MS // 1000, 60),
    'CONTROLBAR:Dron_ToolTipScienceDroneDrop': r'Drop drones from the air \n \n ' + r' \n '.join(
        'Rank %d: %s' % (n, ' and '.join('%d %s' % (d[k], u + ('s' if d[k] > 1 else '')) for k, u in (('sentry', 'Sentry Drone'), ('guardian', 'Guardian Drone')) if d[k]))
        for n, d in DROP.items()) + r' \n \n Deploy from: Command Center',
}
for n in (1, 2, 3): TEXT['SCIENCE:Dron_DroneDrop%d' % n] = 'Drone Drop %d' % n

# ---- self-checks ---------------------------------------------------------------------------------
alltext = '\n'.join(list(new.values()) + list(cs.values()) + extra_sets + btn)
defined_buttons = set(BUTTONS) | {re.match(r'CommandButton (\S+)', b).group(1) for b in btn}
for s in list(cs.values()) + extra_sets:
    for slot, b in re.findall(r'^[ \t]*(\d+)[ \t]*=[ \t]*(\S+)', s, re.M): assert b in defined_buttons, ('missing button', b)
defined_sets = set(SETS) | {re.match(r'CommandSet (\S+)', s).group(1) for s in list(cs.values()) + extra_sets}
for o in new.values():
    for s in re.findall(r'^[ \t]*CommandSet[ \t]*=[ \t]*(\S+)', o, re.M): assert s in defined_sets, ('missing set', s)
    pre = re.search(r'^  Prerequisites\n(.*?)^  End', o, re.M | re.S)
    for q in re.findall(r'Object[ \t]*=[ \t]*([^;\n]+)', pre.group(1)) if pre else []:
        for t in q.split(): assert t[len(P):] in new, ('prerequisite outside faction', t)

# ---- write and pack ------------------------------------------------------------------------------
shutil.rmtree(STAGE, ignore_errors=True)
def write(rel, text):
    path = os.path.join(STAGE, rel); os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='latin-1', newline='').write(text.rstrip('\n').replace('\n', '\r\n') + '\r\n')
J = '\n\n'.join
write('Data/INI/Object/DroneGeneral.ini', J(new.values()))
write('Data/INI/Object/TechBuildings.ini', tech)
write('Data/INI/CommandSet/DroneGeneral.ini', J(list(cs.values()) + extra_sets))
write('Data/INI/CommandButton/DroneGeneral.ini', J(btn))
write('Data/INI/Science/DroneGeneral.ini', science)
write('Data/INI/SpecialPower/DroneGeneral.ini', power)
write('Data/INI/ObjectCreationList/DroneGeneral.ini', J(ocl))
write('Data/INI/PlayerTemplate/DroneGeneral.ini', pt)
write('Data/INI/ControlBarScheme/DroneGeneral.ini', J(scheme))
write('Data/INI/Eva.ini', eva)
write('Data/patch.str', J('%s\n"%s"\nEND' % kv for kv in TEXT.items()))
sys.path.insert(0, os.path.join(HERE, '..')); import modkit
for rel, content in modkit.portrait('FactionAmericaDroneGeneral', os.path.join(HERE, 'portrait.png')).items():
    if isinstance(content, str): write(rel, content); continue
    os.makedirs(os.path.dirname(os.path.join(STAGE, rel)), exist_ok=True); open(os.path.join(STAGE, rel), 'wb').write(content)
if os.path.exists(OUT): os.remove(OUT)
subprocess.run([sys.executable, os.path.join(HERE, '..', 'bigtool.py'), 'pack', STAGE, OUT], check=True)
print('%d objects, %d buttons, %d command sets, %d voice events -> %s' % (len(new), len(btn), len(cs) + len(extra_sets), n_eva, OUT))
print(' '.join(sorted(new)))
