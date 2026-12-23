"""Generic 30 mm tube red-dot sight on a one-piece absolute-co-witness mount (Picatinny clamp, recoil cross-bolt,
split ring caps with side ears and socket screws), knurled turret caps, brightness dial, coated lenses, emissive dot;
folded flip-up backup sights (rear on the upper rail, front on the handguard rail)."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
from p_upper import RAIL_P

OY0, OY1 = 0.0500, 0.1405
TY = 0.0930
RINGS = (0.0695, 0.1120)
RW = 0.0065


def build_housing():
    prof = [(0.0, OY0), (0.0160, OY0), (0.0172, OY0 + 0.0012), (0.0172, 0.0590), (0.0158, 0.0605), (0.0156, 0.0605), (0.0156, 0.1180),
            (0.0172, 0.1240), (0.0188, 0.1290), (0.0188, OY1 - 0.0012), (0.0176, OY1), (0.0, OY1)]
    tube = S.revolve(prof, (0, 0, OZ), 'y')
    saddle = S.box((0, TY, OZ), (0.0160, 0.0112, 0.0160), r=0.0058)
    el = S.cyl((0, TY, OZ), (0, TY, OZ + 0.0212), 0.0098, r=0.0008)
    wd = S.cyl((0, TY, OZ), (0.0212, TY, OZ), 0.0098, r=0.0008)
    bt = S.cyl((0, TY, OZ), (-0.0218, TY, OZ), 0.0110, r=0.0008)
    f = S.SU(0.0030, tube, saddle)
    f = S.SU(0.0022, f, el, wd, bt)
    cuts = [S.cyl((0, OY0 - 0.01, OZ), (0, OY1 + 0.01, OZ), 0.0134),
            S.cyl((0, 0.1330, OZ), (0, OY1 + 0.01, OZ), 0.0168),
            S.cyl((0, OY0 - 0.01, OZ), (0, OY0 + 0.0040, OZ), 0.0150)]
    for k in range(3):     # turned grip grooves on the objective bell
        cuts.append(S.D(S.cyl((0, 0.1305 + 0.0025 * k, OZ), (0, 0.1312 + 0.0025 * k, OZ), 0.03), S.cyl((0, 0.12, OZ), (0, 0.15, OZ), 0.0184)))
    return S.SD(0.0005, f, *cuts)


def build_caps():
    el = ML.knurl_sdf((0, TY, OZ + 0.0198), (0, TY, OZ + 0.0292), 0.0091, 32, 0.00045, r=0.0007)
    wd = ML.knurl_sdf((0.0198, TY, OZ), (0.0292, TY, OZ), 0.0091, 32, 0.00045, r=0.0007)
    br = ML.knurl_sdf((-0.0205, TY, OZ), (-0.0318, TY, OZ), 0.0114, 26, 0.0007, r=0.0008)
    f = S.U(el, wd, br)
    cuts = [S.boxr(-0.0055, 0.0055, TY - 0.0006, TY + 0.0006, OZ + 0.0284, OZ + 0.04),      # coin slots
            S.boxr(0.0284, 0.04, TY - 0.0006, TY + 0.0006, OZ - 0.0055, OZ + 0.0055),
            S.cyl((-0.0330, TY, OZ), (-0.0312, TY, OZ), 0.0070)]                               # battery-cap recess
    return S.SD(0.0003, f, *cuts)


def rail_clear(y0, y1):
    return [S.prism(np.array(RAIL_P) * np.array([1.012, 1.0]) + np.array([0, 0.0001]), 'xz', y0 - 0.01, y1 + 0.01),
            S.boxr(-0.0080, 0.0080, y0 - 0.01, y1 + 0.01, 0.0180, 0.0246)]


def build_mount():
    y0, y1 = 0.0590, 0.1260
    base = S.boxr(-0.0128, 0.0128, y0, y1, 0.0262, 0.0372, r=0.0012)
    jawL = S.boxr(-0.0128, -0.0094, y0, y1, 0.0244, 0.0300, r=0.0008)
    jawR = S.boxr(0.0094, 0.0128, y0 + 0.002, y1 - 0.002, 0.0244, 0.0300, r=0.0008)
    towers = [S.boxr(-0.0088, 0.0088, yc - RW, yc + RW, 0.0340, OZ - 0.0120, r=0.0020) for yc in RINGS]
    rings = [S.cyl((0, yc - RW, OZ), (0, yc + RW, OZ), 0.0192, r=0.0010) for yc in RINGS]
    ears = [S.boxr(min(sx * 0.0150, sx * 0.0222), max(sx * 0.0150, sx * 0.0222), yc - RW, yc + RW, OZ - 0.0044, OZ + 0.0044, r=0.0010)
            for yc in RINGS for sx in (-1, 1)]
    f = S.SU(0.0016, base, jawL, jawR)
    f = S.SU(0.0040, f, *towers)
    f = S.SU(0.0025, f, *rings)
    f = S.SU(0.0015, f, *ears)
    cuts = rail_clear(y0, y1) + [S.cyl((0, y0 - 0.01, OZ), (0, y1 + 0.01, OZ), 0.0157),
                                  S.cyl((-0.03, 0.0962, 0.0300), (0.03, 0.0962, 0.0300), 0.0026)]
    for yc in RINGS:
        cuts.append(S.boxr(-0.03, 0.03, yc - 0.02, yc + 0.02, OZ - 0.0002, OZ + 0.0002))          # ring-cap split line
        for sx in (-1, 1):
            cuts.append(S.cyl((sx * 0.0188, yc, OZ - 0.01), (sx * 0.0188, yc, OZ + 0.02), 0.0013))
    for sx in (-1, 1):                     # lightening pockets on the base flanks
        cuts.append(S.prism(S.fillet([(0.0700, 0.0285), (0.1020, 0.0285), (0.1020, 0.0350), (0.0700, 0.0350)], 0.0025, 5), 'yz',
                            sx * 0.0122 if sx > 0 else -0.03, 0.03 if sx > 0 else -0.0122))
    return S.SD(0.0005, f, *cuts)


def build_mount_hw():
    fs = []
    for yc in RINGS:
        for sx in (-1, 1):
            p = np.array((sx * 0.0188, yc, OZ + 0.0070))
            fs.append(S.D(S.cyl(p - np.array((0, 0, 0.0030)), p, 0.0025, r=0.0004), ML.hex_socket(p, (0, 0, 1), 0.00100, 0.0017)))
            fs.append(S.cyl(p - np.array((0, 0, 0.0120)), p - np.array((0, 0, 0.0020)), 0.0012))
    fs.append(ML.hex_prism((-0.0128, 0.0962, 0.0300), (-1, 0, 0), 0.0034, 0.0030, rr=0.0004))      # cross-bolt head
    fs.append(ML.knurl_sdf((0.0128, 0.0962, 0.0300), (0.0175, 0.0962, 0.0300), 0.0058, 20, 0.0005, r=0.0006))   # thumb nut
    fs.append(S.cyl((-0.0130, 0.0962, 0.0300), (0.0180, 0.0962, 0.0300), 0.0024))
    return S.U(*fs)


def lens_mesh(y, r, t):
    def b(bm):
        prof = [(0.0002, y - t / 2 - 0.0007), (r * 0.55, y - t / 2 - 0.0005), (r, y - t / 2), (r, y + t / 2), (r * 0.55, y + t / 2 + 0.0005), (0.0002, y + t / 2 + 0.0007)]
        ML.lathe(bm, prof, 64, axis_pt=(0, 0, OZ), cap0=True, cap1=True)
    return b


def buis(front):
    y0 = 0.4385 if front else 0.0045
    L = 0.0240
    base = S.boxr(-0.0108, 0.0108, y0, y0 + L, 0.0292, 0.0352, r=0.0010)
    jaws = S.U(S.boxr(-0.0108, -0.0090, y0, y0 + L, 0.0246, 0.0300, r=0.0006), S.boxr(0.0090, 0.0108, y0, y0 + L, 0.0246, 0.0300, r=0.0006))
    leaf = S.boxr(-0.0086, 0.0086, y0 + 0.0030, y0 + L + 0.006, 0.0352, 0.0388, r=0.0012)
    hinge = S.cyl((-0.0108, y0 + 0.0050, 0.0365), (0.0108, y0 + 0.0050, 0.0365), 0.0028, r=0.0005)
    parts = [S.SU(0.0012, base, jaws), leaf, hinge]
    if front:
        parts.append(S.U(S.boxr(-0.0108, -0.0086, y0 + 0.008, y0 + L, 0.0340, 0.0420, r=0.0010), S.boxr(0.0086, 0.0108, y0 + 0.008, y0 + L, 0.0340, 0.0420, r=0.0010)))
    else:
        parts.append(S.boxr(-0.0050, 0.0050, y0 + L + 0.001, y0 + L + 0.006, 0.0388, 0.0402, r=0.0010))
    f = S.SU(0.0008, *parts)
    cuts = rail_clear(y0, y0 + L) + [S.boxr(-0.0040, 0.0040, y0 + 0.010, y0 + L + 0.002, 0.0380, 0.040, r=0.0008),
                                     S.cyl((-0.02, y0 + 0.0050, 0.0365), (0.02, y0 + 0.0050, 0.0365), 0.0008)]
    return S.SD(0.0004, f, *cuts)


PARTS = {
    'G_OpticBody': dict(f=build_housing, mat='anodOptic', bmin=(-0.0235, OY0 - 0.001, OZ - 0.0200), bmax=(0.0235, OY1 + 0.001, OZ + 0.0225), h=0.00016, tris=250000),
    'G_OpticCaps': dict(f=build_caps, mat='anodOptic', bmin=(-0.0330, TY - 0.0125, OZ - 0.0125), bmax=(0.0300, TY + 0.0125, OZ + 0.0300), h=0.0001, tris=150000),
    'G_Mount': dict(f=build_mount, mat='anod', bmin=(-0.0235, 0.0580, 0.0240), bmax=(0.0235, 0.1270, OZ + 0.0210), h=0.00016, tris=250000),
    'G_MountHW': dict(f=build_mount_hw, mat='steelBlk', bmin=(-0.0220, 0.0600, 0.0250), bmax=(0.0220, 0.1200, OZ + 0.0130), h=0.0001, tris=80000),
    'G_LensRear': dict(mesh=lens_mesh(0.0560, 0.0149, 0.0020), mat='glass', sharp=80),
    'G_LensFront': dict(mesh=lens_mesh(0.1345, 0.0167, 0.0024), mat='glassF', sharp=80),
    'G_OpticInner': dict(mesh=lambda bm: ML.lathe(bm, [(0.01336, 0.0540), (0.01336, 0.1335)], 48, axis_pt=(0, 0, OZ), cap0=False, cap1=False), mat='bore'),
    'G_Dot': dict(mesh=lambda bm: ML.cyl(bm, (0, 0.1325, OZ), (0, 0.1322, OZ), 0.00035, 12), mat='dot'),
    'G_BUISRear': dict(f=lambda: buis(False), mat='anod', bmin=(-0.012, 0.003, 0.0240), bmax=(0.012, 0.037, 0.0420), h=0.00012, tris=80000),
    'G_BUISFront': dict(f=lambda: buis(True), mat='anodHG', bmin=(-0.012, 0.437, 0.0240), bmax=(0.012, 0.470, 0.0430), h=0.00012, tris=80000),
}
