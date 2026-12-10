"""鷲式 sniper furniture: adjustable skeleton stock (OD aluminium frame on a hinge/adapter, cheek riser on two posts with
a knurled lock knob, two length-of-pull spacers, ribbed rubber pad, QD socket, sling slot), black polymer pistol grip
(carbine grip shape), straight-blade trigger, paddle magazine release; detachable 10-round box magazine (black
polymer with steel feed lips, side ribs, witness holes, floorplate) with the top .308 round visible."""
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gun_carbine'))
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_small as SM
import p_cgrip as CG

BYP = BUTT_Y; YP = BYP + 0.018; YS = YP + 0.012       # rubber pad / spacers / frame rear
OUT = S.fillet([(-0.0420, 0.0080), (YS, 0.0100), (YS, -0.1020), (YS + 0.030, -0.1020), (-0.1500, -0.0640), (-0.0700, -0.0420), (-0.0420, -0.0380)],
               [0.003, 0.005, 0.006, 0.012, 0.04, 0.02, 0.003], 10)


def build_frame():
    def body(x, y, z): return S.extrude(S.poly2d(y, z, OUT), x, 0.0110, 0.0028)
    def hole(x, y, z):
        h = np.maximum(S.poly2d(y, z, OUT) + 0.0095, np.maximum(-(y - (YS + 0.026)), y + 0.060))
        return S.extrude(h, x, 0.05)
    hinge = S.cyl((0, -0.0440, -0.0360), (0, -0.0440, 0.0060), 0.0072, r=0.0012)
    f = S.SD(0.0018, body, hole)
    f = S.SU(0.0020, f, hinge)
    cuts = [S.boxr(-0.05, 0.05, YS + 0.004, YS + 0.014, -0.0960, -0.0880, r=0.0015),        # sling slot
            S.cyl((-0.02, YS + 0.012, -0.050), (-0.008, YS + 0.012, -0.050), 0.00478),
            S.cyl((0, -0.044, -0.05), (0, -0.044, 0.02), 0.0028)]
    for yc in (-0.140, -0.200):                                                             # cheek-riser post bores
        cuts.append(S.cyl((0, yc, 0.0), (0, yc, 0.03), 0.0040))
    return S.SD(0.0005, f, *cuts)


def build_riser():
    P = S.fillet([(-0.105, 0.0210), (-0.250, 0.0260), (-0.250, 0.0390), (-0.130, 0.0390), (-0.105, 0.0320)], [0.004, 0.004, 0.006, 0.03, 0.006], 8)
    pad = lambda x, y, z: S.extrude(S.poly2d(y, z, P), x, 0.0128, 0.0045)
    posts = S.U(*[S.cyl((0, yc, 0.0080), (0, yc, 0.0230), 0.0038, r=0.0006) for yc in (-0.140, -0.200)])
    knob = ML.knurl_sdf((0.0110, -0.170, 0.0280), (0.0200, -0.170, 0.0280), 0.0072, 18, 0.0006, r=0.0010)
    return S.U(S.SU(0.0015, pad, posts), knob)


def riser_attr(V):
    return {'stip': ((V[:, 2] > 0.0355) & (V[:, 1] < -0.120)).astype(np.float32)}


def build_spacers():
    zc = (0.0100 - 0.1020) / 2; hz = (0.0100 + 0.1020) / 2
    def f(x, y, z):
        out = None
        for k in range(2):
            y0 = YP + 0.006 * k
            d = S.extrude(S.rrect2d(x, z, 0.0, zc, 0.0128, hz, 0.0060), y - (y0 + 0.0029), 0.0027, 0.0008)
            out = d if out is None else np.minimum(out, d)
        return out
    return f


def build_pad():
    zc = (0.0100 - 0.1050) / 2; hz = (0.0100 + 0.1050) / 2
    def pad(x, y, z): return S.extrude(S.rrect2d(x, z, 0.0, zc, 0.0150, hz, 0.0080), y - (BYP + YP) / 2, (YP - BYP) / 2 + 0.0002, 0.0030)
    rng = np.random.default_rng(23); cuts = []; zz = 0.0060
    for i in range(18):
        hw_ = 0.0012 + rng.uniform(-0.0001, 0.0001); cuts.append(S.boxr(-0.04, 0.04, BYP - 0.01, BYP + 0.0016, zz - hw_, zz + hw_, r=0.0004))
        zz -= 0.0060 + rng.uniform(-0.0002, 0.0002)
    return S.SD(0.0006, pad, *cuts)


def build_release():
    P = S.fillet([(MW[1] + 0.004, -0.0420), (MW[1] + 0.014, -0.0420), (MW[1] + 0.012, -0.0560), (MW[1] + 0.0055, -0.0565)], [0.001, 0.002, 0.003, 0.002], 5)
    return S.prism(P, 'yz', -0.0085, 0.0085, r=0.0010)


