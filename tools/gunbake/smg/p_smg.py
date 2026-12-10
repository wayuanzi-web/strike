"""蜂式 SMG (original compact pistol-calibre closed-bolt design), all parts in one module:
black upper with integral short handguard + hand-stop and continuous rail, non-reciprocating left charging handle near
the front, ejection port (no cover) showing the bolt face, grey-green polymer lower with flared magwell and integral
guard, ambidextrous selector, rifle-kit pins / trigger / mag release, short barrel with an original 3-lug muzzle
device, 2-position twin-tube stock with steel butt frame and rubber pad, straight 30-round pistol-calibre magazine
with witness holes (brass stack visible through them), mini reflex sight on a low mount, folded irons."""
import sys, os, math
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gun_carbine'))
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_upper as U
import p_lower as L
import p_small as SM
import p_grip as PG
import p_optic as PO
import p_csmall as CS
from mathutils import Matrix

HGR = (0.0160, -0.0260, 0.0160)          # handguard half width, bottom, top


# ---------------------------------------------------------------- upper + handguard
def build_upper():
    half = [(0.0125, SEAM_Z), (0.0125, -0.0120), (0.0135, -0.0080), (0.0135, 0.0100), (0.0112, 0.0172), (0.0082, 0.0194)]
    P = half + [(-x, z) for x, z in half[::-1]]
    R = [0.0004, 0.0012, 0.002, 0.002, 0.003, 0.001]; R = R + R[::-1]
    body = S.prism(S.fillet(P, R, 6), 'xz', 0.0, 0.1900, r=0.0007)
    zc, hz = (HGR[1] + HGR[2]) / 2, (HGR[2] - HGR[1]) / 2
    hg = lambda x, y, z: S.extrude(S.rrect2d(x, z, 0.0, zc, HGR[0], hz, 0.0065), y - (0.180 + HG_Y1) / 2, (HG_Y1 - 0.180) / 2, 0.0015)
    stop = S.prism(S.fillet([(0.280, -0.0240), (0.300, -0.0240), (0.300, -0.0420), (0.2935, -0.0445), (0.2860, -0.0360)], [0.002, 0.002, 0.003, 0.004, 0.006], 6),
                   'yz', -0.0090, 0.0090, r=0.0025)
    rl = U.rail(0.0004, HG_Y1 - 0.0040)
    f = S.SU(0.0012, body, rl)
    f = S.SU(0.0050, f, hg)
    f = S.SU(0.0030, f, stop)
    port = S.fillet([(0.0720, -0.0060), (0.1120, -0.0060), (0.1120, 0.0080), (0.0720, 0.0080)], 0.0025, 6)
    cuts = [S.cyl((0, -0.02, 0), (0, 0.192, 0), 0.0098), S.cyl((0, 0.186, 0), (0, HG_Y1 + 0.01, 0), 0.0120),
            S.prism(port, 'yz', 0.006, 0.03),
            S.boxr(-0.03, -0.008, 0.1100, 0.1900, 0.0015, 0.0065, r=0.0010),                      # charging-handle slot (left, front)
            S.boxr(-0.0100, 0.0100, 0.1065, 0.1385, SEAM_Z - 0.01, -0.0080)]                       # magazine opening
    for k in range(4):                                                                             # side vents
        yc = 0.205 + 0.022 * k
        cuts.append(lambda x, y, z, yc=yc: S.extrude(S.rrect2d(y, z, yc, -0.0050, 0.0075, 0.0026, 0.0025), x, 0.03))
    for k in range(3):                                                                             # bottom vents
        yc = 0.212 + 0.024 * k
        cuts.append(lambda x, y, z, yc=yc: S.extrude(S.rrect2d(y, x, yc, 0.0, 0.0070, 0.0030, 0.0029), z - HGR[1], 0.004))
    for sx in (-1, 1): cuts.append(S.cyl((sx * 0.010, 0.270, -0.004), (sx * 0.03, 0.270, -0.004), 0.00478))     # QD sockets
    return S.SD(0.0006, f, *cuts)


def build_ch():
    stem = S.cyl((-0.0120, 0.150, 0.004), (-0.0250, 0.150, 0.004), 0.0030, r=0.0008)
    pad = S.boxr(-0.0310, -0.0235, 0.1420, 0.1580, -0.0030, 0.0110, r=0.0022)
    f = S.SU(0.0015, stem, pad)
    cuts = [S.boxr(-0.04, -0.0300, 0.141, 0.159, z - 0.0004, z + 0.0004) for z in (-0.0010, 0.0020, 0.0050, 0.0080)]
    return S.SD(0.0003, f, *cuts)


