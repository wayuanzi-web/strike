"""Barrel (stepped profile), low-profile gas block with set screws, gas tube, birdcage-style muzzle device with
five ports, wrench flats and crowned bore, peel/crush washer."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML

MZ0 = 0.5010           # muzzle device rear face
MZ1 = MUZZLE_Y         # front face


def barrel(bm):
    prof = [(0.0125, 0.150), (0.0125, 0.2120), (0.0112, 0.2160), (0.0099, 0.2240), (0.0099, 0.3655),
            (0.0096, 0.3675), (0.0096, 0.3960), (0.0099, 0.3985), (0.0099, 0.4040), (0.0090, 0.4085), (0.0090, 0.4770),
            (0.0086, 0.4790), (0.0086, 0.4950), (0.0084, 0.4980), (0.0063, 0.4985), (0.0063, 0.5030)]
    ML.lathe(bm, prof, 64, cap0=False, cap1=False)


def build_gasblock():
    y0, y1 = 0.3680, 0.3955
    ring = S.cyl((0, y0, 0), (0, y1, 0), 0.0127, r=0.0008)
    top = S.boxr(-0.0080, 0.0080, y0, y1, 0.0, 0.0164, r=0.0016)
    f = S.SU(0.0025, ring, top)
    cuts = [S.cyl((0, y0 - 0.01, 0), (0, y1 + 0.01, 0), 0.0096),
            S.cyl((0, y0 - 0.01, 0.0135), (0, y0 + 0.012, 0.0135), 0.0025)]
    for yc in (y0 + 0.0070, y1 - 0.0070):
        cuts.append(ML.hex_socket((0, yc, -0.0127), (0, 0, -1), 0.0013, 0.0025))
    for sx in (-1, 1):
        cuts.append(S.cyl((sx * 0.003, y1 - 0.004, 0.0135), (sx * 0.02, y1 - 0.004, 0.0135), 0.0008))   # roll-pin hole
    return S.SD(0.0003, f, *cuts)


def build_muzzle():
    L = MZ1 - MZ0
    out = [(0.0, 0.0), (0.0098, 0.0), (0.0110, 0.0012), (0.0110, L - 0.0016), (0.0102, L), (0.0, L)]
    body = S.revolve(out, (0, MZ0, 0), 'y')
    flats = S.U(S.boxr(0.0094, 0.03, MZ0 - 0.01, MZ0 + 0.0115, -0.03, 0.03), S.boxr(-0.03, -0.0094, MZ0 - 0.01, MZ0 + 0.0115, -0.03, 0.03))
    inner = S.revolve([(0.0, -0.01), (0.0040, -0.01), (0.0040, 0.0120), (0.0080, 0.0165), (0.0080, L - 0.0025), (0.0091, L - 0.0004),
                       (0.0091, L + 0.01), (0.0, L + 0.01)], (0, MZ0, 0), 'y')
    cuts = [flats, inner]
    for a in (0, 60, 120, 240, 300):                     # five ports, none at 6 o'clock
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        def port(x, y, z, c=c, s=s):
            v = x * c - z * s            # tangential
            w = x * s + z * c            # radial (a=0 -> up)
            return S.extrude(S.rrect2d(y, v, MZ0 + 0.0365, 0.0, 0.0150, 0.00125, 0.00124), w - 0.012, 0.0085)
        cuts.append(port)
    return S.SD(0.00035, body, *cuts)


def build_washer():
    return S.D(S.cyl((0, 0.4985, 0), (0, MZ0, 0), 0.0102, r=0.0003), S.cyl((0, 0.49, 0), (0, 0.51, 0), 0.0064))


def build_rifling():
    """last 34 mm of the bore: 6 lands/grooves (5.56: land dia 5.56, groove dia 5.69 mm), right-hand 1:7 twist, 11-degree crown."""
    twist = 0.1778; y0, y1 = 0.4700, 0.5030
    def f(x, y, z):
        rho = np.sqrt(x * x + z * z); th = np.arctan2(z, x) - 2 * np.pi * (y - y0) / twist
        g = 0.5 + 0.5 * np.cos(6 * th)
        q = np.clip((0.40 - g) / 0.22, 0, 1); rb = 0.00278 + 0.000065 * q * q * (3 - 2 * q)
        tube = S.extrude(np.maximum(rho - 0.0064, rb - rho), y - (y0 + y1) / 2, (y1 - y0) / 2)
        crown = (y - y1) + (rho - 0.00278) * 0.19 + 0.0002          # chamfered crown cone
        return np.maximum(tube, crown)
    return f


PARTS = {
    'G_Rifling': dict(f=build_rifling, mat='steelBore', bmin=(-0.0066, 0.4705, -0.0066), bmax=(0.0066, 0.5032, 0.0066), h=0.00003, tris=900000),
    'G_Barrel': dict(mesh=barrel, mat='steelP', bevel=0.0004, seg=2, angle=25),
    'G_GasBlock': dict(f=build_gasblock, mat='steelP', bmin=(-0.0135, 0.366, -0.0135), bmax=(0.0135, 0.398, 0.0175), h=0.00016, tris=80000),
    'G_GasTube': dict(mesh=lambda bm: ML.cyl(bm, (0, 0.1700, 0.0135), (0, 0.3790, 0.0135), 0.0024, 24), mat='stainless', bevel=0.0003),
    'G_Muzzle': dict(f=build_muzzle, mat='steelP', bmin=(-0.0115, MZ0 - 0.0005, -0.0115), bmax=(0.0115, MZ1 + 0.0005, 0.0115), h=0.00010, tris=200000),
    'G_Washer': dict(f=build_washer, mat='steelP', bmin=(-0.011, 0.498, -0.011), bmax=(0.011, 0.5015, 0.011), h=0.0001, tris=20000),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, 0.4712, 0), (0, 0.4722, 0), 0.0030, 24), mat='bore'),
}
