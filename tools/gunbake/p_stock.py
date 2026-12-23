"""Receiver extension (buffer tube with position key + detent holes), castle nut, QD end plate with staking marks,
adjustable polymer carbine stock (collar, cheek riser, rear shell, toe, window, stipple panels, sling slot, QD
cups), adjustment lever, lock pin, ribbed rubber butt pad."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML

YF = -0.0950; YR = -0.2085; BYP = BUTT_Y


def build_tube():
    tube = S.revolve([(0.0, -0.2045), (0.0118, -0.2045), (0.0142, -0.2030), (0.0146, -0.2010), (0.0146, -0.0180), (0.0, -0.0180)], (0, 0, BZ), 'y')
    key = S.boxr(-0.0042, 0.0042, -0.2040, -0.0700, BZ - 0.0172, BZ - 0.0110, r=0.0008)
    f = S.SU(0.0012, tube, key)
    cuts = [S.cyl((0, -0.0345 - 0.0135 * i, BZ - 0.025), (0, -0.0345 - 0.0135 * i, BZ - 0.0150), 0.0021) for i in range(6)]
    cuts.append(S.cyl((0, -0.2100, BZ), (0, -0.2020, BZ), 0.0060))
    return S.SD(0.0003, f, *cuts)


def build_castle():
    f = S.D(S.cyl((0, -0.0232, BZ), (0, -0.0152, BZ), 0.0187, r=0.0005), S.cyl((0, -0.03, BZ), (0, -0.01, BZ), 0.0147))
    cuts = [S.xform(S.boxr(-0.0016, 0.0016, -0.0240, -0.0188, BZ + 0.0165, BZ + 0.03), S.rot_y(45 * k + 22.5, about=(0, 0, BZ))) for k in range(8)]
    return S.SD(0.0003, f, *cuts)


def build_endplate():
    def plate2d(x, y, z):
        d = S.circle2d(x, z, 0.0, BZ, 0.0182)
        d = S.smin(d, S.circle2d(x, z, -0.0225, BZ, 0.0072), 0.004)
        d = S.smin(d, S.rrect2d(x, z, 0.0, BZ - 0.0140, 0.0052, 0.0120, 0.002), 0.003)
        return S.extrude(d, y - (-0.01385), 0.00135, 0.0004)
    cup = S.cyl((-0.0198, -0.0176, BZ), (-0.0290, -0.0176, BZ), 0.0078, r=0.0007)
    f = S.SU(0.002, plate2d, cup)
    cuts = [S.cyl((0, -0.03, BZ), (0, -0.01, BZ), 0.0148), S.cyl((-0.035, -0.0176, BZ), (-0.0215, -0.0176, BZ), 0.00478)]
    for a in (-30, -50):           # staking punch marks next to the nut
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cuts.append(S.cyl((0.0192 * ca, -0.0158, BZ + 0.0192 * sa), (0.0192 * ca, -0.0145, BZ + 0.0192 * sa), 0.0009))
    return S.SD(0.0003, f, *cuts)


def stock_w(y):
    return np.interp(y, [YR, -0.185, -0.150, -0.120, YF], [0.0212, 0.0210, 0.0196, 0.0186, 0.0182])


STK_P = S.fillet([(YF, 0.0158), (-0.1160, 0.0170), (-0.1380, 0.0262), (-0.1550, 0.0292), (YR, 0.0300), (YR, -0.0975),
                  (-0.2000, -0.0975), (-0.1870, -0.0840), (-0.1600, -0.0480), (-0.1420, -0.0300), (-0.1100, -0.0258), (YF, -0.0240)],
                 [0.004, 0.012, 0.018, 0.012, 0.0045, 0.004, 0.006, 0.02, 0.03, 0.015, 0.01, 0.004], 10)
PANEL_P = S.fillet([(-0.1430, 0.0190), (-0.1990, 0.0200), (-0.1990, -0.0215), (-0.1560, -0.0215), (-0.1430, -0.0050)], [0.006, 0.004, 0.004, 0.006, 0.008], 6)


def build_stock():
    def body(x, y, z):
        return S.extrude(S.poly2d(y, z, STK_P), x, stock_w(y), 0.0068)
    boss = S.U(*[S.cyl((sx * 0.0180, -0.1880, -0.0085), (sx * 0.0226, -0.1880, -0.0085), 0.0080, r=0.0008) for sx in (-1, 1)])
    f = S.SU(0.0015, body, boss)
    cuts = [S.cyl((0, YF - 0.01, BZ), (0, -0.2060, BZ), 0.0151),
            S.prism(WIN_P, 'yz', -0.04, 0.04),
            S.boxr(-0.0066, 0.0066, -0.1430, -0.0985, -0.045, -0.0222, r=0.001),
            S.boxr(-0.04, 0.04, -0.2032, -0.1958, -0.0912, -0.0852, r=0.0012)]
    for sx in (-1, 1):
        def panel(x, y, z, sx=sx):
            return S.extrude(S.poly2d(y, z, PANEL_P), sx * x - (stock_w(y) - 0.0007) - 0.02, 0.02)
        cuts.append(panel)
        cuts.append(S.cyl((sx * 0.0160, -0.1880, -0.0085), (sx * 0.0300, -0.1880, -0.0085), 0.00478))
    f = S.SD(0.0010, f, *cuts)
    # moulded internal ribbing visible through the window: 2.4 mm centre web + a diagonal and a horizontal rib,
    # all set ~2.5 mm back from the outer skin, plus a thin inner skin lip round the window
    def ribs(x, y, z):
        win = S.poly2d(y, z, WIN_P)
        inset = np.abs(x) - (stock_w(y) - 0.0026)
        web = np.abs(x) - 0.0012
        d1 = S.poly2d(y, z, np.array([(-0.1700, -0.0320), (-0.1725, -0.0320), (-0.1950, -0.0770), (-0.1925, -0.0770)]))
        d2 = S.rrect2d(y, z, -0.1830, -0.0560, 0.0160, 0.0009, 0.0004)
        lip = np.maximum(-win - 0.0016, np.abs(np.abs(x) - (stock_w(y) - 0.0030)) - 0.0012)
        r = np.minimum(np.minimum(np.maximum(np.minimum(d1, d2), inset), np.maximum(web, win - 0.0005)), lip)
        return np.maximum(r, win - 0.0008)
    return S.SU(0.0010, f, ribs)


WIN_P = S.fillet([(-0.1660, -0.0300), (-0.1975, -0.0300), (-0.1975, -0.0800), (-0.1880, -0.0705), (-0.1660, -0.0440)], 0.003, 6)


def stock_attr(V):
    """per-vertex mask 'stip' = 1 on the recessed side panels (moulded stipple), 0 elsewhere."""
    y, z, x = V[:, 1], V[:, 2], V[:, 0]
    d = S.poly2d(y, z, PANEL_P)
    side = np.abs(x) > stock_w(y) - 0.0016
    return {'stip': np.clip((-d - 0.0004) / 0.0008, 0, 1) * side}


def build_pad():
    zc = (0.0300 - 0.0975) / 2; hz = (0.0300 + 0.0975) / 2 + 0.0008
    def pad(x, y, z):
        return S.extrude(S.rrect2d(x, z, 0.0, zc, 0.0224, hz, 0.0105), y - (BYP + YR) / 2, (YR - BYP) / 2 + 0.0003, 0.0030)
    cuts = []
    rng = np.random.default_rng(7)
    zz = 0.0250
    for i in range(22):           # slightly irregular moulded ribs: pitch, groove width and depth vary
        hw_ = 0.0013 + rng.uniform(-0.00015, 0.00015); dep = 0.0016 + rng.uniform(-0.0003, 0.0002)
        cuts.append(S.boxr(-0.04, 0.04, BYP - 0.01, BYP + dep, zz - hw_, zz + hw_, r=0.0004))
        zz -= 0.0058 + rng.uniform(-0.00025, 0.00025)
    cuts.append(S.U(*[S.boxr(sx * 0.0224 - 0.0012, sx * 0.0224 + 0.0012, BYP + 0.0042, BYP + 0.0060, -0.2, 0.2) for sx in (-1, 1)]))
    cuts.append(S.boxr(-0.04, 0.04, BYP + 0.0042, BYP + 0.0060, zc + hz - 0.0012, 0.2))
    cuts.append(S.boxr(-0.04, 0.04, BYP + 0.0042, BYP + 0.0060, -0.2, zc - hz + 0.0012))
    return S.SD(0.0006, pad, *cuts)


def build_lever():
    P = S.fillet([(-0.0990, -0.0250), (-0.1385, -0.0250), (-0.1445, -0.0292), (-0.1458, -0.0398), (-0.1410, -0.0410),
                  (-0.1362, -0.0335), (-0.1010, -0.0318)], [0.001, 0.002, 0.002, 0.0015, 0.0015, 0.003, 0.001], 5)
    f = S.prism(P, 'yz', -0.0058, 0.0058, r=0.0007)
    cuts = [S.boxr(-0.01, 0.01, -0.1462 + 0.0019 * i, -0.1454 + 0.0019 * i, -0.0420, -0.0360) for i in range(4)]
    cuts += [S.cyl((-0.01, -0.1045, -0.0280), (0.01, -0.1045, -0.0280), 0.0020)]
    return S.SD(0.0003, f, *cuts)


PARTS = {
    'G_BufferTube': dict(f=build_tube, mat='anod', bmin=(-0.016, -0.2055, BZ - 0.018), bmax=(0.016, -0.017, BZ + 0.016), h=0.00022, tris=150000),
    'G_CastleNut': dict(f=build_castle, mat='steelP', bmin=(-0.020, -0.0240, BZ - 0.020), bmax=(0.020, -0.0150, BZ + 0.020), h=0.00012, tris=80000),
    'G_EndPlate': dict(f=build_endplate, mat='steelP', bmin=(-0.0310, -0.0300, BZ - 0.028), bmax=(0.021, -0.0100, BZ + 0.021), h=0.00012, tris=100000),
    'G_Stock': dict(f=build_stock, mat='stockpoly', bmin=(-0.024, YR - 0.001, -0.099), bmax=(0.024, YF + 0.001, 0.032), h=0.00025, tris=350000, attr=stock_attr),
    'G_ButtPad': dict(f=build_pad, mat='rubber', bmin=(-0.024, BYP - 0.001, -0.100), bmax=(0.024, YR + 0.001, 0.033), h=0.0002, tris=150000),
    'G_StockLever': dict(f=build_lever, mat='poly', bmin=(-0.007, -0.147, -0.042), bmax=(0.007, -0.098, -0.024), h=0.00012, tris=50000),
    'G_StockPins': dict(mesh=lambda bm: (ML.cyl(bm, (-0.0192, -0.1045, -0.0280), (0.0192, -0.1045, -0.0280), 0.0018, 16),
                                         ML.cyl(bm, (0, -0.1000, -0.0300), (0, -0.1000, -0.0175), 0.0023, 16)), mat='steelP', bevel=0.0003),
    'G_StockQDInserts': dict(mesh=lambda bm: [ML.lathe(bm, [(0.0043, 0.0), (0.00478, 0.0), (0.00478, 0.0055), (0.0043, 0.0055)], 32, axis='X',
                                                      axis_pt=(0.0170 if sx > 0 else -0.0225, -0.1880, -0.0085), cap0=False, cap1=False) for sx in (-1, 1)], mat='steelP'),
}
