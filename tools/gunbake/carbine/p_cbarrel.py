"""嵐式 carbine: 280 mm barrel, short-stroke piston gas block (piston housing + 3-position regulator knob, visible in
front of the handguard), compact original flash hider (short cone with four helical slots and a scalloped crown)."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML

MZ0, MZ1 = 0.4160, MUZZLE_Y
G0, G1 = GAS_Y


def barrel(bm):
    prof = [(0.0125, 0.150), (0.0125, 0.1700), (0.0112, 0.1740), (0.0100, 0.1800), (0.0100, G0 - 0.0010), (0.0097, G0), (0.0097, G1),
            (0.0094, G1 + 0.0020), (0.0094, 0.4080), (0.0088, 0.4100), (0.0088, 0.4125), (0.0062, 0.4130), (0.0062, 0.4170)]
    ML.lathe(bm, prof, 64, cap0=False, cap1=False)


def build_gas():
    ring = S.cyl((0, G0, 0), (0, G1, 0), 0.0128, r=0.0009)
    house = S.cyl((0, G0 - 0.0050, 0.0158), (0, G1 + 0.0010, 0.0158), 0.0068, r=0.0010)          # piston housing on top
    web = S.boxr(-0.0062, 0.0062, G0, G1, 0.0, 0.0158, r=0.0012)
    f = S.SU(0.0028, ring, web, house)
    knob = ML.knurl_sdf((0, G1 + 0.0005, 0.0158), (0, G1 + 0.0078, 0.0158), 0.0062, 3, 0.0018, r=0.0007)   # 3-lobe regulator
    f = S.SU(0.0008, f, knob)
    cuts = [S.cyl((0, G0 - 0.01, 0), (0, G1 + 0.01, 0), 0.0096), S.cyl((0, G0 - 0.02, 0.0158), (0, G0 + 0.004, 0.0158), 0.0040),
            S.boxr(-0.0006, 0.0006, G1 + 0.0050, G1 + 0.010, 0.0158 + 0.003, 0.03)]
    for sx in (-1, 1): cuts.append(S.cyl((sx * 0.004, G0 + 0.0080, -0.0060), (sx * 0.02, G0 + 0.0080, -0.0060), 0.0011))   # cross pins
    for yc in (G0 + 0.0060, G1 - 0.0060): cuts.append(ML.hex_socket((0, yc, -0.0128), (0, 0, -1), 0.0012, 0.0024))
    return S.SD(0.0003, f, *cuts)


def build_rod(bm):
    ML.cyl(bm, (0, 0.2300, 0.0158), (0, G0 - 0.0040, 0.0158), 0.0035, 24)                        # operating rod (seen through the vents)


def build_fh():
    L = MZ1 - MZ0
    out = [(0.0, 0.0), (0.0096, 0.0), (0.0104, 0.0012), (0.0104, 0.0150), (0.0112, 0.0230), (0.0112, L - 0.0012), (0.0104, L), (0.0, L)]
    body = S.revolve(out, (0, MZ0, 0), 'y')
    inner = S.revolve([(0.0, -0.01), (0.0040, -0.01), (0.0040, 0.0150), (0.0084, 0.0220), (0.0084, L + 0.01), (0.0, L + 0.01)], (0, MZ0, 0), 'y')
    flats = S.U(S.boxr(0.0092, 0.03, MZ0 - 0.01, MZ0 + 0.0100, -0.03, 0.03), S.boxr(-0.03, -0.0092, MZ0 - 0.01, MZ0 + 0.0100, -0.03, 0.03))
    cuts = [inner, flats]
    for k in range(4):                                   # four helical slots (twisting 30 deg over their length)
        a0 = math.radians(45 + 90 * k)
        def slot(x, y, z, a0=a0):
            th = np.arctan2(x, z); t = (y - (MZ0 + 0.0250)) / 0.0170
            d = np.angle(np.exp(1j * (th - a0 - t * math.radians(30)))) * 0.0108
            return np.maximum(np.maximum(np.abs(d) - 0.00115, np.abs(y - (MZ0 + 0.0335)) - 0.0105), 0.0060 - np.sqrt(x * x + z * z))
        cuts.append(slot)
    for k in range(8):                                   # scalloped crown
        a = math.radians(22.5 + 45 * k); c = np.array([math.sin(a) * 0.0118, MZ1 + 0.0010, math.cos(a) * 0.0118])
        cuts.append(S.cyl(c - np.array([0, 0.004, 0]), c + np.array([0, 0.004, 0]), 0.0030))
    return S.SD(0.00035, body, *cuts)


PARTS = {
    'G_Barrel': dict(mesh=barrel, mat='steelP', bevel=0.0004, seg=2, angle=25),
    'G_GasBlock': dict(f=build_gas, mat='steelP', bmin=(-0.0135, G0 - 0.0065, -0.0135), bmax=(0.0135, G1 + 0.0090, 0.0232), h=0.00014, tris=100000),
    'G_OpRod': dict(mesh=build_rod, mat='steelP', bevel=0.0003),
    'G_Muzzle': dict(f=build_fh, mat='steelP', bmin=(-0.0122, MZ0 - 0.0005, -0.0122), bmax=(0.0122, MZ1 + 0.0005, 0.0122), h=0.00009, tris=160000),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, 0.3950, 0), (0, 0.3960, 0), 0.0030, 24), mat='bore'),
}
