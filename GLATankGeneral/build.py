#!/usr/bin/env python3
"""Builds !GLATankGeneral.big: a GLA general who lives off tanks and battlefield scrap.
Usage: python3 build.py [output.big]"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from modkit import *
import scavenger_model, w3dkit

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '!GLATankGeneral.big')
P, SIDE = 'Armr_', 'GLATankGeneral'

# ---- balance knobs -------------------------------------------------------------------------------
STATS = {
    'GLATankScorpion':           dict(BuildCost=500, BuildTime=6.0),
    'GLATankMarauder':           dict(BuildCost=750, BuildTime=9.0, Health=550),
    'GLATankScavenger':          dict(BuildCost=850, BuildTime=10.0, Health=450),
    'GLAInfantryRebel':          dict(BuildCost=200),
    'GLAInfantryTunnelDefender': dict(BuildCost=400),
}
DROPPED = {'GLAInfantryAngryMobNexus', 'GLAVehicleRocketBuggy', 'GLAVehicleScudLauncher', 'GLAVehicleBombTruck'}
CRATES = {1: 4, 2: 7, 3: 10}           # scrap crates per Scrap Drop level
DROP_RELOAD_MS, CRATE_LIFE_MS = 180000, 90000

# ---- source data ---------------------------------------------------------------------------------
OBJECTS = {}
for f in ('FactionBuilding', 'GLAInfantry', 'GLAVehicle', 'ChinaVehicle'): OBJECTS.update(blocks(ini('Object\\%s.ini' % f), 'Object'))
SETS, BUTTONS = blocks(ini('CommandSet.ini'), 'CommandSet'), blocks(ini('CommandButton.ini'), 'CommandButton')
refs = lambda cs: re.findall(r'^[ \t]*\d+[ \t]*=[ \t]*(\S+)', cs, re.M)

# everything the plain GLA can build, starting at the command center (sets can be named by any module)
clone, todo, used = set(), ['GLACommandCenter'], set()
while todo:
    n = todo.pop()
    if n in clone or n in DROPPED: continue
    clone.add(n)
    for cs in set(re.findall(r'\w+', re.sub(r';[^\n]*', '', OBJECTS[n]))) & set(SETS):
        used.add(cs)
        for b in refs(SETS[cs]):
            o = field(BUTTONS.get(b, ''), 'Object')
            if o and field(BUTTONS[b], 'Command') in ('UNIT_BUILD', 'DOZER_CONSTRUCT'): todo.append(o)

builds = lambda b: field(BUTTONS.get(b, ''), 'Command') in ('UNIT_BUILD', 'DOZER_CONSTRUCT')
buttons = {b for s in used for b in refs(SETS[s]) if builds(b) and field(BUTTONS[b], 'Object') in clone}
sets = {s for s in used if any(b in buttons for b in refs(SETS[s]))} | (used & clone)  # a few sets share their name with the unit
pattern = re.compile(r'(?<![\w:])(%s)(?!\w)' % '|'.join(sorted(clone | buttons | sets, key=len, reverse=True)))
cloned = lambda t: pattern.sub(lambda m: P + m.group(1), t)
own_side = lambda t: re.sub(r'^([ \t]*Side[ \t]*=[ \t]*)(GLA|China)\b', r'\g<1>' + SIDE, t, flags=re.M)

# ---- objects -------------------------------------------------------------------------------------
new = {n: own_side(cloned(OBJECTS[n])) for n in sorted(clone)}

cc = new['GLACommandCenter']
cc = swap(cc, 'SuperweaponRebelAmbush', 'Armr_SuperweaponScrapDrop')
for n in (1, 2, 3): cc = re.sub(r'SCIENCE_RebelAmbush%d(\s+)SUPERWEAPON_RebelAmbush%d' % (n, n), r'SCIENCE_ScrapDrop%d\1Armr_SUPERWEAPON_ScrapDrop%d' % (n, n), cc)
cc = re.sub(r'\bSUPERWEAPON_RebelAmbush1', 'Armr_SUPERWEAPON_ScrapDrop1', cc)
assert 'Ambush' not in cc
new['GLACommandCenter'] = cc

m = new['GLATankMarauder']
m, k = re.subn(r'^[ \t]*Science[ \t]*=[ \t]*SCIENCE_MarauderTank[^\n]*\n', '', m, flags=re.M); assert k == 1
new['GLATankMarauder'] = m

# The Scavenger: a salvaged Battlemaster hull whose gun improves the most from scrap
t = own_side(OBJECTS['ChinaTankBattleMaster']).replace('Object ChinaTankBattleMaster', 'Object Armr_GLATankScavenger', 1)
for tag in ('ModuleTag_04', 'ModuleTag_06', 'ModuleTag_07', 'ModuleVet_01'): t = drop_module(t, tag)
t = re.sub(r'^[ \t]*(UpgradeCameo[123]|Locomotor[ \t]*=[ \t]*SET_NORMAL_UPGRADED)\b[^\n]*\n', '', t, flags=re.M)
t = re.sub(r'^([ \t]*Draw[ \t]*=[ \t]*W3DTankDraw)', r'  UpgradeCameo1 = Upgrade_GLAJunkRepair\n\n\1', t, count=1, flags=re.M)
t = put(t, 'DisplayName', 'OBJECT:Armr_Scavenger')
t = put(t, 'CommandSet', 'GLATankMarauderCommandSet')
t = swap(t, 'ChinaWarFactory', P + 'GLAArmsDealer')
t = t.replace('BattleMasterTankVoice', 'MarauderTankVoice').replace('BattleMasterTankMoveStart', 'MarauderTankMoveStart')
t, k = re.subn(r'^([ \t]*KindOf[ \t]*=[ \t]*PRELOAD[^\n;]*?VEHICLE)', r'\1 SALVAGER WEAPON_SALVAGER', t, flags=re.M); assert k == 1
t, k = re.subn(r'^  WeaponSet\b.*?^  End[^\n]*\n', ''.join('''  WeaponSet
    Conditions = %s
    Weapon = PRIMARY %s
  End
''' % w for w in (('None', 'BattleMasterTankGun'), ('CRATEUPGRADE_ONE', 'MarauderTankGunUpgradeOne'), ('CRATEUPGRADE_TWO', 'OverlordTankGun'))), t, flags=re.M | re.S); assert k == 1
# its look follows its scrap level: stock turret, then the Marauder's single and twin barrel scrap turrets
MODELS = scavenger_model.build()
LOOKS = {'': ('Turret01', 'Muzzle', 'Barrel', 'MuzzleFX'), 'WEAPONSET_CRATEUPGRADE_ONE': ('TurretUp01', 'BarrelUp01MS', 'BarrelUp01', 'BarrelUp01FX'),
         'WEAPONSET_CRATEUPGRADE_TWO': ('TurretUp02', 'BarrelUp02MS', 'BarrelUp02', 'BarrelUp02FX')}
FLASHES = {'': ['MuzzleFX01'], 'WEAPONSET_CRATEUPGRADE_ONE': ['BarrelUp01FX01'], 'WEAPONSET_CRATEUPGRADE_TWO': ['BarrelUp02FX01', 'BarrelUp02FX02']}
draw = '  Draw = W3DTankDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n'
for look, (turret, muzzle, barrel, flash) in LOOKS.items():
    for damage, model in (('', 'ARMRSCAV'), ('REALLYDAMAGED', 'ARMRSCAV_D'), ('RUBBLE', 'ARMRSCAV_D')):
        hide = [l[0] for l in LOOKS.values() if l[0] != turret] + FLASHES[look]
        meshes, bones = [n.upper() for n in w3dkit.Model(model).meshes], [w3dkit.z(p[:16]).upper() for p in w3dkit.Model(model).pivots]
        assert all(h.upper() in meshes for h in hide + [turret]), hide
        assert all(any(b.startswith(n.upper() + '01') for b in bones) for n in (muzzle, barrel, flash)), look
        cond = ' '.join(c for c in (damage, look) if c)
        draw += ('    ConditionState = %s\n' % cond if cond else '    DefaultConditionState\n') + '''      Model = %s
      Turret = %s
      ShowSubObject = %s
      HideSubObject = %s
      WeaponFireFXBone = PRIMARY %s
      WeaponRecoilBone = PRIMARY %s
      WeaponMuzzleFlash = PRIMARY %s
      WeaponLaunchBone = PRIMARY %s
    End
''' % (model, turret, turret, ' '.join(hide), muzzle, barrel, flash, muzzle)
draw += '    TrackMarks = EXTnkTrack.tga\n  End\n'
t, k = re.subn(r'^  Draw[ \t]*=[ \t]*W3DTankDraw ModuleTag_01.*?^  End[^\n]*\n', lambda m: draw, t, flags=re.M | re.S); assert k == 1
t, k = re.subn(r'^(  Geometry[ \t]*=[ \t]*BOX)', '''  Behavior = AutoHealBehavior ModuleTag_JunkRepair
    HealingAmount = 2
    HealingDelay = 1000
    TriggeredBy = Upgrade_GLAJunkRepair
  End

\\1''', t, flags=re.M); assert k == 1
new['GLATankScavenger'] = t
for n, s in STATS.items(): new[n] = stats(new[n], **s)

# scrap that waits longer to be collected than the usual 30 seconds
crate = blocks(ini('Crate.ini'), 'Object')['SalvageCrate'].replace('Object SalvageCrate', 'Object Armr_ScrapCrate', 1)
new['ScrapCrate'] = stats(crate, MinLifetime=CRATE_LIFE_MS, MaxLifetime=CRATE_LIFE_MS + 5000)

# ---- command sets and buttons --------------------------------------------------------------------
def keep(cs):  # drop the lines that would build a removed unit
    return '\n'.join(l for l in cs.split('\n') if not any(builds(b) and field(BUTTONS[b], 'Object') in DROPPED for b in refs(l)))
cs = {s: cloned(keep(SETS[s])) for s in sorted(sets)}
cs['GLACommandCenterCommandSet'] = swap(cs['GLACommandCenterCommandSet'], 'Command_Ambush', 'Armr_Command_ScrapDrop')
cs['GLAArmsDealerCommandSet'] = '''CommandSet Armr_GLAArmsDealerCommandSet
  1  = Armr_Command_ConstructGLATankScorpion
  2  = Armr_Command_ConstructGLAVehicleTechnical
  3  = Armr_Command_ConstructGLATankMarauder
  4  = Armr_Command_ConstructGLAVehicleQuadCannon
  5  = Armr_Command_ConstructGLATankScavenger
  6  = Armr_Command_ConstructGLAVehicleToxinTruck
  7  = Armr_Command_ConstructGLAVehicleRadarVan
  8  = Armr_Command_ConstructGLAVehicleBattleBus
  9  = Armr_Command_ConstructGLAVehicleCombatBike
  10 = Command_UpgradeGLAScorpionRocket
  13 = Command_SetRallyPoint
  14 = Command_Sell
End'''
cut = lambda s: re.split(r'^E[Nn][Dd]', s, flags=re.M)[0] + 'End'
rank3, k = re.subn(r'Command_PurchaseScienceRebelAmbush(\d)', r'Armr_Command_PurchaseScienceScrapDrop\1', cut(SETS['SCIENCE_GLA_CommandSetRank3'])); assert k == 3
extra_sets = ['CommandSet Armr_SCIENCE_GLA_CommandSetRank1\n  1 = Command_PurchaseScienceTechnicalTraining\nEnd',
              rank3.replace('CommandSet SCIENCE_', 'CommandSet Armr_SCIENCE_'),
              swap(cut(SETS['SpecialPowerShortcutGLA']), 'Command_AmbushFromShortcut', 'Armr_Command_ScrapDropFromShortcut').replace('CommandSet Special', 'CommandSet Armr_Special')]

btn = [cloned(BUTTONS[b]) for b in sorted(buttons)]
btn.append('''CommandButton Armr_Command_ConstructGLATankScavenger
  Command          = UNIT_BUILD
  Object           = Armr_GLATankScavenger
  TextLabel        = CONTROLBAR:Armr_ConstructScavenger
  ButtonImage      = SNBattlemaster
  ButtonBorderType = BUILD
  DescriptLabel    = CONTROLBAR:Armr_ToolTipBuildScavenger
End''')
for suffix, command, label, border in (('', 'SPECIAL_POWER', 'CONTROLBAR:Armr_ScrapDrop', '  ButtonBorderType  = ACTION\n'),
                                       ('FromShortcut', 'SPECIAL_POWER_FROM_SHORTCUT', 'GUI:Armr_SuperweaponScrapDrop', '')):
    btn.append('''CommandButton Armr_Command_ScrapDrop%s
  Command           = %s
  SpecialPower      = Armr_SuperweaponScrapDrop
  Options           = NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND
  Science           = SCIENCE_ScrapDrop1 SCIENCE_ScrapDrop2 SCIENCE_ScrapDrop3
  TextLabel         = %s
  ButtonImage       = SSJunkRepair
%s  DescriptLabel     = CONTROLBAR:Armr_ToolTipScrapDrop
  RadiusCursorType  = AMBUSH
  InvalidCursorName = GenericInvalid
End''' % (suffix, command, label, border))
for n in CRATES:
    btn.append('''CommandButton Armr_Command_PurchaseScienceScrapDrop%d
  Command          = PURCHASE_SCIENCE
  Science          = SCIENCE_ScrapDrop%d
  ButtonImage      = SSJunkRepair
  ButtonBorderType = UPGRADE
End''' % (n, n))

# ---- Scrap Drop ----------------------------------------------------------------------------------
science = ['''Science SCIENCE_ScrapDrop%d
  PrerequisiteSciences = %s SCIENCE_Rank3
  SciencePurchasePointCost = 1
  IsGrantable = Yes
  DisplayName = SCIENCE:Armr_ScrapDrop%d
  Description = CONTROLBAR:Armr_ToolTipScienceScrapDrop
End''' % (n, 'SCIENCE_GLA' if n == 1 else 'SCIENCE_ScrapDrop%d' % (n - 1), n) for n in CRATES]
power = '''SpecialPower Armr_SuperweaponScrapDrop
  Enum                = SPECIAL_CRATE_DROP
  ReloadTime          = %d   ; in milliseconds
  RequiredScience     = SCIENCE_ScrapDrop1
  PublicTimer         = No
  SharedSyncedTimer   = Yes
  RadiusCursorRadius  = 50
  ShortcutPower       = Yes
  AcademyClassify     = ACT_SUPERPOWER
End''' % DROP_RELOAD_MS
ocl = ['''ObjectCreationList Armr_SUPERWEAPON_ScrapDrop%d
  CreateObject
    ObjectNames = Armr_ScrapCrate
    Count = %d
    SpreadFormation = Yes
    MinDistanceAFormation = 25.0
    MinDistanceBFormation = 35.0
    MaxDistanceFormation = 400.0
    FadeIn = Yes
    FadeTime = 2000
    DiesOnBadLand = Yes
  End
End''' % kv for kv in CRATES.items()]

# ---- the faction ---------------------------------------------------------------------------------
pt = blocks(ini('PlayerTemplate.ini'), 'PlayerTemplate')['FactionGLA'].replace('PlayerTemplate FactionGLA', 'PlayerTemplate FactionGLATankGeneral', 1)
for k, v in {'Side': SIDE, 'PurchaseScienceCommandSetRank1': 'Armr_SCIENCE_GLA_CommandSetRank1',
             'PurchaseScienceCommandSetRank3': 'Armr_SCIENCE_GLA_CommandSetRank3',
             'SpecialPowerShortcutCommandSet': 'Armr_SpecialPowerShortcutGLA', 'DisplayName': 'INI:FactionGLATankGeneral',
             'StartingBuilding': P + 'GLACommandCenter', 'StartingUnit0': P + 'GLAInfantryWorker', 'OldFaction': 'No',
             'ArmyTooltip': 'TOOLTIP:BioStrategyLong_Armr', 'Features': 'GUI:BioFeatures_Armr'}.items(): pt = put(pt, k, v)

TEXT = {
    'SIDE:' + SIDE: 'GLA Tank General', 'INI:FactionGLATankGeneral': 'GLA Tank General',
    'TOOLTIP:BioStrategyLong_Armr': 'The Tank General rolls over the enemy with armor built from battlefield scrap',
    'GUI:BioFeatures_Armr': r'Scavenger Tank \n Cheaper Scorpions \n Marauders without a promotion \n Scrap Drop \n No artillery or Angry Mobs \n Costlier infantry',
    'OBJECT:Armr_Scavenger': 'Scavenger Tank', 'CONTROLBAR:Armr_ConstructScavenger': 'Sca&venger Tank',
    'CONTROLBAR:Armr_ToolTipBuildScavenger': r'Medium tank with a gun that improves greatly with scrap \n \n Strong vs. vehicles \n Weak vs. aircraft',
    'CONTROLBAR:Armr_ScrapDrop': 'Scra&p Drop', 'GUI:Armr_SuperweaponScrapDrop': 'Scrap Drop',
    'CONTROLBAR:Armr_ToolTipScrapDrop': r'Scatters scrap for your vehicles to collect \n \n Countdown Timer: %d:%02d' % divmod(DROP_RELOAD_MS // 1000, 60),
    'CONTROLBAR:Armr_ToolTipScienceScrapDrop': r'Scatter scrap anywhere for your vehicles to collect \n \n ' +
        r' \n '.join('Rank %d: %d crates' % kv for kv in CRATES.items()) + r' \n \n Deploy from: Command Center'}
for n in CRATES: TEXT['SCIENCE:Armr_ScrapDrop%d' % n] = 'Scrap Drop %d' % n

all_sets = list(cs.values()) + extra_sets
check(new.values(), all_sets, btn, OBJECTS, SETS, BUTTONS, P)
D, F = 'Data/INI/', '/GLATankGeneral.ini'
package(HERE, OUT, {D+'Object'+F: new.values(), D+'Object/TechBuildings.ini': add_side('tech', 'GLA', SIDE), D+'Eva.ini': add_side('eva', 'GLA', SIDE),
    D+'CommandSet'+F: all_sets, D+'CommandButton'+F: btn, D+'Science'+F: science, D+'SpecialPower'+F: power, D+'ObjectCreationList'+F: ocl,
    D+'PlayerTemplate'+F: pt, D+'ControlBarScheme'+F: control_bars('GLA', SIDE, P),
    **portrait('FactionGLATankGeneral', os.path.join(HERE, 'portrait.png')),
    **{'Art/W3D/%s.W3D' % n: d for n, d in MODELS.items()}}, TEXT)
print('%d objects, %d buttons, %d command sets -> %s' % (len(new), len(btn), len(all_sets), OUT)); print(' '.join(sorted(new)))