# ---------------------------------------------------------------- magazine
MTZ = -0.0200; MB = -0.1160; MY0, MY1 = 0.1135, 0.1805; MX = 0.0128


def build_mag():
    body = S.boxr(-MX, MX, MY0, MY1, MB, MTZ, r=0.0022)
    ribs = S.U(*[S.boxr(-MX - 0.0007, MX + 0.0007, MY0 + 0.010 + 0.0095 * k, MY0 + 0.0125 + 0.0095 * k, MB + 0.012, -0.052, r=0.0005) for k in range(6)])
    plate = S.boxr(-MX - 0.0014, MX + 0.0014, MY0 - 0.0035, MY1 + 0.0020, MB - 0.0050, MB + 0.0006, r=0.0018)
    f = S.SU(0.0008, body, ribs)
    f = S.SU(0.0010, f, plate)
    cuts = [S.boxr(-MX + 0.0012, MX - 0.0012, MY0 + 0.0012, MY1 - 0.0012, -0.032, 0.0, r=0.0010),
            S.D(S.boxr(-0.04, 0.04, MY0 - 0.01, MY1 + 0.01, MB - 0.0002, MB + 0.0002), S.boxr(-MX + 0.0003, MX - 0.0003, MY0 + 0.0003, MY1 - 0.0003, -1, 1))]
    for k in range(4):                                                                     # witness holes on the left side
        cuts.append(S.cyl((-0.03, MY0 + 0.012, -0.040 - 0.016 * k), (-MX + 0.0006, MY0 + 0.012, -0.040 - 0.016 * k), 0.0017))
    return S.SD(0.0004, f, *cuts)


def mag_attr(V):
    return {'stip': ((np.abs(V[:, 0]) > MX - 0.0003) & (V[:, 2] < -0.056) & (V[:, 2] > MB + 0.010)).astype(np.float32)}


CASE = [(0.00600, 0.0), (0.00600, 0.0010), (0.00540, 0.0016), (0.00500, 0.0022), (0.00500, 0.0030), (0.00590, 0.0040),
        (0.00590, 0.0390), (0.00420, 0.0435), (0.00400, 0.0515)]
BUL = [(0.00365, 0.0480), (0.00365, 0.0575), (0.00320, 0.0620), (0.00220, 0.0665), (0.00090, 0.0695), (0.00030, 0.0700)]


def rounds(part):
    from mathutils import Matrix
    def build(bm):
        Mt = Matrix.Translation((0.0030, MY0 + 0.0013, MTZ - 0.0062)) @ Matrix.Diagonal((1.0, 0.94, 1.0, 1.0))   # short enough to sit inside the box
        if part == 'case': ML.lathe(bm, CASE, 40, cap0=True, cap1=False, M=Mt)
        else: ML.lathe(bm, BUL, 40, cap0=True, cap1=True, M=Mt)
    return build


PARTS = {
    'G_Stock': dict(f=build_frame, mat='odc', bmin=(-0.0145, YS - 0.002, -0.1050), bmax=(0.0145, -0.0350, 0.0140), h=0.00024, tris=280000),
    'G_Cheek': dict(f=build_riser, mat='odc', bmin=(-0.0140, -0.2520, 0.0060), bmax=(0.0210, -0.1030, 0.0400), h=0.00016, tris=90000, attr=riser_attr),
    'G_Spacers': dict(f=build_spacers, mat='poly', bmin=(-0.0145, YP - 0.001, -0.1040), bmax=(0.0145, YS + 0.001, 0.0120), h=0.00018, tris=40000),
    'G_ButtPad': dict(f=build_pad, mat='rubber', bmin=(-0.0170, BYP - 0.001, -0.1070), bmax=(0.0170, YP + 0.001, 0.0120), h=0.00020, tris=120000),
    'G_Grip': dict(CG.PARTS['G_Grip'], mat='grip'),
    'G_Trigger': SM.PARTS['G_Trigger'],
    'G_MagRelease': dict(f=build_release, mat='steelBlk', bmin=(-0.0100, MW[1] + 0.002, -0.0580), bmax=(0.0100, MW[1] + 0.016, -0.0400), h=0.0001, tris=30000),
    'G_Magazine': dict(f=build_mag, mat='magpoly', bmin=(-0.0150, MY0 - 0.005, MB - 0.007), bmax=(0.0150, MY1 + 0.004, MTZ + 0.001), h=0.00020, tris=200000, attr=mag_attr, mag=True),
    'G_MagCases': dict(mesh=rounds('case'), mat='brass', mag=True, sharp=40),
    'G_MagBullets': dict(mesh=rounds('bullet'), mat='copper', mag=True, sharp=60),
}