def bolt_mesh(bm):
    ML.lathe(bm, [(0.0, 0.010), (0.0094, 0.010), (0.0094, 0.1150), (0.0060, 0.1155), (0.0060, 0.1148), (0.0, 0.1148)], 40, cap0=False, cap1=False)


# ---------------------------------------------------------------- lower
def build_lower():
    P = S.fillet([(-0.0060, SEAM_Z), (0.1860, SEAM_Z), (0.1885, -0.0240), (0.1800, -0.0320), (0.1500, -0.0340), (0.0930, -0.0350), (0.0930, -0.0466),
                  (0.0500, -0.0466), (0.0487, -0.0492), (0.0028, -0.0306), (-0.0030, -0.0272), (-0.0060, -0.0215)],
                 [0.0007, 0.0007, 0.003, 0.004, 0.004, 0, 0, 0.001, 0, 0.003, 0.004, 0.0025], 6)
    body = S.prism(P, 'yz', -LO_W, LO_W, r=0.0008)
    def mw(x, y, z):
        t = np.clip((-0.0520 - z) / 0.0100, 0.0, 1.0); e = t * t * (3 - 2 * t)
        d = S.rrect2d(x, y, 0.0, MAG_YC, MW_W + 0.0020 * e, 0.0215 + 0.0018 * e, 0.0030 + 0.0012 * e)
        return S.extrude(d, z - (-0.0410), 0.0210, 0.0012)
    go, gi = L.guard2d()
    guard = S.D(S.prism(go, 'yz', -0.0052, 0.0052, r=0.0018), S.prism(gi, 'yz', -0.02, 0.02))
    f = S.SU(0.0040, body, mw)
    f = S.SU(0.0035, f, guard)
    cuts = [lambda x, y, z: S.extrude(S.rrect2d(x, y, 0.0, MAG_YC, 0.0119 + 0.0020 * np.clip((z + 0.058) / -0.004, 0, 1), 0.0161, 0.0022), z + 0.040, 0.022),
            S.boxr(-0.0036, 0.0036, 0.0555, 0.0835, -0.054, -0.030, r=0.0006),
            S.boxr(-0.0090, 0.0090, 0.004, 0.090, -0.040, -0.010, r=0.002)]
    for (y, z, r) in (SELECTOR + (0.0049,), HAMMER + (0.0024,), TRIGPIN + (0.0024,), TAKEDOWN + (0.0031,), PIVOT + (0.0031,)):
        cuts.append(S.cyl((-0.03, y, z), (0.03, y, z), r))
    cuts.append(S.cyl((LO_W - 0.003, MAGREL[0], MAGREL[1]), (0.03, MAGREL[0], MAGREL[1]), 0.0059))
    for sx in (-1, 1):                                                                             # moulded panels on the magwell
        Pp = S.fillet([(0.1080, -0.0560), (0.1370, -0.0560), (0.1370, -0.0380), (0.1080, -0.0380)], 0.0030, 5)
        cuts.append(S.prism(Pp, 'yz', sx * (MW_W - 0.0004) if sx > 0 else -0.03, 0.03 if sx > 0 else -(MW_W - 0.0004)))
    return S.SD(0.0007, f, *cuts)


# ---------------------------------------------------------------- barrel / muzzle device
MZ0 = 0.3320


def barrel(bm):
    ML.lathe(bm, [(0.0080, 0.180), (0.0080, 0.2000), (0.0074, 0.2040), (0.0074, MZ0 + 0.0010), (0.0062, MZ0 + 0.0014), (0.0062, MZ0 + 0.0090)], 48, cap0=False, cap1=False)


def build_muzzle():
    L_ = MUZZLE_Y - MZ0
    body = S.revolve([(0.0, 0.0), (0.0100, 0.0), (0.0108, 0.0012), (0.0108, L_ - 0.0035), (0.0094, L_), (0.0, L_)], (0, MZ0, 0), 'y')
    lugs = S.U(*[S.xform(S.boxr(-0.0035, 0.0035, MZ0, MZ0 + 0.0080, 0.0080, 0.0132, r=0.0010), S.rot_y(120 * k)) for k in range(3)])
    f = S.SU(0.0012, body, lugs)
    cuts = [S.cyl((0, MZ0 - 0.01, 0), (0, MUZZLE_Y + 0.01, 0), 0.0052), S.cyl((0, MUZZLE_Y - 0.0060, 0), (0, MUZZLE_Y + 0.01, 0), 0.0072)]
    for k in range(3):                                                                             # angled ports between the lugs
        a0 = math.radians(60 + 120 * k)
        def port(x, y, z, a0=a0):
            th = np.arctan2(x, z); t = (y - (MZ0 + 0.0170)) / 0.0080
            d = np.angle(np.exp(1j * (th - a0 - t * math.radians(25)))) * 0.0105
            return np.maximum(np.maximum(np.abs(d) - 0.0019, np.abs(y - (MZ0 + 0.0175)) - 0.0062), 0.0045 - np.sqrt(x * x + z * z))
        cuts.append(port)
    return S.SD(0.0004, f, *cuts)


