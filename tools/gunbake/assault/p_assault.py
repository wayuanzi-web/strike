"""虎賁 assault rifle (original design): stamped receiver with pressed ribs and rivets under a ribbed sheet-metal top cover;
gas tube above the barrel; laminated-wood lower + upper handguard, grip and fixed stock with steel ferrules and butt
plate; long strongly curved ribbed steel magazine; right-side charging handle on the bolt carrier (= node 'bolt', cycles
with every shot); open sights (square rear notch, post in a square hood); slant-cut two-port muzzle device."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_lower as L
import p_small as SM
import p_grip as PG
from mathutils import Matrix


def rib(x, z, y0, y1, r=0.0030):                  # half-sunk longitudinal bead
    return S.cyl((x, y0, z), (x, y1, z), r, r=r * 0.95)


# ---------------------------------------------------------------- receiver
def build_receiver():
    P = S.fillet([(-0.0130, 0.0085), (-0.0060, 0.0155), (0.1880, 0.0155), (0.1920, 0.0210), (0.2380, 0.0210), (0.2420, 0.0150), (0.2420, -0.0240), (0.2340, -0.0310),
                  (0.1760, -0.0330), (0.1720, -0.0430), (0.0060, -0.0430), (-0.0130, -0.0290)],
                 [0.004, 0.003, 0.001, 0.002, 0.003, 0.003, 0.004, 0.004, 0.003, 0.003, 0.006, 0.006], 6)
    body = S.prism(P, 'yz', -RW, RW, r=0.0018)
    trun = S.boxr(-0.0186, 0.0186, 0.1940, 0.2420, -0.0290, 0.0180, r=0.0022)
    sbase = S.prism(S.fillet([(0.1900, 0.0150), (0.1900, 0.0290), (0.2040, 0.0345), (0.2340, 0.0345), (0.2400, 0.0290), (0.2400, 0.0150)], [0.0, 0.003, 0.004, 0.003, 0.003, 0.0], 5), 'yz', -0.0125, 0.0125, r=0.0014)
    beads = S.U(*[rib(sx * (RW - 0.0012), z, y0, y1) for sx in (-1, 1) for z, y0, y1 in ((-0.0365, 0.0140, 0.0900), (-0.0060, 0.0100, 0.0560))])
    flange = S.boxr(-RW - 0.0011, RW + 0.0011, 0.1000, 0.1740, -0.0440, -0.0385, r=0.0010)               # folded lip round the magazine opening
    go, gi = L.guard2d(); guard = S.D(S.prism(go, 'yz', -0.0058, 0.0058, r=0.0016), S.prism(gi, 'yz', -0.02, 0.02))
    f = S.SU(0.0020, body, trun, sbase); f = S.SU(0.0012, f, beads, flange); f = S.SU(0.0030, f, guard)
    cuts = [S.boxr(-0.0134, 0.0134, 0.0120, 0.1870, -0.0200, 0.0300, r=0.0010),                              # inside
            S.boxr(-0.0134, 0.0134, 0.1030, 0.1670, -0.0600, -0.0100, r=0.0015),                             # magazine opening
            S.boxr(0.0100, 0.0300, 0.0980, 0.1720, -0.0050, 0.0300, r=0.0022),                              # ejection port (right)
            S.boxr(0.0100, 0.0300, 0.0640, 0.1100, 0.0030, 0.0122, r=0.0014),                               # handle slot
            S.boxr(-0.0040, 0.0040, 0.0555, 0.0835, -0.0600, -0.0300, r=0.0006),
            S.cyl((0, 0.18, 0), (0, 0.26, 0), 0.0098), S.cyl((0, 0.235, GZ), (0, 0.26, GZ), GR - 0.001),
            S.boxr(-0.0062, 0.0062, 0.1850, 0.2320, 0.0300, 0.0400, r=0.0008)]                               # sight-leaf bed
    for sx in (-1, 1):                                                                                      # dimple above the magazine + long panel
        a = (sx * (RW - 0.0010), sx * 0.05); lo, hi = min(a), max(a)
        cuts.append(S.prism(S.fillet([(0.1120, -0.0320), (0.1580, -0.0320), (0.1580, -0.0190), (0.1120, -0.0190)], 0.0050, 6), 'yz', lo, hi))
        cuts.append(S.prism(S.fillet([(0.0180, -0.0300), (0.0820, -0.0300), (0.0820, -0.0130), (0.0180, -0.0130)], 0.0040, 6), 'yz', lo, hi) if sx < 0 else S.cyl((RW + 0.004, 0.0300, -0.0150), (RW - 0.0008, 0.0300, -0.0150), 0.0075))
        cuts.append(S.prism(S.fillet([(0.2010, -0.0220), (0.2340, -0.0220), (0.2340, 0.0080), (0.2010, 0.0080)], 0.0030, 5), 'yz', min(sx * 0.0178, sx * 0.05), max(sx * 0.0178, sx * 0.05)))
    return S.SD(0.0006, f, *cuts)


RIV = [(0.0040, -0.0330), (0.0040, -0.0080), (0.0930, -0.0290), (0.0930, -0.0080), (0.1760, -0.0240), (0.1850, -0.0110), (0.1850, 0.0080), (0.0930, -0.0390)]


def rivets(bm):
    for y, z in RIV:
        for sx in (-1, 1):
            M = Matrix.Translation((sx * (RW - 0.0003), y, z)) @ Matrix.Rotation(-sx * math.pi / 2, 4, 'Z')
            ML.lathe(bm, [(0.0033, -0.0005), (0.0033, 0.0004), (0.0027, 0.0012), (0.0015, 0.0017), (0.0, 0.0018)], 18, M=M, cap0=False, cap1=False)


def pins(bm):
    for y, z, r in ((0.0680, -0.0330, 0.0024), (0.0500, -0.0220, 0.0024)): ML.cyl(bm, (-RW - 0.0006, y, z), (RW + 0.0006, y, z), r, 18)
    ML.cyl(bm, (-0.0200, 0.2220, -0.0170), (0.0200, 0.2220, -0.0170), 0.0030, 20)                               # handguard latch pin
    ML.box(bm, 0.0190, 0.0212, 0.2160, 0.2380, -0.0190, -0.0150)


def build_cover():
    half = [(RW - 0.0004, 0.0140), (RW - 0.0004, 0.0215), (0.0132, 0.0300), (0.0060, 0.0330)]
    P = S.fillet(half + [(-x, z) for x, z in half[::-1]], [0.0004, 0.004, 0.005, 0.004, 0.004, 0.005, 0.004, 0.0004], 8)
    sh = S.prism(P, 'xz', -0.0060, 0.1905, r=0.0014)
    ribs = []                                                                                              # pressed transverse ribs over the crown
    for k in range(6):
        yc = 0.0180 + 0.0250 * k
        ribs.append(S.I(S.offset(lambda x, y, z: S.poly2d(x, z, P), 0.0013), lambda x, y, z, yc=yc: np.abs(y - yc) - 0.0032 - 0.0, lambda x, y, z: 0.0236 - z))
    spine = S.boxr(-0.0032, 0.0032, 0.0050, 0.1840, 0.0320, 0.0340, r=0.0010)
    f = S.SU(0.0030, sh, *ribs); f = S.SU(0.0010, f, spine)
    cuts = [S.boxr(-RW + 0.0016, RW - 0.0016, -0.0030, 0.1950, 0.0, 0.0260, r=0.0025), S.boxr(0.0060, 0.0400, 0.0960, 0.1740, 0.0, 0.0225, r=0.0030), S.boxr(0.0060, 0.04, 0.0620, 0.1100, 0.0, 0.0128, r=0.0014)]
    return S.SD(0.0005, f, *cuts)


def build_button():                                                                                        # cover release, rear
    return S.SU(0.001, S.boxr(-0.0070, 0.0070, -0.0105, -0.0040, 0.0180, 0.0270, r=0.0012), S.boxr(-0.0045, 0.0045, -0.0125, -0.0060, 0.0200, 0.0250, r=0.0010))


def build_carrier():
    f = S.SU(0.0020, S.boxr(-0.0118, 0.0124, 0.0780, 0.1780, -0.0030, 0.0165, r=0.0028), S.cyl((0, 0.0900, 0), (0, 0.1840, 0), 0.0092, r=0.0010))
    stem = S.boxr(0.0100, 0.0350, HND[0] - 0.0050, HND[0] + 0.0040, HND[1] - 0.0032, HND[1] + 0.0032, r=0.0018)
    knob = S.prism(S.fillet([(HND[0] - 0.0125, HND[1] - 0.0045), (HND[0] - 0.0075, HND[1] + 0.0095), (HND[0] + 0.0045, HND[1] + 0.0095), (HND[0] + 0.0045, HND[1] - 0.0045)], [0.003, 0.004, 0.004, 0.003], 6), 'yz', 0.0315, 0.0425, r=0.0028)      # swept-back paddle
    f = S.SU(0.0018, f, stem, knob)
    cuts = [S.boxr(0.0117, 0.03, 0.1040, 0.1400, 0.0010, 0.0040, r=0.0006), S.cyl((0.0125, 0.1700, 0.0040), (0.0125, 0.1900, 0.0040), 0.0035)]
    cuts += [S.boxr(0.0417, 0.05, HND[0] - 0.0085 + 0.0034 * k, HND[0] - 0.0071 + 0.0034 * k, -0.01, 0.03) for k in range(4)]
    return S.SD(0.0004, f, *cuts)


def build_selector():                                                                                      # stamped safety lever (right) + small thumb lever (left)
    P = S.fillet([(0.0240, -0.0200), (0.0240, -0.0100), (0.0360, -0.0080), (0.0800, -0.0010), (0.0860, 0.0010), (0.0870, -0.0050), (0.0380, -0.0190), (0.0330, -0.0215)], [0.004, 0.004, 0.006, 0.004, 0.001, 0.002, 0.006, 0.004], 6)
    f = S.SU(0.0010, S.prism(P, 'yz', RW + 0.0006, RW + 0.0024, r=0.0005), S.cyl((RW - 0.002, 0.0300, -0.0150), (RW + 0.0036, 0.0300, -0.0150), 0.0062, r=0.0008), S.boxr(RW + 0.0010, RW + 0.0062, 0.0790, 0.0850, -0.0040, 0.0000, r=0.0010))
    g = S.SU(0.0010, S.cyl((-RW - 0.0030, 0.0300, -0.0150), (-RW + 0.002, 0.0300, -0.0150), 0.0052, r=0.0008), S.boxr(-RW - 0.0040, -RW - 0.0010, 0.0290, 0.0440, -0.0172, -0.0128, r=0.0010))
    return S.U(f, g)


def build_magrel():
    P = S.fillet([(0.0968, -0.0400), (0.0968, -0.0620), (0.0950, -0.0690), (0.0985, -0.0700), (0.1015, -0.0600), (0.1015, -0.0400)], [0, 0.004, 0.0012, 0.0012, 0.004, 0], 5)
    return S.prism(P, 'yz', -0.0080, 0.0080, r=0.0008)


def build_leaf():                                                                                          # rear sight: leaf with slider + square notch blade
    f = S.SU(0.0008, S.boxr(-0.0058, 0.0058, 0.1950, 0.2300, 0.0342, 0.0368, r=0.0006), S.boxr(-0.0090, 0.0090, 0.2060, 0.2130, 0.0335, 0.0385, r=0.0012),
             S.prism(S.fillet([(-0.0122, 0.0345), (-0.0122, 0.0445), (-0.0098, 0.0478), (0.0098, 0.0478), (0.0122, 0.0445), (0.0122, 0.0345)], [0.001, 0.002, 0.0015, 0.0015, 0.002, 0.001], 4), 'xz', NOTCH_Y - 0.0020, NOTCH_Y + 0.0015, r=0.0004))
    cuts = [S.boxr(-0.0044, 0.0044, 0.19, 0.2050, 0.0402, 0.06, r=0.0003)] + [S.boxr(-0.0085 + 0.0, 0.0085, NOTCH_Y - 0.0030, NOTCH_Y - 0.0018, z, z + 0.0004) for z in (0.0372, 0.0384)]
    return S.SD(0.0002, f, *cuts)


# ---------------------------------------------------------------- barrel group
def build_barrel():
    b = S.revolve([(0.0, 0.2380), (0.0125, 0.2380), (0.0125, 0.2560), (0.0102, 0.2600), (0.0094, 0.4000), (0.0086, 0.4300), (0.0080, 0.5650), (0.0, 0.5650)], (0, 0, 0), 'y')
    return S.D(b, S.cyl((0, 0.2, 0), (0, 0.7, 0), 0.0032))


def gas_tube(bm):
    ML.lathe(bm, [(GR, 0.2380), (GR, 0.4280)], 32, axis_pt=(0, 0, GZ), cap0=False, cap1=False)
    ML.sweep_circle(bm, [(0.0, 0.3950, -0.0165), (0.0, 0.5500, -0.0150)], 0.0024, 12)                          # cleaning rod under the barrel


def build_gasblock():
    b = S.cyl((0, 0.4160, 0), (0, 0.4440, 0), 0.0132, r=0.0010); g = S.cyl((0, 0.4100, GZ), (0, 0.4420, GZ), 0.0112, r=0.0012)
    web = S.prism(S.fillet([(0.4170, 0.0), (0.4170, GZ), (0.4400, GZ), (0.4460, 0.0)], 0.001, 3), 'yz', -0.0076, 0.0076, r=0.0012)
    lug = S.boxr(-0.0050, 0.0050, 0.4180, 0.4400, -0.0215, -0.0080, r=0.0016)
    f = S.SU(0.0028, b, g, web, lug)
    cuts = [S.cyl((0, 0.40, 0), (0, 0.46, 0), 0.0085), S.cyl((0, 0.40, GZ), (0, 0.436, GZ), GR - 0.0004), S.cyl((-0.02, 0.4310, 0.0145), (0.02, 0.4310, 0.0145), 0.0022), S.cyl((0, 0.41, -0.0163), (0, 0.45, -0.0163), 0.0028)]
    cuts += [S.D(S.cyl((0, y, GZ), (0, y + 0.0014, GZ), 0.02), S.cyl((0, 0.4, GZ), (0, 0.45, GZ), 0.0104)) for y in (0.4350, 0.4380)]
    return S.SD(0.0004, f, *cuts)


def build_front():                                                                                         # front sight tower, post in a square hood
    b = S.cyl((0, 0.4880, 0), (0, 0.5140, 0), 0.0124, r=0.0010)
    tw = S.prism(S.fillet([(0.4890, 0.0), (0.4940, 0.0365), (0.5085, 0.0365), (0.5130, 0.0)], [0, 0.002, 0.002, 0], 4), 'yz', -0.0064, 0.0064, r=0.0012)
    hood = S.D(lambda x, y, z: S.extrude(S.rrect2d(x, z, 0.0, 0.0475, 0.0146, 0.0132, 0.0050), y - POST_Y, 0.0072, 0.0008), lambda x, y, z: S.extrude(S.rrect2d(x, z, 0.0, 0.0480, 0.0124, 0.0110, 0.0038), y - POST_Y, 0.02))
    post = S.SU(0.0006, S.cyl((0, POST_Y, 0.0350), (0, POST_Y, 0.0405), 0.0028, r=0.0004), S.boxr(-0.0016, 0.0016, POST_Y - 0.0012, POST_Y + 0.0012, 0.0380, SLZ, r=0.0002))
    f = S.SU(0.0020, b, tw); f = S.SU(0.0014, f, hood); f = S.U(f, post)
    cuts = [S.cyl((0, 0.48, 0), (0, 0.52, 0), 0.0078), S.cyl((-0.02, 0.5010, 0.0225), (0.02, 0.5010, 0.0225), 0.0042), S.cyl((-0.02, 0.4935, -0.0060), (0.02, 0.4935, -0.0060), 0.0012), S.cyl((-0.02, 0.5085, -0.0060), (0.02, 0.5085, -0.0060), 0.0012)]
    return S.SD(0.0004, f, *cuts)


def dots(bm):                                                                                              # cream-painted aiming dots: post + either side of the notch
    for x, y, z, r in ((0.0, POST_Y - 0.0014, SLZ - 0.0017, 0.00115), (-0.0075, NOTCH_Y - 0.0022, SLZ - 0.0022, 0.00115), (0.0075, NOTCH_Y - 0.0022, SLZ - 0.0022, 0.00115)):
        bm.faces.new([bm.verts.new((x + r * math.cos(2 * math.pi * k / 16), y, z + r * math.sin(2 * math.pi * k / 16))) for k in range(16)])


def build_muzzle():
    b = S.revolve([(0.0, 0.5520), (0.0108, 0.5520), (0.0122, 0.5535), (0.0122, 0.5610), (0.0108, 0.5630), (0.0114, 0.5680), (0.0130, 0.5720), (0.0130, 0.6100), (0.0, 0.6100)], (0, 0, 0), 'y')
    slant = lambda x, y, z: (0.5960 - 0.60 * z - y) * 0.857
    cuts = [slant, S.cyl((0, 0.54, 0), (0, 0.62, 0), 0.0048), S.cyl((0, 0.5780, 0), (0, 0.62, 0), 0.0088)]
    for sx in (-1, 1): cuts.append(S.xform(S.boxr(0.0, 0.03, 0.5765, 0.5835, -0.0040, 0.0040, r=0.0024), S.rot_y(-32 if sx > 0 else 212)))        # two upper ports
    cuts += [S.boxr(min(sx * 0.0114, sx * 0.02), max(sx * 0.0114, sx * 0.02), 0.5540, 0.5605, -0.02, 0.02) for sx in (-1, 1)]
    return S.SD(0.0005, b, *cuts)


# ---------------------------------------------------------------- wood
def build_hg_low():
    y0, y1 = 0.2500, 0.3960
    P = S.fillet([(0.0142, 0.0098), (0.0212, 0.0060), (0.0238, -0.0100), (0.0196, -0.0262), (0.0070, -0.0320), (-0.0070, -0.0320), (-0.0196, -0.0262), (-0.0238, -0.0100), (-0.0212, 0.0060), (-0.0142, 0.0098)],
                 [0.002, 0.005, 0.012, 0.010, 0.008, 0.008, 0.010, 0.012, 0.005, 0.002], 8)
    def body(x, y, z):
        t = (y - y0) / (y1 - y0); k = 1.0 - 0.085 * np.sin(np.clip(t, 0, 1) * math.pi) + 0.075 * np.clip((t - 0.80) / 0.2, 0, 1) ** 2 + 0.05 * np.clip((0.15 - t) / 0.15, 0, 1)
        return S.extrude(S.poly2d(x * k, (z - 0.004) * k + 0.004, P), y - (y0 + y1) / 2, (y1 - y0) / 2, 0.0014)
    cuts = [S.cyl((0, 0.2, 0), (0, 0.5, 0), 0.0122), S.boxr(-0.0122, 0.0122, 0.2, 0.5, 0.0, 0.03)]
    for sx in (-1, 1): cuts.append(S.xform(S.cyl((0, y0 + 0.022, 0), (0, y1 - 0.026, 0), 0.0052, r=0.0045), np.array([[1, 0, 0, -sx * 0.0262], [0, 1, 0, 0], [0, 0, 1, 0.0030], [0, 0, 0, 1.0]])))     # finger channel
    return S.SD(0.0020, body, *cuts)


def build_hg_up():
    y0, y1 = 0.2560, 0.3900
    P = S.fillet([(0.0142, 0.0118), (0.0172, 0.0180), (0.0158, 0.0300), (0.0085, 0.0385), (-0.0085, 0.0385), (-0.0158, 0.0300), (-0.0172, 0.0180), (-0.0142, 0.0118)], [0.001, 0.004, 0.007, 0.007, 0.007, 0.007, 0.004, 0.001], 8)
    f = lambda x, y, z: S.extrude(S.poly2d(x, z, P), y - (y0 + y1) / 2, (y1 - y0) / 2, 0.0014)
    cuts = [S.cyl((0, 0.2, GZ), (0, 0.5, GZ), GR + 0.0008), S.boxr(-0.0088, 0.0088, 0.2, 0.5, 0.0, GZ)]
    for k in range(3): cuts.append(lambda x, y, z, k=k: np.maximum(S.rrect2d((y - (0.2900 + 0.033 * k)) - (z - 0.022) * 0.5, z, 0.0, 0.0215, 0.0085, 0.0026, 0.0025), 0.009 - np.abs(x)))     # slanted vents
    return S.SD(0.0012, f, *cuts)


def build_ferrules():
    P = S.fillet([(0.0208, 0.0085), (0.0244, -0.0100), (0.0204, -0.0275), (0.0076, -0.0334), (-0.0076, -0.0334), (-0.0204, -0.0275), (-0.0244, -0.0100), (-0.0208, 0.0085)], [0.004, 0.012, 0.010, 0.008, 0.008, 0.010, 0.012, 0.004], 8)
    lo = lambda a, b, k: (lambda x, y, z: S.extrude(S.poly2d(x * k, (z - 0.004) * k + 0.004, P), y - (a + b) / 2, (b - a) / 2, 0.0010))
    front, back = lo(0.3935, 0.4070, 1.03), lo(0.2425, 0.2525, 1.0)
    u1 = lambda a, b: S.D(lambda x, y, z: S.extrude(S.rrect2d(x, z, 0.0, 0.0256, 0.0185, 0.0148, 0.0100), y - (a + b) / 2, (b - a) / 2, 0.0010), S.cyl((0, 0.2, GZ), (0, 0.5, GZ), GR))
    f = S.U(front, back, u1(0.3870, 0.3950), u1(0.2500, 0.2580)); 
    return S.SD(0.0004, f, S.cyl((0, 0.2, 0), (0, 0.5, 0), 0.0104), S.boxr(-0.0070, 0.0070, 0.3990, 0.4200, -0.040, -0.0270, r=0.0015))


GP = S.fillet([(0.0225, -0.0050), (0.0215, 0.0180), (0.0240, 0.0420), (0.0215, 0.0700), (0.0245, 0.0960), (0.0215, 0.1040), (-0.0170, 0.1040), (-0.0205, 0.0970), (-0.0185, 0.0650), (-0.0225, 0.0300), (-0.0225, -0.0050)],
              [0.001, 0.02, 0.02, 0.02, 0.006, 0.005, 0.005, 0.008, 0.03, 0.03, 0.001], 10)


def build_grip():
    def f(x, y, z):
        lx, u, w = PG.local(x, y, z); h = 0.0138 - 0.0016 * np.sin(np.clip(w / 0.10, 0, 1) * math.pi) + 0.0012 * np.clip((w - 0.075) / 0.03, 0, 1)
        return S.extrude(S.poly2d(u, w, GP), lx, h, 0.0088)
    def chk(x, y, z):                                                                                      # cut checkering field on the flanks
        lx, u, w = PG.local(x, y, z); a = (u + w) / 0.00300; b = (u - w) / 0.00300
        g = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))) * 0.00300 * 0.7071
        reg = S.rrect2d(u, w, 0.001, 0.052, 0.0125, 0.0300, 0.0080)
        h = 0.0138 - 0.0016 * np.sin(np.clip(w / 0.10, 0, 1) * math.pi) + 0.0012 * np.clip((w - 0.075) / 0.03, 0, 1)
        return np.maximum(np.maximum(g - 0.00032, reg), (h - 0.0007) - np.abs(lx))
    return S.D(S.I(f, lambda x, y, z: z + 0.0415), chk)


def grip_attr(V):                                                                                          # checkered field: keep the finish, collect grime
    lx, u, w = PG.local(V[:, 0], V[:, 1], V[:, 2])
    return {'stip': np.clip(-S.rrect2d(u, w, 0.001, 0.052, 0.0130, 0.0305, 0.0080) / 0.0006, 0, 1).astype(np.float32) * (np.abs(lx) > 0.009)}


STK = S.fillet([(-0.0080, 0.0085), (-0.0300, 0.0060), (-0.0620, 0.0000), (-0.1100, 0.0010), (BUTT_Y + 0.0060, -0.0020), (BUTT_Y + 0.0060, -0.1240), (BUTT_Y + 0.0300, -0.1240), (-0.1250, -0.0640), (-0.0600, -0.0400), (-0.0080, -0.0330)],
               [0.002, 0.020, 0.030, 0.050, 0.010, 0.012, 0.012, 0.090, 0.050, 0.002], 12)


def stk_w(y): return np.interp(y, [BUTT_Y, -0.180, -0.075, -0.030, 0.0], [0.0212, 0.0205, 0.0160, 0.0150, 0.0162])


def build_stock():
    f = lambda x, y, z: S.extrude(S.poly2d(y, z, STK), x, stk_w(y), 0.0115)
    slot = S.xform(S.boxr(-0.05, 0.05, -0.0170, 0.0170, -0.0055, 0.0055, r=0.0050), np.array([[1, 0, 0, 0], [0, 0.94, 0.342, 0.2000], [0, -0.342, 0.94, -0.0280], [0, 0, 0, 1.0]]))       # sling slot through the butt
    groove = lambda x, y, z: np.maximum(np.maximum(np.abs(np.abs(x) - stk_w(y)) - 0.0012, np.abs(z + 0.0120 + (y + 0.1) * 0.12) - 0.0012), np.abs(y + 0.1500) - 0.0850)
    return S.SD(0.0014, f, slot, groove)


def build_buttplate():
    P = S.fillet([(BUTT_Y + 0.0065, 0.0010), (BUTT_Y - 0.0005, -0.0010), (BUTT_Y - 0.0005, -0.1230), (BUTT_Y + 0.0065, -0.1255)], [0.001, 0.004, 0.004, 0.001], 5)
    f = S.I(S.prism(P, 'yz', -0.0220, 0.0220, r=0.0010), lambda x, y, z: S.rrect2d(x, z, 0.0, -0.0622, 0.0216, 0.0633, 0.0120))
    cuts = [S.boxr(-0.03, 0.03, BUTT_Y - 0.01, BUTT_Y + 0.0002, z - 0.0007, z + 0.0007) for z in np.arange(-0.0140, -0.1130, -0.0040)]
    cuts += [S.cyl((0, BUTT_Y - 0.01, z), (0, BUTT_Y + 0.0012, z), 0.0040) for z in (-0.0085, -0.1170)]
    return S.SD(0.0002, f, *cuts)


def tang(bm):                                                                                              # receiver tang, stock screws, sling swivel
    ML.box(bm, -0.0062, 0.0062, -0.0420, -0.0080, 0.0050, 0.0088)
    for y in (-0.0200, -0.0350): ML.lathe(bm, [(0.0036, 0.0085), (0.0036, 0.0096), (0.0028, 0.0102), (0.0, 0.0102)], 18, axis_pt=(0, y, 0), axis='Z', cap0=False, cap1=False)
    ML.sweep_circle(bm, [(-0.0225, -0.2120, -0.0905), (-0.0262, -0.2100, -0.0960), (-0.0262, -0.2020, -0.1040), (-0.0225, -0.1980, -0.1075)], 0.0016, 10)
    ML.sweep_circle(bm, [(-0.0130, 0.4280, -0.0060), (-0.0190, 0.4280, -0.0070), (-0.0212, 0.4280, -0.0115), (-0.0212, 0.4280, -0.0230), (-0.0170, 0.4280, -0.0262), (-0.0040, 0.4280, -0.0215)], 0.0015, 10)


# ---------------------------------------------------------------- magazine
CY = MYC + MR


def mag_uv(y, z):                                                                                          # s along the curve (0 at the start), yp forward
    ang = np.arctan2(MZ0 - z, CY - y); rho = np.hypot(CY - y, MZ0 - z); up_ = z > MZ0
    return np.where(up_, MZ0 - z, MR * ang), np.where(up_, y - MYC, MR - rho)


def build_mag():
    def body(x, y, z):
        s, u = mag_uv(y, z); hx = MHX - 0.0006 * np.clip(s / MS, 0, 1)
        return np.maximum(np.maximum(S.rrect2d(x, u, 0.0, 0.0, hx, MHY, 0.0035), z + 0.0205), s - MS)
    def lribs(x, y, z):                                                                                    # long pressed side ribs + rear spine
        s, u = mag_uv(y, z); d = 1e3
        for uc in (-0.0165, 0.0, 0.0165): d = np.minimum(d, S.extrude(S.rrect2d(np.abs(x), u, MHX - 0.0004, uc, 0.0013, 0.0036, 0.0011), s - 0.078, 0.066, 0.0030))
        d = np.minimum(d, S.extrude(S.rrect2d(x, u, 0.0, -MHY - 0.0002, 0.0042, 0.0014, 0.0012), s - 0.080, 0.074, 0.0020))
        return d
    def cribs(x, y, z):                                                                                    # short cross ribs, front edge
        s, u = mag_uv(y, z); q = (s - 0.0240) / 0.0165; k = np.clip(np.round(q), 0, 7)
        return S.extrude(S.rrect2d(x, u, 0.0, MHY - 0.0040, MHX + 0.0009, 0.0046, 0.0020), s - 0.0240 - k * 0.0165, 0.0022, 0.0010)
    def plate(x, y, z):
        s, u = mag_uv(y, z); return S.extrude(S.rrect2d(x, u, 0.0, 0.0006, MHX + 0.0014, MHY + 0.0022, 0.0050), s - MS - 0.0008, 0.0030, 0.0010)
    f = S.SU(0.0012, body, lribs); f = S.SU(0.0012, f, cribs); f = S.SU(0.0006, f, plate)
    def cav(x, y, z): return S.extrude(S.rrect2d(x, y, 0.0, MYC, MHX - 0.0013, MHY - 0.0016, 0.0025), z + 0.0200, 0.0090)
    def lips(x, y, z): return S.extrude(S.rrect2d(np.abs(x), y, 0.0098, MYC - 0.0070, 0.0024, 0.0200, 0.0009), z + 0.0212, 0.0010, 0.0004)
    lugs = S.U(S.boxr(-0.0050, 0.0050, MYC + MHY - 0.001, MYC + MHY + 0.0045, -0.0300, -0.0255, r=0.0008), S.boxr(-0.0050, 0.0050, MYC - MHY - 0.0040, MYC - MHY + 0.001, -0.0520, -0.0470, r=0.0008))
    def hole(x, y, z):
        s, u = mag_uv(y, z); return np.maximum(np.minimum(np.hypot(s - 0.1100, u + 0.0082), np.hypot(s - 0.1350, u + 0.0082)) - 0.0021, (MHX - 0.0018) - np.abs(x))
    return S.SU(0.0004, S.SD(0.0004, S.SU(0.0008, f, lugs), cav, hole), lips)


CASE = [(0.0, 0.0), (0.0050, 0.0), (0.0055, 0.0005), (0.0055, 0.0011), (0.0047, 0.0014), (0.0047, 0.0021), (0.0055, 0.0028), (0.0050, 0.0300), (0.0037, 0.0330), (0.0037, 0.0385)]
BUL = [(0.0038, 0.0380), (0.0039, 0.0430), (0.0033, 0.0490), (0.0020, 0.0535), (0.0008, 0.0552), (0.0, 0.0555)]


def rounds(prof, n):
    def b(bm):
        for x, z in ((-0.0032, -0.0195), (0.0040, -0.0275)): ML.lathe(bm, prof, n, M=Matrix.Translation((x, MYC - 0.0275, z)), cap0=False, cap1=False)
    return b


PARTS = {
    'G_Receiver': dict(f=build_receiver, mat='park', bmin=(-0.0205, -0.0150, -0.0740), bmax=(0.0205, 0.2450, 0.0370), h=0.00028, tris=320000),
    'G_Rivets': dict(mesh=rivets, mat='steelBlk', sharp=60),
    'G_Pins': dict(mesh=pins, mat='steelBlk', bevel=0.0003),
    'G_TopCover': dict(f=build_cover, mat='park', bmin=(-0.0190, -0.0080, 0.0120), bmax=(0.0190, 0.1925, 0.0360), h=0.00024, tris=190000),
    'G_CoverButton': dict(f=build_button, mat='steelBlk', bmin=(-0.0085, -0.0140, 0.0165), bmax=(0.0085, -0.0025, 0.0285), h=0.00016, tris=12000),
    'G_Carrier': dict(f=build_carrier, mat='carrier', bmin=(-0.0135, 0.0760, -0.0110), bmax=(0.0440, 0.1860, 0.0190), h=0.00022, tris=90000, bolt=True),
    'G_Selector': dict(f=build_selector, mat='steelBlk', bmin=(-0.0225, 0.0220, -0.0230), bmax=(0.0245, 0.0885, 0.0025), h=0.00018, tris=40000),
    'G_MagRelease': dict(f=build_magrel, mat='steelBlk', bmin=(-0.0095, 0.0935, -0.0715), bmax=(0.0095, 0.1030, -0.0385), h=0.00016, tris=20000),
    'G_RearSight': dict(f=build_leaf, mat='steelBlk', bmin=(-0.0135, 0.1935, 0.0325), bmax=(0.0135, 0.2315, 0.0495), h=0.00012, tris=60000),
    'G_Barrel': dict(f=build_barrel, mat='steelP', bmin=(-0.0140, 0.2360, -0.0140), bmax=(0.0140, 0.5670, 0.0140), h=0.00030, tris=90000),
    'G_GasTube': dict(mesh=gas_tube, mat='steelP', sharp=60),
    'G_GasBlock': dict(f=build_gasblock, mat='steelP', bmin=(-0.0145, 0.4085, -0.0230), bmax=(0.0145, 0.4480, 0.0390), h=0.00022, tris=80000),
    'G_FrontSight': dict(f=build_front, mat='steelP', bmin=(-0.0160, 0.4860, -0.0140), bmax=(0.0160, 0.5160, 0.0625), h=0.00020, tris=110000),
    'G_Muzzle': dict(f=build_muzzle, mat='steelP', bmin=(-0.0145, 0.5505, -0.0145), bmax=(0.0145, 0.6110, 0.0145), h=0.00016, tris=100000),
    'G_HGLower': dict(f=build_hg_low, mat='wood', bmin=(-0.0290, 0.2480, -0.0370), bmax=(0.0290, 0.3980, 0.0125), h=0.00026, tris=170000),
    'G_HGUpper': dict(f=build_hg_up, mat='wood', bmin=(-0.0190, 0.2540, 0.0100), bmax=(0.0190, 0.3920, 0.0405), h=0.00024, tris=120000),
    'G_Ferrules': dict(f=build_ferrules, mat='steelBlk', bmin=(-0.0265, 0.2410, -0.0355), bmax=(0.0265, 0.4085, 0.0415), h=0.00026, tris=70000),
    'G_Grip': dict(f=build_grip, mat='wood', bmin=(-0.0165, -0.0450, -0.1520), bmax=(0.0165, 0.0540, -0.0400), h=0.00020, tris=220000, attr=grip_attr),
    'G_Trigger': SM.PARTS['G_Trigger'],
    'G_Stock': dict(f=build_stock, mat='wood', bmin=(-0.0230, BUTT_Y + 0.0040, -0.1270), bmax=(0.0230, -0.0060, 0.0110), h=0.00032, tris=200000),
    'G_ButtPad': dict(f=build_buttplate, mat='steelP', bmin=(-0.0235, BUTT_Y - 0.0020, -0.1275), bmax=(0.0235, BUTT_Y + 0.0085, 0.0030), h=0.00022, tris=60000),
    'G_StockHW': dict(mesh=tang, mat='steelBlk', sharp=50),
    'G_Magazine': dict(f=build_mag, mat='magsteel', bmin=(-0.0160, 0.0980, -0.2000), bmax=(0.0160, 0.2560, -0.0100), h=0.00028, tris=230000, mag=True),
    'G_MagCases': dict(mesh=rounds(CASE, 20), mat='brass', sharp=40, mag=True),
    'G_MagBullets': dict(mesh=rounds(BUL, 16), mat='copper', sharp=60, mag=True),
    'G_Dot': dict(mesh=dots, mat='paint'),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, 0.5760, 0), (0, 0.5765, 0), 0.0086, 24), mat='bore'),
}
