"""Small fire-control and controls hardware: takedown / pivot pins (heads right, detent grooves), hammer and
trigger pins, safety selector (left lever on SAFE + right indicator), checkered magazine-release button, bolt-catch
paddle with serrations, curved trigger."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML


def build_pins():
    fs = []
    for (y, z) in (TAKEDOWN, PIVOT):
        head = S.cyl((LO_W + 0.0004, y, z), (LO_W + 0.0020, y, z), 0.0041, r=0.0005)
        groove = S.D(S.cyl((LO_W + 0.0009, y, z), (LO_W + 0.0013, y, z), 0.01), S.cyl((LO_W, y, z), (LO_W + 0.003, y, z), 0.0037))
        shaft = S.cyl((-LO_W - 0.0012, y, z), (LO_W + 0.0005, y, z), 0.0030, r=0.0003)
        fs.append(S.U(S.D(head, groove), shaft))
    for (y, z) in (HAMMER, TRIGPIN):
        fs.append(S.cyl((-LO_W - 0.0003, y, z), (LO_W + 0.0003, y, z), 0.0024, r=0.0003))
    fs.append(S.cyl((-LO_W - 0.0006, BCATCH[0], BCATCH[1] - 0.0080), (-LO_W + 0.004, BCATCH[0], BCATCH[1] - 0.0080), 0.0015, r=0.0002))
    return S.U(*fs)


def build_selector():
    y, z = SELECTOR
    hub = S.cyl((-LO_W + 0.0010, y, z), (-LO_W - 0.0037, y, z), 0.0058, r=0.0008)
    P = S.fillet([(y - 0.0045, z - 0.0018), (y, z - 0.0044), (y + 0.0225, z - 0.0026), (y + 0.0262, z - 0.0002), (y + 0.0228, z + 0.0024),
                  (y, z + 0.0044), (y - 0.0045, z + 0.0018)], [0.002, 0.004, 0.003, 0.003, 0.003, 0.004, 0.002], 6)
    lever = S.prism(P, 'yz', -LO_W - 0.0044, -LO_W - 0.0016, r=0.0007)
    f = S.SU(0.0012, hub, lever)
    cuts = [S.boxr(-0.03, -LO_W - 0.0038, y + 0.0170 + 0.0019 * i, y + 0.0178 + 0.0019 * i, z - 0.01, z + 0.01) for i in range(4)]
    right = S.SU(0.0008, S.cyl((LO_W - 0.001, y, z), (LO_W + 0.0012, y, z), 0.0047, r=0.0005),
                 S.boxr(LO_W - 0.001, LO_W + 0.0012, y, y + 0.0072, z - 0.0014, z + 0.0014, r=0.0005))
    return S.U(S.SD(0.0003, f, *cuts), right)


def build_magrel():
    y, z = MAGREL
    btn = S.cyl((LO_W, y, z), (MW_W + 0.0026, y, z), 0.0052, r=0.0007)
    x0 = MW_W + 0.0026
    def checker(x, yy, zz):
        a = (yy - y + zz - z) / 1.41421; b = (yy - y - (zz - z)) / 1.41421
        g = np.minimum(np.abs(np.mod(a, 0.0011) - 0.00055), np.abs(np.mod(b, 0.0011) - 0.00055))
        return np.maximum(g - 0.00018, x0 - 0.0004 - x)
    return S.D(btn, checker)


def build_catch():
    y0, y1 = 0.1042, 0.1143
    P = S.fillet([(y0, -0.0372), (y1, -0.0372), (y1, -0.0180), (y0 + 0.0010, -0.0172), (y0, -0.0200)], [0.0015, 0.0015, 0.002, 0.002, 0.0015], 5)
    f = S.prism(P, 'yz', -MW_W - 0.0022, -LO_W + 0.001, r=0.0006)
    cuts = [S.boxr(-0.03, -MW_W - 0.0012, y0 - 0.01, y1 + 0.01, -0.0236 + 0.0020 * i, -0.0230 + 0.0020 * i) for i in range(4)]
    cuts += [S.boxr(-0.03, -MW_W - 0.0012, y0 - 0.01, y1 + 0.01, -0.0366 + 0.0020 * i, -0.0360 + 0.0020 * i) for i in range(3)]
    return S.SD(0.0002, f, *cuts)


def build_trigger():
    P = S.fillet([(0.0748, -0.0420), (0.0718, -0.0500), (0.0714, -0.0545), (0.0727, -0.0585), (0.0758, -0.0613), (0.0742, -0.0622),
                  (0.0702, -0.0596), (0.0682, -0.0548), (0.0684, -0.0495), (0.0705, -0.0420)],
                 [0, 0.012, 0.010, 0.006, 0.0008, 0.0010, 0.008, 0.010, 0.008, 0], 8)
    return S.prism(P, 'yz', -0.0031, 0.0031, r=0.0011)


PARTS = {
    'G_Pins': dict(f=build_pins, mat='steelP', bmin=(-0.0135, -0.002, -0.0360), bmax=(0.0140, 0.1740, -0.0170), h=0.00012, tris=120000),
    'G_Selector': dict(f=build_selector, mat='steelBlk', bmin=(-0.0165, 0.0330, -0.0360), bmax=(0.0135, 0.0680, -0.0210), h=0.0001, tris=100000),
    'G_MagRelease': dict(f=build_magrel, mat='steelBlk', bmin=(0.0110, MAGREL[0] - 0.006, MAGREL[1] - 0.006), bmax=(0.0180, MAGREL[0] + 0.006, MAGREL[1] + 0.006), h=0.00006, tris=60000),
    'G_BoltCatch': dict(f=build_catch, mat='steelBlk', bmin=(-0.0170, 0.1030, -0.0385), bmax=(-0.0100, 0.1155, -0.0160), h=0.00008, tris=60000),
    'G_Trigger': dict(f=build_trigger, mat='steelBlk', bmin=(-0.0040, 0.0670, -0.0635), bmax=(0.0040, 0.0770, -0.0410), h=0.0001, tris=50000),
}