# ---------------------------------------------------------------- stock (2-position twin tube, extended)
TUBES = [(sx * 0.0125, -0.0040) for sx in (-1, 1)]


def build_block():
    f = S.boxr(-0.0165, 0.0165, -0.0340, -0.0040, -0.0230, 0.0120, r=0.0030)
    cuts = [S.cyl((x, -0.05, z), (x, -0.010, z), 0.0052) for x, z in TUBES]
    cuts.append(S.cyl((0, -0.020, -0.0240), (0, -0.020, -0.0170), 0.0040))                          # latch button well (underside)
    return S.SD(0.0006, f, *cuts)


def tubes(bm):
    for x, z in TUBES: ML.cyl(bm, (x, -0.194, z), (x, -0.012, z), 0.0050, 24)
    ML.cyl(bm, (0, -0.020, -0.0255), (0, -0.020, -0.0195), 0.0034, 20)


def build_plate():
    YP0, YP1 = BUTT_Y + 0.0070, BUTT_Y + 0.0200
    def plate(x, y, z): return S.extrude(S.rrect2d(x, z, 0.0, -0.0270, 0.0210, 0.0430, 0.0090), y - (YP0 + YP1) / 2, (YP1 - YP0) / 2, 0.0020)
    bosses = S.U(*[S.cyl((x, YP1 - 0.002, z), (x, YP1 + 0.008, z), 0.0068, r=0.0012) for x, z in TUBES])
    f = S.SU(0.0020, plate, bosses)
    cuts = [S.boxr(-0.0130, 0.0130, YP0 - 0.01, YP1 + 0.01, -0.0560, -0.0300, r=0.0050),       # lightening window
            S.boxr(-0.05, 0.05, YP0 + 0.003, YP1 - 0.003, -0.0650, -0.0590, r=0.0010)]           # sling slot
    return S.SD(0.0006, f, *cuts)


def build_pad():
    YP0 = BUTT_Y + 0.0070
    def pad(x, y, z): return S.extrude(S.rrect2d(x, z, 0.0, -0.0270, 0.0205, 0.0425, 0.0088), y - (BUTT_Y + YP0) / 2, (YP0 - BUTT_Y) / 2 + 0.0002, 0.0022)
    cuts = [S.boxr(-0.04, 0.04, BUTT_Y - 0.01, BUTT_Y + 0.0012, z - 0.0011, z + 0.0011, r=0.0004) for z in np.arange(0.0080, -0.0640, -0.0062)]
    return S.SD(0.0005, pad, *cuts)


# ---------------------------------------------------------------- magazine (straight, pistol calibre)
MTZ, MB, MX, MYH = -0.0190, -0.2050, 0.0118, 0.0158
WIT = [(-0.0060, -0.060 - 0.016 * k) for k in range(8)]


def build_mag():
    body = S.boxr(-MX, MX, MAG_YC - MYH, MAG_YC + MYH, MB, MTZ, r=0.0025)
    plate = S.U(S.boxr(-MX - 0.0012, MX + 0.0012, MAG_YC - MYH - 0.0015, MAG_YC + MYH + 0.0035, MB - 0.0060, MB + 0.0005, r=0.0020),
                S.boxr(-0.0060, 0.0060, MAG_YC + MYH + 0.0020, MAG_YC + MYH + 0.0060, MB - 0.0060, MB - 0.0015, r=0.0015))
    ribs = S.U(*[S.boxr(-MX - 0.0006, MX + 0.0006, MAG_YC - MYH + 0.0040, MAG_YC + MYH - 0.0040, z - 0.0009, z + 0.0009, r=0.0004) for z in (-0.180, -0.188, -0.196)])
    f = S.SU(0.0010, body, plate)
    f = S.SU(0.0006, f, ribs)
    cuts = [S.boxr(-MX + 0.0012, MX - 0.0012, MAG_YC - MYH + 0.0012, MAG_YC + MYH - 0.0012, MB + 0.004, 0.0, r=0.0012),
            S.D(S.boxr(-0.04, 0.04, MAG_YC - 0.05, MAG_YC + 0.05, MB - 0.0002, MB + 0.0002), S.boxr(-MX + 0.0004, MX - 0.0004, MAG_YC - MYH + 0.0004, MAG_YC + MYH - 0.0004, -1, 1))]
    for dy, z in WIT:
        for sx in (-1, 1): cuts.append(S.cyl((sx * 0.004, MAG_YC + dy, z), (sx * 0.03, MAG_YC + dy, z), 0.0019))
    return S.SD(0.0004, f, *cuts)


