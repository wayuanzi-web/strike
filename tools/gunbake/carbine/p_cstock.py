"""嵐式 carbine side-folding skeleton stock (folds to the LEFT about a vertical hinge pin):
receiver hinge block (anodised, push-button lock, top/bottom knuckles), stock leaf with the middle knuckle, skeletonised
FDE polymer frame (top strut, diagonal brace, solid butt with sling slot and QD socket), black polymer cheek riser,
ribbed rubber butt pad. Parts tagged fold=True rotate together about HINGE_P (render_gun --fold)."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML

HX, HY = HINGE_P
BYP = BUTT_Y; YB = BYP + 0.0175
OUT = S.fillet([(-0.0600, 0.0120), (-0.0950, 0.0170), (YB, 0.0270), (YB, -0.0990), (-0.1990, -0.0990), (-0.0600, -0.0230)],
               [0.004, 0.02, 0.004, 0.004, 0.012, 0.004], 8)
BR0, BR1 = np.array([-0.0800, 0.0080]), np.array([-0.1990, -0.0820])


def half_w(y):
    return np.interp(y, [YB, -0.2040, -0.1960, -0.060], [0.0168, 0.0160, 0.0098, 0.0098])


def seg(u, v, a, b):
    ab = b - a; t = np.clip(((u - a[0]) * ab[0] + (v - a[1]) * ab[1]) / (ab @ ab), 0, 1)
    return np.sqrt((u - a[0] - ab[0] * t) ** 2 + (v - a[1] - ab[1] * t) ** 2)


def build_block():
    blk = S.boxr(-0.0175, 0.0150, -0.0380, -0.0100, -0.0215, 0.0120, r=0.0030)
    k = S.U(S.cyl((HX, HY, 0.0020), (HX, HY, 0.0120), 0.0050, r=0.0008), S.cyl((HX, HY, -0.0215), (HX, HY, -0.0105), 0.0050, r=0.0008))
    arm = S.U(S.boxr(HX, -0.010, -0.0400, -0.0300, 0.0020, 0.0120, r=0.0015), S.boxr(HX, -0.010, -0.0400, -0.0300, -0.0215, -0.0105, r=0.0015))
    btn_boss = S.cyl((0.0140, -0.0240, -0.0030), (0.0175, -0.0240, -0.0030), 0.0055, r=0.0008)
    f = S.SU(0.0025, blk, k, arm, btn_boss)
    cuts = [S.cyl((HX, HY, -0.03), (HX, HY, 0.03), 0.0021), S.cyl((0.0100, -0.0240, -0.0030), (0.03, -0.0240, -0.0030), 0.0040)]
    return S.SD(0.0005, f, *cuts)


def build_leaf():
    blk = S.boxr(-0.0175, 0.0150, -0.0620, -0.0430, -0.0230, 0.0120, r=0.0030)
    k = S.cyl((HX, HY, -0.0098), (HX, HY, 0.0008), 0.0050, r=0.0008)
    arm = S.boxr(HX, -0.010, -0.0460, -0.0380, -0.0098, 0.0008, r=0.0015)
    catch = S.boxr(0.0080, 0.0150, -0.0440, -0.0380, -0.0050, 0.0010, r=0.0010)          # latch tooth engaging the block
    f = S.SU(0.0025, blk, k, arm, catch)
    return S.SD(0.0005, f, S.cyl((HX, HY, -0.03), (HX, HY, 0.03), 0.0021))


def build_frame():
    def body(x, y, z):
        return S.extrude(S.poly2d(y, z, OUT), x, half_w(y), 0.0030)
    def hole(x, y, z):
        h = np.maximum(np.maximum(S.poly2d(y, z, OUT) + 0.0080, -0.1975 - y), 0.0038 - seg(y, z, BR0, BR1))
        h = np.maximum(h, y + 0.0650)
        return S.extrude(h, x, 0.05)
    sling = S.boxr(-0.05, 0.05, -0.2155, -0.2075, -0.0880, -0.0800, r=0.0015)
    qd = S.cyl((-0.0100, -0.2110, -0.0050), (-0.0300, -0.2110, -0.0050), 0.00478)
    f = S.SD(0.0015, body, hole, sling, qd)
    # panel recesses on the butt (stippled)
    def pan(x, y, z): return np.maximum(S.rrect2d(y, z, -0.2110, -0.0400, 0.0050, 0.0320, 0.003), (half_w(y) - 0.0004) - np.abs(x))
    return S.SD(0.0004, f, pan)


def frame_attr(V):
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    return {'stip': ((S.rrect2d(y, z, -0.2110, -0.0400, 0.0050, 0.0320, 0.003) < 0.0002) & (np.abs(x) > half_w(y) - 0.0012)).astype(np.float32)}


def build_cheek():
    def f(x, y, z):
        prof = S.fillet([(-0.1000, 0.0170), (-0.1950, 0.0235), (-0.1950, 0.0345), (-0.1250, 0.0335), (-0.1000, 0.0270)], [0.004, 0.004, 0.006, 0.02, 0.006], 8)
        return S.extrude(S.poly2d(y, z, prof), x, 0.0118, 0.0040)
    slots = S.U(*[S.boxr(-0.03, 0.03, yc - 0.0018, yc + 0.0018, 0.0210, 0.0290, r=0.0008) for yc in (-0.135, -0.150, -0.165)])
    return S.SD(0.0006, f, slots)


def build_pad():
    zc = (0.0285 - 0.1000) / 2; hz = (0.0285 + 0.1000) / 2
    def pad(x, y, z): return S.extrude(S.rrect2d(x, z, 0.0, zc, 0.0176, hz, 0.0090), y - (BYP + YB) / 2, (YB - BYP) / 2 + 0.0003, 0.0028)
    rng = np.random.default_rng(11); cuts = []; zz = 0.0230
    for i in range(20):
        hw_ = 0.0011 + rng.uniform(-0.0001, 0.0001); cuts.append(S.boxr(-0.04, 0.04, BYP - 0.01, BYP + 0.0014 + rng.uniform(-0.0002, 0.0002), zz - hw_, zz + hw_, r=0.0004))
        zz -= 0.0063 + rng.uniform(-0.0002, 0.0002)
    return S.SD(0.0006, pad, *cuts)


def hw_parts(bm):
    ML.cyl(bm, (HX, HY, -0.0225), (HX, HY, 0.0130), 0.0020, 20)                          # hinge pin
    ML.lathe(bm, [(0.0, 0.0), (0.0034, 0.0), (0.0034, 0.0012), (0.0026, 0.0020), (0.0, 0.0022)], 24, axis='Z', axis_pt=(HX, HY, 0.0120))   # pin head
    ML.lathe(bm, [(0.0038, 0.0), (0.0038, 0.0045), (0.0032, 0.0052), (0.0, 0.0054)], 24, axis='X', axis_pt=(0.0130, -0.0240, -0.0030))      # lock button


PARTS = {
    'G_StockBlock': dict(f=build_block, mat='anod', bmin=(-0.0275, -0.0470, -0.0230), bmax=(0.0185, -0.0090, 0.0160), h=0.00012, tris=80000),
    'G_StockLeaf': dict(f=build_leaf, mat='anod', bmin=(-0.0275, -0.0640, -0.0250), bmax=(0.0165, -0.0300, 0.0140), h=0.00012, tris=70000, fold=True),
    'G_Stock': dict(f=build_frame, mat='stockpoly', bmin=(-0.0180, YB - 0.001, -0.1000), bmax=(0.0180, -0.0590, 0.0280), h=0.00022, tris=280000, attr=frame_attr, fold=True),
    'G_Cheek': dict(f=build_cheek, mat='poly', bmin=(-0.0125, -0.1960, 0.0160), bmax=(0.0125, -0.0990, 0.0350), h=0.00016, tris=60000, fold=True),
    'G_ButtPad': dict(f=build_pad, mat='rubber', bmin=(-0.0180, BYP - 0.001, -0.1010), bmax=(0.0180, YB + 0.001, 0.0295), h=0.0002, tris=120000, fold=True),
    'G_StockHW': dict(mesh=hw_parts, mat='steelP', bevel=0.0002),
    'G_StockQDInserts': dict(mesh=lambda bm: ML.lathe(bm, [(0.0043, 0.0), (0.00478, 0.0), (0.00478, 0.0050), (0.0043, 0.0050)], 32, axis='X',
                                                      axis_pt=(-0.0168, -0.2110, -0.0050), cap0=False, cap1=False), mat='steelP', fold=True),
}
