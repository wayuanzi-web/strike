"""犀式 pump shotgun (original tactical design), one module:
parkerised steel receiver (flat sides, radiused top, loading port, ejection port with a visible bolt face, cross-bolt
safety, slide release), side-saddle shell carrier on the left with 6 shells (red/green hulls, brass heads), barrel
(18.5 in) with a short vent rib and front post, tubular magazine with a magazine-tube clamp and end cap with sling
loop, ghost-ring rear sight (protective ears), dark olive polymer pistol grip + buttstock with ribbed recoil pad,
RIBBED POLYMER PUMP FOREND (bolt=True -> separate game node, slides back ~70 mm after each shot); a loose shell
tagged as the 'magazine' (reload anim)."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_lower as L
import p_small as SM
import p_grip as PG
from mathutils import Matrix

RW = 0.0148


def build_receiver():
    P = S.fillet([(0.0, 0.0180), (0.178, 0.0180), (0.182, 0.0120), (0.182, -0.0440), (0.0, -0.0440), (-0.006, -0.032), (-0.006, 0.008)],
                 [0.003, 0.003, 0.002, 0.002, 0.004, 0.004, 0.004], 6)
    body = S.prism(P, 'yz', -RW, RW, r=0.0016)
    top = lambda x, y, z: np.minimum(np.sqrt(x * x * 1.6 + (z + 0.0040) ** 2) - 0.0222, z + 0.0040)   # radiused top
    body = S.SI(0.0020, body, top)
    go, gi = L.guard2d()
    guard = S.D(S.prism(go, 'yz', -0.0055, 0.0055, r=0.0018), S.prism(gi, 'yz', -0.02, 0.02))
    f = S.SU(0.0035, body, guard)
    cuts = [S.prism(S.fillet([(0.060, -0.0060), (0.128, -0.0060), (0.128, 0.0140), (0.060, 0.0140)], 0.003, 5), 'yz', 0.004, 0.03),   # ejection port
            S.boxr(-0.0115, 0.0115, 0.095, 0.172, -0.06, -0.030, r=0.0030),                                                     # loading port
            S.cyl((0, 0.100, 0), (0, 0.200, 0), 0.0122), S.cyl((0, 0.100, TUBE_Z), (0, 0.200, TUBE_Z), TUBE_R + 0.0003),
            S.boxr(-0.0036, 0.0036, 0.0555, 0.0835, -0.06, -0.030, r=0.0006),
            S.cyl((-0.03, 0.098, -0.0380), (0.03, 0.098, -0.0380), 0.0042)]                                                     # cross-bolt safety bore
    for y, z in ((0.020, -0.034), (0.140, -0.036)):
        cuts.append(S.cyl((-0.03, y, z), (0.03, y, z), 0.0024))
    cuts += [S.boxr(-0.0040 + 0.0016 * k - 0.0003, -0.0040 + 0.0016 * k + 0.0003, 0.040, 0.176, 0.0172, 0.03) for k in range(1, 5)]   # top serrations
    for sx in (-1, 1):                                                                                                  # side flats relief
        cuts.append(S.prism(S.fillet([(0.012, -0.030), (0.168, -0.030), (0.168, 0.004), (0.012, 0.004)], 0.004, 5), 'yz',
                            sx * (RW - 0.0005) if sx > 0 else -0.04, 0.04 if sx > 0 else -(RW - 0.0005)))
    return S.SD(0.0006, f, *cuts)


def build_bolt():
    return S.D(S.boxr(0.0, 0.0115, 0.064, 0.124, -0.0050, 0.0120, r=0.0015), S.cyl((0.003, 0.123, 0.0), (0.003, 0.13, 0.0), 0.0040))


def pins(bm):
    for y, z in ((0.020, -0.034), (0.140, -0.036)): ML.cyl(bm, (-RW - 0.0008, y, z), (RW + 0.0008, y, z), 0.0023, 16)
    ML.cyl(bm, (-RW - 0.0030, 0.098, -0.0380), (RW + 0.0012, 0.098, -0.0380), 0.0040, 24)                # safety button
    ML.box(bm, -RW - 0.0018, -RW + 0.0004, 0.035, 0.050, -0.0410, -0.0350)                               # slide release


def build_barrel():
    b = S.cyl((0, 0.170, 0), (0, MUZZLE_Y, 0), 0.0120, r=0.0008)
    collar = S.cyl((0, 0.170, 0), (0, 0.205, 0), 0.0150, r=0.0010)
    rib = S.boxr(-0.0035, 0.0035, 0.220, MUZZLE_Y - 0.004, 0.0100, 0.0160, r=0.0008)
    post = S.boxr(-0.0014, 0.0014, MUZZLE_Y - 0.020, MUZZLE_Y - 0.008, 0.0120, RING_Z, r=0.0005)
    ring = S.cyl((0, MUZZLE_Y - 0.030, TUBE_Z), (0, MUZZLE_Y - 0.010, TUBE_Z), TUBE_R + 0.0025, r=0.001)    # barrel-tube clamp band
    web = S.boxr(-0.0055, 0.0055, MUZZLE_Y - 0.030, MUZZLE_Y - 0.010, TUBE_Z, 0.0, r=0.0015)
    f = S.SU(0.0025, b, collar)
    f = S.SU(0.0012, f, rib, post)
    f = S.SU(0.0020, f, ring, web)
    cuts = [S.cyl((0, 0.1, 0), (0, MUZZLE_Y + 0.01, 0), 0.0093), S.cyl((0, 0.1, TUBE_Z), (0, MUZZLE_Y, TUBE_Z), TUBE_R + 0.0002)]
    for k in range(int((MUZZLE_Y - 0.250) / 0.022)): cuts.append(S.boxr(-0.01, 0.01, 0.238 + 0.022 * k, 0.252 + 0.022 * k, 0.0108, 0.0138, r=0.0006))   # vent-rib windows under the top strip
    cuts += [S.boxr(-0.0036 + 0.0012 * k - 0.00025, -0.0036 + 0.0012 * k + 0.00025, 0.226, MUZZLE_Y - 0.006, 0.0156, 0.02) for k in range(1, 6)]   # anti-glare grooves
    cuts.append(S.cyl((-0.02, MUZZLE_Y - 0.020, TUBE_Z - 0.006), (0.02, MUZZLE_Y - 0.020, TUBE_Z - 0.006), 0.0012))
    return S.SD(0.0004, f, *cuts)


def tube(bm):
    ML.lathe(bm, [(TUBE_R, 0.178), (TUBE_R, MUZZLE_Y - 0.004)], 40, axis_pt=(0, 0, TUBE_Z), cap0=False, cap1=False)


def build_cap():
    c = ML.knurl_sdf((0, MUZZLE_Y - 0.004, TUBE_Z), (0, MUZZLE_Y + 0.020, TUBE_Z), 0.0132, 16, 0.0006, r=0.0025)
    loop = S.D(S.cyl((-0.0035, MUZZLE_Y + 0.009, TUBE_Z - 0.0145), (0.0035, MUZZLE_Y + 0.009, TUBE_Z - 0.0145), 0.0060, r=0.0008),
               S.cyl((-0.01, MUZZLE_Y + 0.009, TUBE_Z - 0.0145), (0.01, MUZZLE_Y + 0.009, TUBE_Z - 0.0145), 0.0034))
    return S.SU(0.0012, c, loop)


def build_ghost():
    base = S.boxr(-0.0100, 0.0100, 0.010, 0.040, 0.0160, 0.0250, r=0.0015)
    ears = S.U(*[S.prism(S.fillet([(0.014, 0.0240), (0.036, 0.0240), (0.034, 0.0470), (0.020, 0.0470)], 0.0025, 4), 'yz',
                         min(sx * 0.0100, sx * 0.0065), max(sx * 0.0100, sx * 0.0065), r=0.0008) for sx in (-1, 1)])
    ring = S.D(S.cyl((0, 0.022, RING_Z), (0, 0.028, RING_Z), 0.0058, r=0.0008), S.cyl((0, 0.01, RING_Z), (0, 0.04, RING_Z), 0.0034))
    stem = S.boxr(-0.0022, 0.0022, 0.022, 0.028, 0.0230, RING_Z - 0.004, r=0.0008)
    f = S.SU(0.0015, base, ears, stem)
    return S.U(f, ring)


SH_X, SH_Z = -RW - 0.0128, -0.0330          # side-saddle shells: vertical, brass heads down
SHELLS = [(SH_X, 0.040 + 0.0215 * k, SH_Z) for k in range(6)]


def build_saddle():
    plate = S.boxr(-RW - 0.0032, -RW + 0.0004, 0.026, 0.162, -0.0400, 0.0060, r=0.0020)
    band = S.U(*[S.cyl((x, y, -0.0280), (x, y, -0.0110), 0.0121, r=0.0010) for x, y, z in SHELLS])          # shell loops hugging each hull
    lip = S.U(*[S.cyl((x, y, -0.0462), (x, y, -0.0440), 0.0085, r=0.0006) for x, y, z in SHELLS])           # rest pads under the heads
    web = S.boxr(-RW - 0.0080, -RW - 0.0010, 0.026, 0.162, -0.0462, -0.0110, r=0.0015)
    f = S.SU(0.0015, plate, band, lip, web)
    cuts = [S.cyl((x, y, -0.0446), (x, y, 0.03), 0.0100) for x, y, z in SHELLS]
    cuts += [S.cyl((-RW - 0.03, y, -0.0190), (-RW + 0.0010, y, -0.0190), 0.0016) for y in (0.0295, 0.1585)]
    return S.SD(0.0006, f, *cuts)


def saddle_screws(bm):
    for y in (0.0295, 0.1585): ML.cyl(bm, (-RW - 0.0182, y, -0.0190), (-RW - 0.0150, y, -0.0190), 0.0030, 20)


def shell_prof(part):
    if part == 'hull': return [(0.0098, 0.0040), (0.0098, 0.0420), (0.0091, 0.0442), (0.0050, 0.0447)]
    return [(0.0, -0.0115), (0.0104, -0.0115), (0.0104, -0.0104), (0.0099, -0.0098), (0.0099, 0.0040)]


GREEN = (0, 1)           # rear two: green-hull slugs, front four: red buckshot


def saddle_shells(part, which=None):
    def b(bm):
        for i, (x, y, z) in enumerate(SHELLS):
            if which == 'red' and i in GREEN or which == 'green' and i not in GREEN: continue
            ML.lathe(bm, shell_prof(part), 32, axis='Z', M=Matrix.Translation((x, y, z)), cap0=(part != 'hull'), cap1=(part == 'hull'))
    return b


def build_forend():
    y0, y1 = FE
    def body(x, y, z):
        zc = TUBE_Z + 0.0010
        d = S.circle2d(x, z, 0.0, zc, 0.0225)
        d = np.maximum(d, (z - 0.0010))                                        # flat top under the barrel
        return S.extrude(d, y - (y0 + y1) / 2, (y1 - y0) / 2, 0.0040)
    ribs = []
    for k in range(9):
        yc = y0 + 0.020 + 0.0155 * k
        ribs.append(lambda x, y, z, yc=yc: S.extrude(S.circle2d(x, z, 0.0, TUBE_Z + 0.001, 0.0240), y - yc, 0.0028, 0.0012))
    f = S.SU(0.0010, body, *ribs)
    f = S.I(f, lambda x, y, z: z - 0.0010)
    cuts = [S.boxr(-0.0035, 0.0035, y0 - 0.01, y1 + 0.01, 0.0001, 0.01)] + [S.cyl((0, y0 - 0.01, TUBE_Z), (0, y1 + 0.01, TUBE_Z), TUBE_R + 0.0004), S.cyl((0, y0 - 0.01, 0), (0, y1 + 0.01, 0), 0.0124)]
    return S.SD(0.0006, f, *cuts)


def fe_attr(V):
    return {'stip': (V[:, 2] < TUBE_Z - 0.016).astype(np.float32) * 0.6}


def action_bars(bm):
    for sx in (-1, 1): ML.box(bm, sx * 0.0115 - 0.0010, sx * 0.0115 + 0.0010, 0.100, FE[0] + 0.020, TUBE_Z + 0.002, TUBE_Z + 0.008)


STK = S.fillet([(-0.004, 0.0170), (-0.070, 0.0205), (BUTT_Y + 0.020, 0.0215), (BUTT_Y + 0.020, -0.1150), (BUTT_Y + 0.045, -0.1150),
                (-0.150, -0.0680), (-0.075, -0.0520), (-0.040, -0.0500), (-0.004, -0.0420)], [0.004, 0.06, 0.008, 0.012, 0.02, 0.08, 0.03, 0.01, 0.004], 10)
WIN = S.fillet([(-0.095, 0.0020), (BUTT_Y + 0.075, 0.0030), (BUTT_Y + 0.075, -0.0700), (-0.170, -0.0480), (-0.110, -0.0300)], [0.012, 0.014, 0.014, 0.03, 0.02], 8)


def build_stock():
    def w(y): return np.interp(y, [BUTT_Y + 0.02, -0.16, -0.03, 0.0], [0.0210, 0.0195, 0.0160, 0.0150])
    f = lambda x, y, z: S.extrude(S.poly2d(y, z, STK), x, w(y), 0.0075)
    win = lambda x, y, z: S.extrude(S.poly2d(y, z, WIN), x, 0.05, 0.0)                     # open skeleton window
    def flute(x, y, z): return np.maximum(S.rrect2d(y, z, -0.060, -0.020, 0.030, 0.0045, 0.0045), (w(y) - 0.0012) - np.abs(x))
    cuts = [win, flute, S.cyl((-0.03, BUTT_Y + 0.040, -0.098), (0.03, BUTT_Y + 0.040, -0.098), 0.0040),
            S.boxr(-0.03, 0.03, BUTT_Y + 0.040, BUTT_Y + 0.062, -0.1050, -0.0960, r=0.003)]                   # sling slot
    return S.SD(0.0018, f, *cuts)


def stock_attr(V):
    a = np.clip((V[:, 1] + 0.125) / 0.045, 0, 1) * np.clip((0.006 - V[:, 2]) / 0.012, 0, 1) * np.clip((np.abs(V[:, 0]) - 0.011) / 0.003, 0, 1)
    return {'stip': (a * 0.8).astype(np.float32)}


def build_pad():
    def pad(x, y, z): return S.extrude(S.poly2d(x, z, S.fillet([(-0.0215, 0.0215), (0.0215, 0.0215), (0.0215, -0.1150), (-0.0215, -0.1150)], 0.010, 6)),
                                      y - (BUTT_Y + 0.010), 0.0100, 0.0030)
    cuts = [S.boxr(-0.04, 0.04, BUTT_Y - 0.01, BUTT_Y + 0.0016, z - 0.0013, z + 0.0013, r=0.0004) for z in np.arange(0.016, -0.112, -0.0065)]
    for z in (-0.020, -0.070): cuts.append(S.boxr(-0.04, 0.04, BUTT_Y + 0.008, BUTT_Y + 0.016, z - 0.012, z + 0.012, r=0.004) if False else S.boxr(-0.0215, -0.0195, BUTT_Y + 0.004, BUTT_Y + 0.016, z - 0.012, z + 0.012, r=0.001))
    return S.SD(0.0006, pad, *cuts)


def loose_shell(part):
    def b(bm):
        Mt = Matrix.Translation((0.0, 0.112, TUBE_Z)) @ Matrix.Rotation(math.radians(-90), 4, 'X')   # next shell, hidden in the loading port
        ML.lathe(bm, shell_prof(part), 28, axis='Z', M=Mt, cap0=(part != 'hull'), cap1=(part == 'hull'))
    return b


PARTS = {
    'G_Receiver': dict(f=build_receiver, mat='park', bmin=(-0.0170, -0.010, -0.0760), bmax=(0.0170, 0.186, 0.0210), h=0.00022, tris=320000),
    'G_BCG': dict(f=build_bolt, mat='bolt', bmin=(-0.001, 0.062, -0.007), bmax=(0.0125, 0.126, 0.0135), h=0.00012, tris=30000),
    'G_Pins': dict(mesh=pins, mat='steelBlk', bevel=0.0003),
    'G_Barrel': dict(f=build_barrel, mat='park', bmin=(-0.0160, 0.168, TUBE_Z - 0.0160), bmax=(0.0160, MUZZLE_Y + 0.002, RING_Z + 0.002), h=0.00022, tris=260000),
    'G_MagTube': dict(mesh=tube, mat='park', bevel=0.0003),
    'G_TubeCap': dict(f=build_cap, mat='park', bmin=(-0.0150, MUZZLE_Y - 0.006, TUBE_Z - 0.0220), bmax=(0.0150, MUZZLE_Y + 0.022, TUBE_Z + 0.0150), h=0.00010, tris=60000),
    'G_Ghost': dict(f=build_ghost, mat='park', bmin=(-0.0120, 0.008, 0.0140), bmax=(0.0120, 0.042, 0.0480), h=0.00008, tris=60000),
    'G_Saddle': dict(f=build_saddle, mat='anod', bmin=(-0.0425, 0.014, -0.0480), bmax=(-0.0130, 0.174, 0.0085), h=0.00014, tris=70000),
    'G_SaddleScrews': dict(mesh=saddle_screws, mat='steelBlk', bevel=0.0003),
    'G_SaddleHulls': dict(mesh=saddle_shells('hull', 'red'), mat='hull', sharp=50),
    'G_SaddleHullsG': dict(mesh=saddle_shells('hull', 'green'), mat='hullG', sharp=50),
    'G_SaddleHeads': dict(mesh=saddle_shells('head'), mat='brass', sharp=50),
    'G_Forend': dict(f=build_forend, mat='poly', bmin=(-0.0260, FE[0] - 0.004, TUBE_Z - 0.0270), bmax=(0.0260, FE[1] + 0.004, 0.0020), h=0.00018, tris=120000, attr=fe_attr, bolt=True),
    'G_ActionBars': dict(mesh=action_bars, mat='steelBlk', bolt=True),
    'G_Grip': dict(PG.PARTS['G_Grip'], mat='poly'),
    'G_Trigger': SM.PARTS['G_Trigger'],
    'G_Stock': dict(f=build_stock, mat='poly', bmin=(-0.0240, BUTT_Y + 0.018, -0.1230), bmax=(0.0240, 0.000, 0.0230), h=0.00024, tris=160000, attr=stock_attr),
    'G_ButtPad': dict(f=build_pad, mat='rubber', bmin=(-0.0240, BUTT_Y - 0.002, -0.1230), bmax=(0.0240, BUTT_Y + 0.022, 0.0230), h=0.00018, tris=80000),
    'G_Magazine': dict(mesh=loose_shell('hull'), mat='hull', mag=True, sharp=50),
    'G_MagCases': dict(mesh=loose_shell('head'), mat='brass', mag=True, sharp=50),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, MUZZLE_Y - 0.020, 0), (0, MUZZLE_Y - 0.019, 0), 0.0093, 24), mat='bore'),
}