def mag_attr(V):
    return {'stip': ((np.abs(V[:, 0]) > MX - 0.0003) & (V[:, 2] < -0.150) & (V[:, 2] > -0.176)).astype(np.float32)}


def stack(bm):
    """the column of cartridges seen through the witness holes (staggered brass cases)."""
    for k in range(30):
        x = 0.0042 * (1 if k % 2 else -1); z = MTZ - 0.0110 - 0.0056 * k
        ML.lathe(bm, [(0.0045, MAG_YC - 0.0120), (0.0045, MAG_YC + 0.0070)], 14, M=Matrix.Translation((x, 0, z)), cap0=True, cap1=True)


CASE9 = [(0.00490, 0.0), (0.00490, 0.0008), (0.00440, 0.0012), (0.00440, 0.0018), (0.00490, 0.0024), (0.00480, 0.0192)]
BUL9 = [(0.00452, 0.0170), (0.00452, 0.0215), (0.00380, 0.0250), (0.00200, 0.0285), (0.00060, 0.0294)]


def rounds(part):
    def b(bm):
        Mt = Matrix.Translation((0.0020, MAG_YC - MYH + 0.0010, MTZ - 0.0050))
        if part == 'case': ML.lathe(bm, CASE9, 32, cap0=True, cap1=False, M=Mt)
        else: ML.lathe(bm, BUL9, 32, cap0=True, cap1=True, M=Mt)
    return b


# ---------------------------------------------------------------- mini reflex sight + irons
RY0, RY1 = 0.0500, 0.0960


def build_reflex():
    base = S.boxr(-0.0110, 0.0110, RY0, RY1, 0.0290, 0.0370, r=0.0015)
    jaws = S.U(S.boxr(-0.0118, -0.0092, RY0 + 0.010, RY1 - 0.010, 0.0244, 0.0300, r=0.0008), S.boxr(0.0092, 0.0118, RY0 + 0.012, RY1 - 0.012, 0.0244, 0.0300, r=0.0008))
    hood = S.prism(S.fillet([(RY0 + 0.002, 0.0360), (RY1 - 0.002, 0.0360), (RY1 - 0.002, 0.0585), (RY1 - 0.010, 0.0620), (RY0 + 0.010, 0.0560), (RY0 + 0.002, 0.0450)],
                            [0.001, 0.001, 0.003, 0.008, 0.012, 0.004], 8), 'yz', -0.0122, 0.0122, r=0.0022)
    btn = S.U(*[S.cyl((0.0118, yc, 0.0420), (0.0138, yc, 0.0420), 0.0028, r=0.0008) for yc in (0.062, 0.072)])
    f = S.SU(0.0020, base, hood)
    f = S.SU(0.0010, f, jaws, btn)
    win = lambda x, y, z: S.extrude(S.rrect2d(x, z, 0.0, DOT_Z, 0.0094, 0.0088, 0.0040), y - (RY0 + RY1) / 2, 0.1)
    cuts = [win, *PO.rail_clear(RY0, RY1), S.cyl((-0.03, 0.073, 0.0300), (0.03, 0.073, 0.0300), 0.0022)]
    return S.SD(0.0005, f, *cuts)


def build_reflex_hw():
    return S.U(ML.hex_prism((0.0118, 0.073, 0.0300), (1, 0, 0), 0.0032, 0.0028, rr=0.0004), S.cyl((-0.0125, 0.073, 0.0300), (0.0125, 0.073, 0.0300), 0.0021),
               S.cyl((-0.0132, 0.073, 0.0300), (-0.0118, 0.073, 0.0300), 0.0030, r=0.0005))


def lens(bm):
    ML.box(bm, -0.0096, 0.0096, 0.0905, 0.0920, DOT_Z - 0.0090, DOT_Z + 0.0090)


def dot(bm):
    ML.lathe(bm, [(0.00040, 0.0), (0.00040, 0.0002)], 12, axis_pt=(0, DOT_Y, DOT_Z))


