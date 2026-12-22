"""The Scavenger's models: Battlemaster hull and turret, plus the Marauder's two scrap turrets, scaled to fit."""
from w3dkit import *
SCALE = 0.82
MOUNT = {'TURRETUP01': (3.0, 0.0, 7.0), 'TURRETUP02': (1.5, 0.0, 7.0)}
def build():
    out = {}
    for suffix in ('', '_D'):
        m, donor = Model('NVBtMstr' + suffix), Model('UVMarauder' + suffix)
        rename = {'HOUSECOLOR%02d' % n: 'HOUSECOLOR%02d' % (n + 10) for n in range(1, 10)}
        for bone, mount in MOUNT.items(): graft(m, donor, bone, SCALE, mount, rename)
        out['ARMRSCAV' + suffix] = write(m, 'ARMRSCAV' + suffix)
    return out
