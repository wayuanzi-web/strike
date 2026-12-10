"""鷲式 sniper optics & support: original 34 mm variable scope (56 mm objective bell with sunshade step, magnification
ring with a throw lever, eyepiece with a fluted focus ring, turret saddle with capped elevation / windage turrets and
a large side-focus parallax knob on the left), one-piece cantilever mount (two split rings, 8 cap screws, two
cross-bolts), coated objective/ocular glass, and a folding bipod clamped under the forend (legs folded forward)."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_optic as PO

TY = 0.072            # turret saddle centre
RINGS = (0.030, 0.118)
RW = 0.0065


def build_scope():
    prof = [(0.0, -0.092), (0.0198, -0.092), (0.0212, -0.090), (0.0212, -0.060), (0.0196, -0.054), (0.0186, -0.046),
            (0.0186, -0.002), (0.0170, 0.002), (0.0170, 0.160), (0.0300, 0.205), (0.0300, 0.262), (0.0310, 0.266), (0.0310, 0.300),
            (0.0302, 0.304), (0.0, 0.304)]
    tube = S.revolve(prof, (0, 0, SZ), 'y')
    saddle = S.box((0, TY, SZ), (0.0180, 0.0170, 0.0180), r=0.0070)
    el = S.cyl((0, TY, SZ), (0, TY, SZ + 0.0230), 0.0120, r=0.0008)
    wd = S.cyl((0, TY, SZ), (0.0230, TY, SZ), 0.0120, r=0.0008)
    px = S.cyl((0, TY, SZ), (-0.0225, TY, SZ), 0.0130, r=0.0008)
    lever = S.xform(S.boxr(-0.0022, 0.0022, -0.032, -0.020, SZ + 0.0175, SZ + 0.0310, r=0.0010), S.rot_y(-50, about=(0, 0, SZ)))
    f = S.SU(0.0035, tube, saddle)
    f = S.SU(0.0025, f, el, wd, px)
    f = S.SU(0.0015, f, lever)
    cuts = [S.cyl((0, -0.10, SZ), (0, -0.080, SZ), 0.0185), S.cyl((0, 0.288, SZ), (0, 0.32, SZ), 0.0285),
            S.cyl((0, -0.10, SZ), (0, 0.32, SZ), 0.0140)]
    for k in range(24):                                                                    # magnification ring ribs
        cuts.append(S.xform(S.boxr(-0.0008, 0.0008, -0.044, -0.004, SZ + 0.0180, SZ + 0.03), S.rot_y(15 * k + 7.5, about=(0, 0, SZ))))
    for k in range(4):                                                                     # eyepiece focus grooves
        cuts.append(S.D(S.cyl((0, -0.086 + 0.0060 * k, SZ), (0, -0.0835 + 0.0060 * k, SZ), 0.03), S.cyl((0, -0.10, SZ), (0, -0.04, SZ), 0.0204)))
    return S.SD(0.0005, f, *cuts)


def build_caps():
    el = ML.knurl_sdf((0, TY, SZ + 0.0220), (0, TY, SZ + 0.0350), 0.0145, 40, 0.0005, r=0.0010)
    wd = ML.knurl_sdf((0.0220, TY, SZ), (0.0330, TY, SZ), 0.0135, 40, 0.0005, r=0.0010)
    px = ML.knurl_sdf((-0.0215, TY, SZ), (-0.0285, TY, SZ), 0.0215, 48, 0.0006, r=0.0012)
    f = S.U(el, wd, px)
    cuts = [S.D(S.cyl((0, TY, SZ + 0.0300), (0, TY, SZ + 0.0306), 0.03), S.cyl((0, TY, SZ), (0, TY, SZ + 0.05), 0.0138)),   # zero-stop line
            S.cyl((-0.0300, TY, SZ), (-0.0280, TY, SZ), 0.0120)]
    return S.SD(0.0003, f, *cuts)


def build_mount():
    y0, y1 = 0.012, 0.136
    base = S.boxr(-0.0128, 0.0128, y0, y1, 0.0262, 0.0360, r=0.0012)
    jaws = S.U(S.boxr(-0.0128, -0.0094, y0, y1, 0.0244, 0.0300, r=0.0008), S.boxr(0.0094, 0.0128, y0 + 0.002, y1 - 0.002, 0.0244, 0.0300, r=0.0008))
    towers = [S.boxr(-0.0090, 0.0090, yc - RW, yc + RW, 0.0330, SZ - 0.012, r=0.0022) for yc in RINGS]
    rings = [S.cyl((0, yc - RW, SZ), (0, yc + RW, SZ), 0.0214, r=0.0010) for yc in RINGS]
    ears = [S.boxr(min(sx * 0.0160, sx * 0.0245), max(sx * 0.0160, sx * 0.0245), yc - RW, yc + RW, SZ - 0.0046, SZ + 0.0046, r=0.0012) for yc in RINGS for sx in (-1, 1)]
    f = S.SU(0.0016, base, jaws)
    f = S.SU(0.0040, f, *towers)
    f = S.SU(0.0025, f, *rings)
    f = S.SU(0.0015, f, *ears)
    cuts = PO.rail_clear(y0, y1) + [S.cyl((0, y0 - 0.01, SZ), (0, y1 + 0.01, SZ), 0.0171)]
    for yc in RINGS:
        cuts.append(S.boxr(-0.04, 0.04, yc - 0.02, yc + 0.02, SZ - 0.0002, SZ + 0.0002))
        for sx in (-1, 1): cuts.append(S.cyl((sx * 0.0205, yc, SZ - 0.01), (sx * 0.0205, yc, SZ + 0.02), 0.0013))
    for yc in (0.050, 0.098): cuts.append(S.cyl((-0.03, yc, 0.0300), (0.03, yc, 0.0300), 0.0026))
    for sx in (-1, 1):
        cuts.append(S.prism(S.fillet([(0.040, 0.0280), (0.108, 0.0280), (0.108, 0.0345), (0.040, 0.0345)], 0.0025, 5), 'yz',
                            sx * 0.0122 if sx > 0 else -0.03, 0.03 if sx > 0 else -0.0122))
    return S.SD(0.0005, f, *cuts)


def build_mount_hw():
    fs = []
    for yc in RINGS:
        for sx in (-1, 1):
            p = np.array((sx * 0.0205, yc, SZ + 0.0046))
            fs.append(S.D(S.cyl(p - np.array((0, 0, 0.0030)), p, 0.0024, r=0.0004), ML.hex_socket(p, (0, 0, 1), 0.0010, 0.0017)))
    for yc in (0.050, 0.098):
        fs.append(ML.hex_prism((-0.0128, yc, 0.0300), (-1, 0, 0), 0.0034, 0.0030, rr=0.0004))
        fs.append(ML.hex_prism((0.0128, yc, 0.0300), (1, 0, 0), 0.0032, 0.0028, rr=0.0004))
        fs.append(S.cyl((-0.0140, yc, 0.0300), (0.0140, yc, 0.0300), 0.0024))
    return S.U(*fs)


def lens_mesh(y, r, t):
    def b(bm):
        prof = [(0.0002, y - t / 2 - 0.0008), (r * 0.55, y - t / 2 - 0.0006), (r, y - t / 2), (r, y + t / 2), (r * 0.55, y + t / 2 + 0.0006), (0.0002, y + t / 2 + 0.0008)]
        ML.lathe(bm, prof, 64, axis_pt=(0, 0, SZ), cap0=True, cap1=True)
    return b


BY = 0.520
LEG0 = np.array([0.0, BY + 0.006, FE[1] - 0.0080])


def build_bipod():
    clamp = S.boxr(-0.0150, 0.0150, BY - 0.012, BY + 0.016, FE[1] - 0.0130, FE[1] + 0.0010, r=0.0030)
    yoke = S.cyl((-0.0175, BY + 0.006, FE[1] - 0.0080), (0.0175, BY + 0.006, FE[1] - 0.0080), 0.0060, r=0.0012)
    legs = []
    for sx in (-1, 1):
        a = np.array([sx * 0.0115, BY + 0.006, FE[1] - 0.0080]); b = np.array([sx * 0.0115, BY + 0.200, FE[1] - 0.0090])
        legs += [S.cyl(a, b, 0.0058, r=0.0010), S.cyl(b - np.array([0, 0.068, 0]), b + np.array([0, 0.008, 0]), 0.0047, r=0.0008)]
    f = S.SU(0.0020, clamp, yoke)
    f = S.U(f, *legs)
    cuts = [S.boxr(-0.0040, 0.0040, BY - 0.020, BY + 0.020, FE[1] - 0.0010, FE[1] + 0.004)]
    for sx in (-1, 1):                                                                     # leg adjustment holes
        for k in range(5): cuts.append(S.cyl((sx * 0.0115, BY + 0.060 + 0.012 * k, FE[1] - 0.02), (sx * 0.0115, BY + 0.060 + 0.012 * k, FE[1] + 0.01), 0.0014))
    return S.SD(0.0004, f, *cuts)


def build_feet():
    return S.U(*[S.cyl((sx * 0.0115, BY + 0.206, FE[1] - 0.0090), (sx * 0.0115, BY + 0.222, FE[1] - 0.0090), 0.0062, r=0.0025) for sx in (-1, 1)])


PARTS = {
    'G_OpticBody': dict(f=build_scope, mat='anodOptic', bmin=(-0.0360, -0.0930, SZ - 0.0340), bmax=(0.0360, 0.3050, SZ + 0.0340), h=0.00028, tris=320000),
    'G_OpticCaps': dict(f=build_caps, mat='anodOptic', bmin=(-0.0300, TY - 0.0230, SZ - 0.0230), bmax=(0.0350, TY + 0.0230, SZ + 0.0370), h=0.00012, tris=160000),
    'G_Mount': dict(f=build_mount, mat='anod', bmin=(-0.0265, 0.0100, 0.0240), bmax=(0.0265, 0.1380, SZ + 0.0240), h=0.00018, tris=260000),
    'G_MountHW': dict(f=build_mount_hw, mat='steelBlk', bmin=(-0.0230, 0.0200, 0.0250), bmax=(0.0230, 0.1280, SZ + 0.0070), h=0.0001, tris=90000),
    'G_LensRear': dict(mesh=lens_mesh(-0.0820, 0.0182, 0.0024), mat='glass', sharp=80),
    'G_LensFront': dict(mesh=lens_mesh(0.2900, 0.0282, 0.0030), mat='glassF', sharp=80),
    'G_OpticInner': dict(mesh=lambda bm: ML.lathe(bm, [(0.0140, -0.080), (0.0140, 0.160), (0.0282, 0.205), (0.0282, 0.290)], 48, axis_pt=(0, 0, SZ), cap0=False, cap1=False), mat='bore'),
    'G_Bipod': dict(f=build_bipod, mat='anod', bmin=(-0.0250, BY - 0.0140, FE[1] - 0.0160), bmax=(0.0250, BY + 0.2100, FE[1] + 0.0060), h=0.00016, tris=160000),
    'G_BipodFeet': dict(f=build_feet, mat='rubber', bmin=(-0.0190, BY + 0.2040, FE[1] - 0.0160), bmax=(0.0190, BY + 0.2240, FE[1] - 0.0020), h=0.00012, tris=30000),
}