PARTS = {
    'G_Upper': dict(f=build_upper, mat='anod', bmin=(-0.0185, -0.002, -0.0470), bmax=(0.0185, HG_Y1 + 0.002, 0.0310), h=0.00022, tris=450000),
    'G_ChargingHandle': dict(f=build_ch, mat='steelBlk', bmin=(-0.0330, 0.1390, -0.0060), bmax=(-0.0100, 0.1610, 0.0130), h=0.0001, tris=40000),
    'G_BCG': dict(mesh=bolt_mesh, mat='bolt', bevel=0.0004),
    'G_Lower': dict(f=build_lower, mat='lowerpoly', bmin=(-0.0175, -0.0080, -0.0760), bmax=(0.0175, 0.1900, -0.0140), h=0.00022, tris=380000),
    'G_Grip': dict(PG.PARTS['G_Grip'], mat='lowerpoly'),
    'G_Pins': dict(SM.PARTS['G_Pins'], bmin=(-0.0160, -0.002, -0.0370), bmax=(0.0160, 0.1760, -0.0160)), 'G_MagRelease': SM.PARTS['G_MagRelease'], 'G_Trigger': SM.PARTS['G_Trigger'], 'G_Selector': dict(CS.PARTS['G_Selector'], bmin=(-0.0185, 0.0320, -0.0370), bmax=(0.0185, 0.0660, -0.0200)),
    'G_Barrel': dict(mesh=barrel, mat='steelP', bevel=0.0003, seg=2, angle=25),
    'G_Muzzle': dict(f=build_muzzle, mat='steelP', bmin=(-0.0140, MZ0 - 0.001, -0.0140), bmax=(0.0140, MUZZLE_Y + 0.001, 0.0140), h=0.00008, tris=120000),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, MUZZLE_Y - 0.022, 0), (0, MUZZLE_Y - 0.021, 0), 0.0052, 24), mat='bore'),
    'G_StockBlock': dict(f=build_block, mat='anod', bmin=(-0.0180, -0.0360, -0.0250), bmax=(0.0180, -0.0020, 0.0140), h=0.00012, tris=60000),
    'G_StockTubes': dict(mesh=tubes, mat='steelBlk', bevel=0.0004),
    'G_Stock': dict(f=build_plate, mat='anod', bmin=(-0.0230, BUTT_Y + 0.004, -0.0720), bmax=(0.0230, BUTT_Y + 0.032, 0.0180), h=0.00016, tris=80000),
    'G_ButtPad': dict(f=build_pad, mat='rubber', bmin=(-0.0230, BUTT_Y - 0.001, -0.0720), bmax=(0.0230, BUTT_Y + 0.008, 0.0180), h=0.00016, tris=60000),
    'G_Magazine': dict(f=build_mag, mat='magpoly', bmin=(-0.0145, MAG_YC - 0.020, MB - 0.008), bmax=(0.0145, MAG_YC + 0.024, MTZ + 0.001), h=0.0002, tris=200000, attr=mag_attr, mag=True),
    'G_MagStack': dict(mesh=stack, mat='brass', mag=True, sharp=50),
    'G_MagCases': dict(mesh=rounds('case'), mat='brass', mag=True, sharp=40),
    'G_MagBullets': dict(mesh=rounds('bullet'), mat='copper', mag=True, sharp=60),
    'G_OpticBody': dict(f=build_reflex, mat='anodOptic', bmin=(-0.0145, RY0 - 0.001, 0.0240), bmax=(0.0145, RY1 + 0.001, 0.0630), h=0.0001, tris=150000),
    'G_MountHW': dict(f=build_reflex_hw, mat='steelBlk', bmin=(-0.0145, 0.068, 0.0260), bmax=(0.0150, 0.078, 0.0340), h=0.00006, tris=30000),
    'G_LensFront': dict(mesh=lens, mat='glassF', sharp=30),
    'G_Dot': dict(mesh=dot, mat='dot', sharp=80),
    'G_BUISRear': dict(f=lambda: PO.buis(False), mat='anod', bmin=(-0.012, 0.003, 0.0240), bmax=(0.012, 0.037, 0.0420), h=0.00012, tris=60000),
    'G_BUISFront': dict(f=lambda: S.xform(PO.buis(True), np.array([[1, 0, 0, 0], [0, 1, 0, 0.4385 - 0.2680], [0, 0, 1, 0], [0, 0, 0, 1.0]])),
                        mat='anod', bmin=(-0.012, 0.266, 0.0240), bmax=(0.012, 0.300, 0.0430), h=0.00012, tris=60000),
}
