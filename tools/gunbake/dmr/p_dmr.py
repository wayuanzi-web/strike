"""朱雀 marksman rifle (original design): slim bright fluted barrel with a slab-sided three-chamber brake; monolithic receiver;
long slotted tube handguard with a red-brown lower shell; red-brown skeleton stock with a black cheek rest on posts; straight
ribbed steel magazine; compact mid-power scope on a rearward cantilever mount with a small reflex sight canted 45 deg;
bolt carrier with a hooked handle inside the ejection port (= node 'bolt', cycles every shot); slim bipod folded forward."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_lower as L
import p_small as SM
import p_grip as PG
import p_optic as PO
from p_upper import rail
from mathutils import Matrix


def near(f, lo, hi, m=0.003):                                                                              # skip work on blocks nowhere near a feature (far = +big)
    def g(x, y, z):
        for q, a, b in zip((x, y, z), lo, hi):
            if np.min(q) > b + m or np.max(q) < a - m: return np.full(np.broadcast(x, y, z).shape, 0.05)
        return f(x, y, z)
    return g


def yz(P, r, x0, x1, rr=0.0, seg=6): return S.prism(S.fillet(P, r, seg), 'yz', x0, x1, r=rr)
def cut(P, r, x0, x1, rr=0.0, seg=6):
    Q = np.asarray(P, float); return near(yz(P, r, x0, x1, rr, seg), (x0, *Q.min(0)), (x1, *Q.max(0)))
def side(sx, a, b): return (min(sx * a, sx * b), max(sx * a, sx * b))
def cbox(x0, x1, y0, y1, z0, z1, r=0.0): return near(S.boxr(x0, x1, y0, y1, z0, z1, r=r), (x0, y0, z0), (x1, y1, z1))


# ---------------------------------------------------------------- receiver
def build_receiver():
    half = [(0.0092, 0.0262), (0.0165, 0.0165), (RW, -0.0050), (0.0148, -0.0170)]
    up = S.prism(S.fillet(half + [(-x, z) for x, z in half[::-1]], [0.001, 0.003, 0.004, 0.001, 0.001, 0.004, 0.003, 0.001], 6), 'xz', -0.0125, 0.1950, r=0.0010)
    low = yz([(-0.0125, -0.0140), (0.1950, -0.0140), (0.1950, -0.0280), (0.1770, -0.0440), (0.0060, -0.0440), (-0.0125, -0.0300)], [0, 0, 0.006, 0.003, 0.006, 0.006], -0.0142, 0.0142, 0.0016)
    well = lambda x, y, z: S.extrude(S.rrect2d(x, y - 0.02 * (z + 0.05), 0.0, 0.1330, 0.0170 + 0.0014 * np.clip((-0.0560 - z) / 0.008, 0, 1), 0.0395 + 0.0014 * np.clip((-0.0560 - z) / 0.008, 0, 1), 0.0040), z + 0.0400, 0.0240, 0.0012)
    go, gi = L.guard2d(); guard = S.D(S.prism(go, 'yz', -0.0056, 0.0056, r=0.0017), S.prism(gi, 'yz', -0.02, 0.02))
    f = S.SU(0.0025, up, low); f = S.SU(0.0040, f, near(well, (-0.02, 0.09, -0.066), (0.02, 0.176, -0.014), 0.008)); f = S.SU(0.0030, f, near(guard, (-0.007, 0.04, -0.073), (0.007, 0.10, -0.04), 0.008))
    f = S.SU(0.0010, f, rail(-0.0080, 0.1945))
    cuts = [cbox(-0.0126, 0.0126, -0.0030, 0.1860, -0.0125, 0.0135, 0.0012), cbox(-0.0134, 0.0134, 0.0990, 0.1670, -0.0800, -0.0060, 0.0020),
            cut([(0.0660, -0.0085), (0.1390, -0.0085), (0.1450, -0.0020), (0.1450, 0.0125), (0.0660, 0.0125)], [0.003, 0.003, 0.003, 0.003, 0.003], 0.0080, 0.03),             # ejection port
            cbox(-0.0040, 0.0040, 0.0555, 0.0835, -0.0600, -0.0300, 0.0006), near(S.cyl((0, 0.17, 0), (0, 0.21, 0), 0.0118), (-0.012, 0.17, -0.012), (0.012, 0.21, 0.012))]
    for sx in (-1, 1):
        a = side(sx, 0.0159, 0.05); b = side(sx, 0.0133, 0.05); w = side(sx, 0.0161, 0.05)
        for k in range(3): cuts.append(cut([(0.1060 + 0.0190 * k, -0.0560), (0.1160 + 0.0190 * k, -0.0560), (0.1220 + 0.0190 * k, -0.0260), (0.1120 + 0.0190 * k, -0.0260)], 0.0024, *w, 0, 5))          # slanted magazine-well flutes
        cuts.append(cut([(0.0060, -0.0060), (0.0560, -0.0060), (0.0500, 0.0060), (0.0060, 0.0060)], 0.0022, *a, 0, 5))
        cuts.append(cut([(0.1560, -0.0060), (0.1860, -0.0060), (0.1860, 0.0070), (0.1560, 0.0070)], 0.0022, *a, 0, 5))
        cuts.append(cut([(0.0060, -0.0385), (0.0220, -0.0385), (0.0300, -0.0215), (0.0060, -0.0215)], 0.0025, *b, 0, 5))
        if sx < 0: cuts.append(cut([(0.0700, -0.0060), (0.1430, -0.0060), (0.1370, 0.0060), (0.0700, 0.0060)], 0.0022, *a, 0, 5))
    cuts.append(near(lambda x, y, z: np.maximum(np.abs(z + 0.0152) - 0.00035, 0.0138 - np.abs(x)), (-0.02, -0.02, -0.017), (0.02, 0.2, -0.013)))                   # upper / lower joint
    return S.SD(0.0006, f, *cuts)


def build_carrier():                                                                                       # carrier + hooked handle; travels 0.062 back inside the port
    f = S.SU(0.0016, S.boxr(-0.0116, 0.0120, 0.0560, 0.1500, -0.0100, 0.0120, r=0.0026), S.cyl((0, 0.1480, 0), (0, 0.1660, 0), 0.0092, r=0.0010))
    stem = S.boxr(0.0100, 0.0300, 0.1285, 0.1375, -0.0030, 0.0034, r=0.0018)
    knob = S.prism(S.fillet([(0.0260, 0.1400), (0.0262, 0.1270), (0.0350, 0.1160), (0.0400, 0.1190), (0.0380, 0.1330), (0.0330, 0.1400)], [0.002, 0.003, 0.003, 0.003, 0.004, 0.003], 6), 'xy', -0.0062, 0.0066, r=0.0026)
    f = S.SU(0.0018, f, stem, knob)
    cuts = [S.boxr(0.0110, 0.03, 0.0700, 0.1180, 0.0050, 0.0078, r=0.0007), S.boxr(0.0112, 0.03, 0.0760, 0.1120, -0.0060, -0.0020, r=0.0009)] + [S.xform(S.boxr(0.0350, 0.05, 0.1190 + 0.0034 * k, 0.1203 + 0.0034 * k, -0.02, 0.02), np.eye(4)) for k in range(5)]
    cuts[2:] = [S.D(c, S.boxr(0.0, 0.0364, 0.1, 0.15, -0.0056, 0.0060)) for c in cuts[2:]]
    return S.SD(0.0004, f, *cuts)


def build_portsteel():                                                                                     # deflector + port lip, bolt release, selector, pins
    d = yz([(0.0480, -0.0075), (0.0650, -0.0075), (0.0650, 0.0110), (0.0580, 0.0110)], [0.002, 0.001, 0.001, 0.003], 0.0150, 0.0245, 0.0010)
    fs = [S.I(d, lambda x, y, z: (x - 0.0170 - np.clip((y - 0.0480) / 0.015, 0, 1) * 0.0072) * 0.9)]
    fs.append(S.SD(0.0003, yz([(0.1040, -0.0370), (0.1140, -0.0370), (0.1140, -0.0200), (0.1060, -0.0180), (0.1030, -0.0230)], 0.0018, -0.0212, -0.0160, 0.0008), *[S.boxr(-0.05, -0.0205, 0.10, 0.12, -0.0350 + 0.0030 * k, -0.0338 + 0.0030 * k) for k in range(4)]))
    for sx in (-1, 1):
        fs.append(S.cyl((sx * 0.0130, 0.0340, -0.0270), (sx * 0.0168, 0.0340, -0.0270), 0.0056, r=0.0006)); fs.append(yz([(0.0300, -0.0290), (0.0300, -0.0250), (0.0560, -0.0220), (0.0580, -0.0250), (0.0540, -0.0278)], 0.0014, *side(sx, 0.0152, 0.0186), 0.0007))
        for y, z, r in ((0.0020, -0.0225, 0.0036), (0.1840, -0.0225, 0.0036), (0.0500, -0.0262, 0.0022), (0.0680, -0.0330, 0.0022)): fs.append(S.D(S.cyl((sx * 0.0130, y, z), (sx * 0.0152, y, z), r, r=0.0005), S.cyl((sx * 0.0146, y, z), (sx * 0.03, y, z), r * 0.4)))
    rel = yz([(0.0880, -0.0440), (0.0940, -0.0440), (0.0930, -0.0620), (0.0895, -0.0680), (0.0865, -0.0670), (0.0885, -0.0600)], 0.0012, -0.0085, 0.0085, 0.0008)
    return S.U(*fs, rel)


# ---------------------------------------------------------------- handguard
def hslot(phi, y0, y1, w=0.0044, d=0.05):                                                                  # long slot with slanted ends, cut radially at angle phi
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    P = S.fillet([(y0, -w), (y1 - 0.006, -w), (y1, w), (y0 + 0.006, w)], 0.0024, 5)
    def f(x, y, z):
        u = x * c + z * s; v = -x * s + z * c; return np.maximum(S.poly2d(y, v, P), 0.0120 - u)
    return f


def build_handguard():
    tube = S.cyl((0, HG_Y0, 0), (0, HG_Y1, 0), HR, r=0.0012); fl = S.boxr(-0.0100, 0.0100, HG_Y0, HG_Y1, 0.0150, 0.0264, r=0.0020)
    col = S.cyl((0, HG_Y0, 0), (0, HG_Y0 + 0.0240, 0), HR + 0.0022, r=0.0014); cap = S.cyl((0, HG_Y1 - 0.0100, 0), (0, HG_Y1, 0), HR + 0.0010, r=0.0010)
    f = S.SU(0.0030, tube, fl); f = S.SU(0.0014, f, col, cap); f = S.SU(0.0010, f, rail(HG_Y0 + 0.0005, HG_Y1 - 0.0004))
    cuts = [S.cyl((0, 0.18, 0), (0, 0.55, 0), 0.0174)]
    for phi in (8, 172): cuts += [hslot(phi, 0.2300 + 0.0720 * k, 0.2920 + 0.0720 * k) for k in range(4)]
    for phi in (50, 130): cuts += [hslot(phi, 0.2480 + 0.0720 * k, 0.2860 + 0.0720 * k, 0.0032) for k in range(4)]
    cuts += [hslot(-90, 0.4860, 0.5160, 0.0036), hslot(-38, 0.4760, 0.5180, 0.0036), hslot(218, 0.4760, 0.5180, 0.0036)]
    for sx in (-1, 1):
        for y in (0.2030, 0.2130): cuts.append(S.cyl((sx * 0.0190, y, -0.0080), (sx * 0.03, y, -0.0080), 0.0021))
    return S.SD(0.0005, f, *cuts)


def shell_r(y): return HR + 0.0026 + 0.0014 * np.sin(np.clip((y - 0.2260) / 0.2360, 0, 1) * math.pi)


def build_hgshell():                                                                                       # red-brown lower shell clipped round the tube
    def f(x, y, z):
        r = np.hypot(x, z); d = np.maximum(np.maximum(r - shell_r(y), HR - 0.0002 - r), (z + 0.0052) * 0.95 + np.abs(x) * 0.02)
        return np.maximum(d, np.abs(y - 0.3440) - 0.1180 + np.clip(-z - 0.004, 0, 1) * 0.35)
    cuts = []
    for k in range(9): yc = 0.2720 + 0.0180 * k; cuts.append(near(lambda x, y, z, yc=yc: np.maximum(np.abs(y - yc - 0.35 * np.abs(z + 0.012)) - 0.0018, shell_r(y) - 0.0011 - np.hypot(x, z)), (-0.03, yc - 0.004, -0.03), (0.03, yc + 0.010, 0.0)))
    for sx in (-1, 1):
        for y in (0.2380, 0.4500): cuts.append(near(S.cyl((sx * 0.0215, y, -0.0110), (sx * 0.04, y, -0.0110), 0.0032), (-0.04, y - 0.004, -0.015), (0.04, y + 0.004, -0.007)))
    return S.SD(0.0008, f, *cuts)


def shell_attr(V):
    x, y, z = V.T; return {'stip': (np.clip((0.0085 + z) / -0.0012, 0, 1) * np.clip((0.4400 - y) / 0.001, 0, 1) * np.clip((y - 0.2560) / 0.001, 0, 1) * (np.hypot(x, z) > HR + 0.0008)).astype(np.float32)}


# ---------------------------------------------------------------- barrel, brake, bipod
def build_barrel():
    b = S.revolve([(0.0, 0.1600), (0.0116, 0.1600), (0.0116, 0.2900), (0.0098, 0.3100), (0.0096, 0.5400), (0.0086, 0.5700), (0.0084, 0.7500), (0.0, 0.7500)], (0, 0, 0), 'y')
    fl = [near(S.xform(S.cyl((0.0094, 0.5820, 0), (0.0094, 0.7150, 0), 0.0021, r=0.0018), S.rot_y(60 * k)), (-0.013, 0.578, -0.013), (0.013, 0.72, 0.013)) for k in range(6)]
    return S.SD(0.0004, b, *fl, S.cyl((0, 0.05, 0), (0, 0.8, 0), 0.0039))


def build_brake():
    P = S.fillet([(-0.0150, -0.0070), (-0.0110, -0.0112), (0.0110, -0.0112), (0.0150, -0.0070), (0.0150, 0.0060), (0.0085, 0.0118), (-0.0085, 0.0118), (-0.0150, 0.0060)], 0.0018, 5)
    b = S.prism(P, 'xz', 0.7560, 0.8150, r=0.0012); nut = lambda x, y, z: S.extrude(ML.hex2d(x, z, 0.0108), y - 0.7490, 0.0070, 0.0010)
    neck = S.cyl((0, 0.7450, 0), (0, 0.7700, 0), 0.0100)
    f = S.SU(0.0012, S.U(nut, neck), b); cuts = [S.cyl((0, 0.74, 0), (0, 0.83, 0), 0.0050), S.revolve([(0, 0.8080), (0.0050, 0.8080), (0.0078, 0.8160), (0, 0.8160)], (0, 0, 0), 'y')]
    for k in range(3):
        y = 0.7640 + 0.0155 * k; cuts.append(yz([(y + 0.0040, -0.0078), (y + 0.0125, -0.0078), (y + 0.0085, 0.0078), (y, 0.0078)], 0.0016, -0.05, 0.05, 0, 5))                         # three through ports, raked back
    for k in range(4): cuts.append(S.cyl((0, 0.7690 + 0.0110 * k, 0.0), (0, 0.7690 + 0.0110 * k, 0.03), 0.0015))
    return S.SD(0.0004, f, *cuts)


BY = 0.5080


def build_bipod():
    cl = S.D(S.cyl((0, BY - 0.0100, 0), (0, BY + 0.0120, 0), HR + 0.0040, r=0.0014), S.cyl((0, BY - 0.02, 0), (0, BY + 0.03, 0), HR + 0.0009)); cl = S.I(cl, lambda x, y, z: z + 0.0060)
    yoke = S.boxr(-0.0150, 0.0150, BY - 0.0090, BY + 0.0110, -0.0330, -0.0225, r=0.0022); f = S.SU(0.0025, cl, yoke); legs = []
    for sx in (-1, 1):
        a = np.array([sx * 0.0108, BY, -0.0300]); b = np.array([sx * 0.0108, BY + 0.1750, -0.0235])
        legs += [S.SU(0.001, S.cyl(a, b, 0.0046, r=0.0010), S.cyl(a - [0, 0.0060, 0], a + [0, 0.0080, 0], 0.0062, r=0.0010)), S.cyl(b - [0, 0.0550, -0.002], b + [0, 0.0120, 0], 0.0058, r=0.0010)]
    f = S.U(f, *legs); cuts = [S.cyl((-0.03, BY, -0.0300), (0.03, BY, -0.0300), 0.0018)]
    for sx in (-1, 1):
        for k in range(5): y = BY + 0.0350 + 0.0140 * k; cuts.append(S.cyl((sx * 0.0108, y, -0.05), (sx * 0.0108, y, 0.0), 0.0014))
    return S.SD(0.0004, f, *cuts)


def build_feet():
    return S.U(*[S.D(S.cyl((sx * 0.0108, BY + 0.1860, -0.0231), (sx * 0.0108, BY + 0.2020, -0.0225), 0.0068, r=0.0026), *[S.boxr(-0.03, 0.03, BY + 0.1900 + 0.004 * k, BY + 0.1912 + 0.004 * k, -0.0320, -0.0286) for k in range(3)]) for sx in (-1, 1)])


# ---------------------------------------------------------------- stock
STK_O = S.fillet([(-0.0125, 0.0130), (-0.2620, 0.0130), (-0.2620, -0.1100), (-0.2340, -0.1100), (-0.1620, -0.0640), (-0.0500, -0.0420), (-0.0125, -0.0360)], [0.002, 0.004, 0.004, 0.010, 0.05, 0.04, 0.002], 10)
STK_I = S.fillet([(-0.0520, -0.0085), (-0.2160, -0.0085), (-0.2280, -0.0200), (-0.2280, -0.0790), (-0.1660, -0.0420), (-0.0640, -0.0235)], [0.008, 0.006, 0.008, 0.010, 0.04, 0.008], 8)


def stk_w(y): return np.interp(y, [-0.2620, -0.2100, -0.0600, -0.0125], [0.0168, 0.0142, 0.0138, 0.0150])


def build_stock():
    f = lambda x, y, z: np.maximum(S.extrude(S.poly2d(y, z, STK_O), x, stk_w(y), 0.0052), -S.poly2d(y, z, STK_I) * 1.0 - 0.0)
    inner = lambda x, y, z: S.poly2d(y, z, STK_I)
    f = S.SD(0.0030, lambda x, y, z: S.extrude(S.poly2d(y, z, STK_O), x, stk_w(y), 0.0052), inner)
    lug = yz([(-0.0140, 0.0100), (0.0, 0.0100), (0.0, -0.0330), (-0.0140, -0.0330)], 0.002, -0.0120, 0.0120, 0.001); f = S.SU(0.002, f, lug)
    cuts = []
    for sx in (-1, 1):
        cuts.append(cut([(-0.0320, -0.0010), (-0.2060, -0.0010), (-0.2140, 0.0070), (-0.0320, 0.0070)], 0.0028, *side(sx, 0.0126, 0.05), 0, 5))                                      # channel along the top beam
        cuts.append(cut([(-0.0700, -0.0350), (-0.1600, -0.0540), (-0.2100, -0.0840), (-0.2060, -0.0880), (-0.1580, -0.0592), (-0.0690, -0.0398)], 0.0014, *side(sx, 0.0128, 0.05), 0, 5))
        cuts.append(near(S.cyl((sx * 0.0125, -0.2420, -0.0200), (sx * 0.05, -0.2420, -0.0200), 0.0052), (-0.05, -0.25, -0.03), (0.05, -0.235, -0.01)))
        for k in range(3): cuts.append(cut([(-0.2560, -0.0480 - 0.0130 * k), (-0.2360, -0.0480 - 0.0130 * k), (-0.2390, -0.0550 - 0.0130 * k), (-0.2560, -0.0550 - 0.0130 * k)], 0.0016, *side(sx, 0.0145, 0.05), 0, 5))
    for y in (-0.1000, -0.1800): cuts.append(near(S.cyl((0, y, 0.0), (0, y, 0.03), 0.0040), (-0.005, y - 0.005, 0), (0.005, y + 0.005, 0.03)))
    return S.SD(0.0008, f, *cuts)


def build_cheek():
    P = S.fillet([(-0.2140, 0.0190), (-0.0720, 0.0190), (-0.0680, 0.0250), (-0.0820, 0.0355), (-0.1980, 0.0375), (-0.2160, 0.0320)], [0.003, 0.003, 0.004, 0.008, 0.008, 0.005], 8)
    f = lambda x, y, z: np.maximum(S.extrude(S.poly2d(y, z, P), x, 0.0168, 0.0060), np.hypot(x, z - 0.0190) - 0.0205)
    cuts = [near(lambda x, y, z, yc=yc: np.maximum(np.abs(y - yc) - 0.0009, -(f(x, y, z) + 0.0009)), (-0.03, yc - 0.002, 0.018), (0.03, yc + 0.002, 0.04)) for yc in np.arange(-0.2000, -0.0850, 0.0125)]
    return S.SD(0.0006, f, *cuts)


def build_stockhw():                                                                                       # cheek posts + clamp knob, sling cups, butt carrier plate
    posts = [S.cyl((0, y, 0.0040), (0, y, 0.0220), 0.0038, r=0.0004) for y in (-0.1000, -0.1800)]
    knob = ML.knurl_sdf((0.0130, -0.1400, 0.0030), (0.0215, -0.1400, 0.0030), 0.0074, 18, 0.0006, r=0.0010)
    cups = [S.D(S.cyl((sx * 0.0120, -0.2420, -0.0200), (sx * 0.0172, -0.2420, -0.0200), 0.0051, r=0.0004), S.cyl((sx * 0.0128, -0.2420, -0.0200), (sx * 0.05, -0.2420, -0.0200), 0.0036)) for sx in (-1, 1)]
    plate = S.extrude; pl = lambda x, y, z: S.extrude(S.rrect2d(x, z, 0.0, -0.0485, 0.0172, 0.0640, 0.0080), y + 0.2650, 0.0030, 0.0008)
    return S.U(*posts, knob, *cups, pl)


def build_pad():
    f = lambda x, y, z: S.extrude(S.rrect2d(x, z, 0.0, -0.0485, 0.0205, 0.0680, 0.0120), y + 0.2790 - 0.10 * (z + 0.0485) ** 2 * 10, 0.0112, 0.0040)
    return S.SD(0.0006, f, *[S.boxr(-0.0150, 0.0150, -0.32, -0.2872, z - 0.0013, z + 0.0013, r=0.0005) for z in np.arange(0.0060, -0.1060, -0.0074)])


# ---------------------------------------------------------------- magazine
CA, SA = math.cos(MANG), math.sin(MANG)


def muv(y, z): dy, dz = y - MYC, z - MZ0; return dy * SA - dz * CA, dy * CA + dz * SA                        # s down the magazine, u forward


def build_mag():
    def body(x, y, z): s, u = muv(y, z); return S.extrude(S.rrect2d(x, u, 0.0, 0.0, MHX, MHY, 0.0030), s - MS / 2, MS / 2, 0.0006)
    def ribs(x, y, z):                                                                                     # pressed ribs: two rails, a cross-braced field between, spine
        s, u = muv(y, z); ax = np.abs(x); d = 1e3
        for uc in (-0.0235, 0.0235): d = np.minimum(d, S.extrude(S.rrect2d(ax, u, MHX - 0.0004, uc, 0.0015, 0.0030, 0.0012), s - 0.0790, 0.0380, 0.0020))
        for a, b in (((0.0460, -0.0180), (0.0800, 0.0180)), ((0.0460, 0.0180), (0.0800, -0.0180)), ((0.0800, -0.0180), (0.1130, 0.0180)), ((0.0800, 0.0180), (0.1130, -0.0180))):
            L_ = math.hypot(b[0] - a[0], b[1] - a[1]); tx, ty = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_; t = np.clip((s - a[0]) * tx + (u - a[1]) * ty, 0, L_)
            d = np.minimum(d, np.maximum(np.hypot(s - a[0] - t * tx, u - a[1] - t * ty) - 0.0021, ax - MHX - 0.0009))
        d = np.maximum(d, MHX - 0.003 - ax)
        d = np.minimum(d, S.extrude(S.rrect2d(x, u, 0.0, MHY - 0.0004, 0.0046, 0.0016, 0.0012), s - 0.0740, 0.0440, 0.0030))                                             # raised spine down the front face
        return np.minimum(d, S.extrude(S.rrect2d(x, u, 0.0, -MHY + 0.0004, 0.0038, 0.0014, 0.0011), s - 0.0740, 0.0440, 0.0030))
    def lines(x, y, z): s, u = muv(y, z); return np.maximum(np.minimum(np.abs(s - 0.0300), np.abs(s - 0.0340)) - 0.0006, np.minimum(MHY - 0.0006 - u, MHX - 0.0005 - np.abs(x)))                  # stamped double line under the mouth
    def lips(x, y, z):                                                                                     # feed lips curling over the top round
        s, u = muv(y, z); ax = np.abs(x); return np.minimum(S.extrude(S.rrect2d(ax, u, 0.0098, -0.0040, 0.0030, 0.0250, 0.0012), s + 0.0016, 0.0024, 0.0010), S.extrude(S.rrect2d(x, u, 0.0, -MHY + 0.0010, 0.0100, 0.0012, 0.0008), s + 0.0010, 0.0030, 0.0008))
    def base(x, y, z): s, u = muv(y, z); return S.extrude(S.rrect2d(x, u, 0.0, 0.0022, MHX + 0.0026, MHY + 0.0048, 0.0055), s - MS - 0.0020, 0.0070, 0.0022)
    f = S.SU(0.0012, body, ribs)
    def cav(x, y, z): s, u = muv(y, z); return S.extrude(S.rrect2d(x, u, 0.0, 0.0, MHX - 0.0014, MHY - 0.0016, 0.002), s, 0.0110)
    def holes(x, y, z): s, u = muv(y, z); q = np.clip(np.round((s - 0.0520) / 0.0170), 0, 3); return np.maximum(np.hypot(s - 0.0520 - q * 0.0170, u + 0.0235) - 0.0019, 0.0110 - np.abs(x))
    return S.SU(0.0008, S.SD(0.0004, S.SD(0.0004, f, cav), holes, lines), lips)


def build_magbase():
    def base(x, y, z): s, u = muv(y, z); return S.extrude(S.rrect2d(x, u, 0.0, 0.0022, MHX + 0.0028, MHY + 0.0050, 0.0055), s - MS - 0.0020, 0.0072, 0.0022)
    def gr(x, y, z): s, u = muv(y, z); return np.maximum(np.abs(np.abs(s - MS - 0.0020) - 0.0022) - 0.0006, -(base(x, y, z) + 0.0008))
    return S.SD(0.0005, base, gr)


CASE = [(0.0, 0.0), (0.0054, 0.0), (0.0059, 0.0006), (0.0059, 0.0013), (0.0050, 0.0016), (0.0050, 0.0024), (0.0059, 0.0031), (0.0056, 0.0390), (0.0043, 0.0420), (0.0043, 0.0490)]
BUL = [(0.0040, 0.0480), (0.0040, 0.0515), (0.0032, 0.0565), (0.0014, 0.0602), (0.0, 0.0606)]


def rounds(prof, n):
    def b(bm):
        for x, s in ((0.0, 0.0030), (0.0042, 0.0118), (-0.0042, 0.0205)):
            ML.lathe(bm, prof, n, M=Matrix.Translation((x, MYC + s * SA, MZ0 - s * CA)) @ Matrix.Rotation(MANG, 4, 'X') @ Matrix.Translation((0, -0.0296, 0)), cap0=False, cap1=False)
    return b


# ---------------------------------------------------------------- scope
TY = 0.0700; RNG = (0.0360, 0.1080); RNW = 0.0066


def build_scope():
    prof = [(0.0, -0.0560), (0.0202, -0.0560), (0.0212, -0.0545), (0.0212, -0.0260), (0.0200, -0.0210), (0.0188, -0.0170), (0.0188, 0.0040), (0.0156, 0.0090), (0.0150, 0.0100), (0.0150, 0.1280), (0.0215, 0.1480), (0.0222, 0.1520), (0.0222, 0.1960), (0.0212, 0.1980), (0.0, 0.1980)]
    tube = S.revolve(prof, (0, 0, SZ), 'y'); sad = S.box((0, TY, SZ), (0.0166, 0.0150, 0.0166), r=0.0058)
    f = S.SU(0.0030, tube, sad); f = S.SU(0.0022, f, S.cyl((0, TY, SZ), (0, TY, SZ + 0.0206), 0.0108, r=0.0008), S.cyl((0, TY, SZ), (0.0206, TY, SZ), 0.0108, r=0.0008), S.cyl((0, TY, SZ), (-0.0196, TY, SZ), 0.0100, r=0.0008))
    cuts = [S.cyl((0, -0.07, SZ), (0, 0.21, SZ), 0.0138), S.cyl((0, -0.07, SZ), (0, -0.0440, SZ), 0.0184), S.cyl((0, 0.1560, SZ), (0, 0.21, SZ), 0.0200),
            S.revolve([(0, -0.0450), (0.0184, -0.0450), (0.0138, -0.0100), (0, -0.0100)], (0, 0, SZ), 'y'), S.revolve([(0, 0.1200), (0.0138, 0.1240), (0.0200, 0.1570), (0, 0.1570)], (0, 0, SZ), 'y')]
    for k in range(20): cuts.append(near(S.xform(S.boxr(-0.0009, 0.0009, -0.0150, 0.0020, SZ + 0.0181, SZ + 0.03), S.rot_y(18 * k, about=(0, 0, SZ))), (-0.022, -0.016, SZ - 0.022), (0.022, 0.003, SZ + 0.022)))
    for y in (-0.0500, -0.0450, -0.0400, 0.1880, 0.1920): cuts.append(near(S.D(S.cyl((0, y, SZ), (0, y + 0.0013, SZ), 0.03), S.cyl((0, -0.1, SZ), (0, 0.21, SZ), 0.0205 if y < 0 else 0.0216)), (-0.03, y, SZ - 0.03), (0.03, y + 0.002, SZ + 0.03)))
    return S.SD(0.0005, f, *cuts)


def build_caps():
    f = S.U(ML.knurl_sdf((0, TY, SZ + 0.0198), (0, TY, SZ + 0.0310), 0.0122, 34, 0.0006, r=0.0009), ML.knurl_sdf((0.0198, TY, SZ), (0.0282, TY, SZ), 0.0112, 30, 0.0006, r=0.0009), ML.knurl_sdf((-0.0190, TY, SZ), (-0.0250, TY, SZ), 0.0108, 28, 0.0006, r=0.0009))
    lever = S.xform(S.boxr(-0.0022, 0.0022, -0.0100, -0.0030, SZ + 0.0170, SZ + 0.0290, r=0.0010), S.rot_y(-62, about=(0, 0, SZ)))
    return S.SD(0.0003, S.U(f, lever), S.D(S.cyl((0, TY, SZ + 0.0252), (0, TY, SZ + 0.0260), 0.03), S.cyl((0, TY, SZ), (0, TY, SZ + 0.05), 0.0114)), S.boxr(-0.0006, 0.0006, TY - 0.008, TY + 0.008, SZ + 0.0304, SZ + 0.04), S.cyl((-0.0246, TY, SZ), (-0.03, TY, SZ), 0.0062))


def build_mount():                                                                                         # clamp sits forward, rings reach back over the receiver
    base = S.boxr(-0.0128, 0.0128, 0.0560, 0.1420, 0.0262, 0.0350, r=0.0012); jaws = S.U(S.boxr(-0.0128, -0.0094, 0.0560, 0.1420, 0.0244, 0.0300, r=0.0008), S.boxr(0.0094, 0.0128, 0.0580, 0.1400, 0.0244, 0.0300, r=0.0008))
    arm = yz([(0.0260, 0.0420), (0.0300, 0.0360), (0.0600, 0.0320), (0.1300, 0.0320), (0.1200, 0.0400), (0.0900, 0.0400), (0.0600, 0.0430), (0.0480, 0.0480), (0.0260, 0.0500)], [0.002, 0.004, 0.01, 0.001, 0.006, 0.01, 0.01, 0.006, 0.002], -0.0092, 0.0092, 0.0016)
    f = S.SU(0.0030, S.SU(0.0014, base, jaws), arm, *[S.boxr(-0.0092, 0.0092, y - RNW, y + RNW, 0.0330, SZ - 0.0100, r=0.0020) for y in RNG])
    f = S.SU(0.0022, f, *[S.cyl((0, y - RNW, SZ), (0, y + RNW, SZ), 0.0190, r=0.0010) for y in RNG]); f = S.SU(0.0014, f, *[S.boxr(*side(sx, 0.0145, 0.0222), y - RNW, y + RNW, SZ - 0.0042, SZ + 0.0042, r=0.0011) for y in RNG for sx in (-1, 1)])
    pad = S.xform(S.boxr(-0.0095, 0.0095, RNG[1] - RNW, RNG[1] + 0.0230, SZ + 0.0160, SZ + 0.0236, r=0.0014), S.rot_y(48, about=(0, 0, SZ))); f = S.SU(0.0020, f, pad)
    cuts = PO.rail_clear(0.0560, 0.1420) + [S.cyl((0, -0.02, SZ), (0, 0.16, SZ), 0.0152)]
    for y in RNG:
        cuts.append(cbox(-0.0300, 0.0300, y - 0.0100, y + 0.0100, SZ - 0.0002, SZ + 0.0002))
        for sx in (-1, 1): cuts.append(near(S.cyl((sx * 0.0186, y, SZ + 0.0010), (sx * 0.0186, y, SZ + 0.02), 0.0022), (-0.022, y - 0.003, SZ), (0.022, y + 0.003, SZ + 0.01)))
    for sx in (-1, 1): cuts.append(cut([(0.0660, 0.0275), (0.0900, 0.0275), (0.0900, 0.0335), (0.0660, 0.0335)], 0.0022, *side(sx, 0.0118, 0.03))); cuts.append(cut([(0.1080, 0.0275), (0.1320, 0.0275), (0.1320, 0.0335), (0.1080, 0.0335)], 0.0022, *side(sx, 0.0118, 0.03)))
    return S.SD(0.0005, f, *cuts)


def build_mounthw():
    fs = []
    for y in RNG:
        for sx in (-1, 1): p = np.array((sx * 0.0186, y, SZ + 0.0036)); fs.append(S.D(S.cyl(p - [0, 0, 0.0036], p, 0.0021, r=0.0003), ML.hex_socket(p, (0, 0, 1), 0.0009, 0.0015)))
    for y in (0.0620, 0.0990, 0.1360): fs += [ML.hex_prism((-0.0128, y, 0.0300), (-1, 0, 0), 0.0032, 0.0026, rr=0.0004), ML.hex_prism((0.0128, y, 0.0300), (1, 0, 0), 0.0042, 0.0046, rr=0.0006)]
    return S.U(*fs)


RF = S.rot_y(48, about=(0, 0, SZ)); RFY = 0.1160


def build_reflex():                                                                                        # small reflex sight on the canted pad (built upright, then rotated)
    z0 = SZ + 0.0236; b = S.boxr(-0.0118, 0.0118, RFY - 0.0140, RFY + 0.0150, z0, z0 + 0.0072, r=0.0018)
    hood = S.D(yz([(RFY + 0.0020, z0 + 0.004), (RFY + 0.0150, z0 + 0.004), (RFY + 0.0150, z0 + 0.0240), (RFY + 0.0070, z0 + 0.0240)], [0.001, 0.001, 0.003, 0.004], -0.0118, 0.0118, 0.0022), S.boxr(-0.0094, 0.0094, RFY - 0.03, RFY + 0.03, z0 + 0.0072, z0 + 0.0212, r=0.0024))
    f = S.SU(0.0014, b, hood); cuts = [S.cyl((sx * 0.0084, RFY - 0.0090, z0 + 0.0060), (sx * 0.0084, RFY - 0.0090, z0 + 0.01), 0.0016) for sx in (-1, 1)] + [S.boxr(-0.0040, 0.0040, RFY - 0.0120, RFY - 0.0040, z0 + 0.0066, z0 + 0.01, r=0.0006)]
    return S.xform(S.SD(0.0004, f, *cuts), RF)


def rot_pt(x, y, z): a = math.radians(48); dz = z - SZ; return (x * math.cos(a) + dz * math.sin(a), y, SZ - x * math.sin(a) + dz * math.cos(a))


def reflex_glass(bm):
    z0 = SZ + 0.0236
    for d in (0.0095, 0.0107): bm.faces.new([bm.verts.new(rot_pt(x, RFY + d, z)) for x, z in ((-0.0094, z0 + 0.0072), (0.0094, z0 + 0.0072), (0.0094, z0 + 0.0212), (-0.0094, z0 + 0.0212))])


def lens(y, r, t):
    def b(bm): ML.lathe(bm, [(0.0002, y - t / 2 - 0.0007), (r * 0.55, y - t / 2 - 0.0005), (r, y - t / 2), (r, y + t / 2), (r * 0.55, y + t / 2 + 0.0005), (0.0002, y + t / 2 + 0.0007)], 56, axis_pt=(0, 0, SZ))
    return b


RY = 0.1450


def reticle(bm):                                                                                           # open cross; three shrinking hold-over roofs under the centre dot
    def seg(a, b, w=0.00012):
        a, b = np.array(a), np.array(b); d = b - a; n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w
        bm.faces.new([bm.verts.new((p[0], RY, SZ + p[1])) for p in (a + n, b + n, b - n, a - n)])
    r = 0.00026; bm.faces.new([bm.verts.new((r * math.cos(2 * math.pi * k / 10), RY, SZ + r * math.sin(2 * math.pi * k / 10))) for k in range(10)])
    for s in (-1, 1): seg((s * 0.0022, 0), (s * 0.0100, 0)); seg((s * 0.0072, 0), (s * 0.0100, 0), 0.00034)
    seg((0, 0.0060), (0, 0.0100), 0.00034)
    for k, (z, w) in enumerate(((-0.0018, 0.0011), (-0.0034, 0.0008), (-0.0050, 0.0006))): seg((-w, z - w * 0.6), (0, z)); seg((w, z - w * 0.6), (0, z))
    seg((0, -0.0070), (0, -0.0100), 0.00034)


def screws(bm):
    for sx in (-1, 1):
        for y, z, x in ((0.2380, -0.0110, 0.0216), (0.4500, -0.0110, 0.0216)):
            M = Matrix.Translation((sx * (x - 0.0002), y, z)) @ Matrix.Rotation(-sx * math.pi / 2, 4, 'Z'); ML.lathe(bm, [(0.0029, -0.0004), (0.0029, 0.0008), (0.0023, 0.0013), (0.0013, 0.0013), (0.0011, 0.0004), (0.0, 0.0004)], 18, M=M, cap0=False, cap1=False)


PARTS = {
    'G_Receiver': dict(f=build_receiver, mat='anod', bmin=(-0.0200, -0.0140, -0.0740), bmax=(0.0200, 0.1965, 0.0310), h=0.00030, tris=360000),
    'G_Carrier': dict(f=build_carrier, mat='boltst', bmin=(-0.0125, 0.0550, -0.0110), bmax=(0.0415, 0.1670, 0.0130), h=0.00022, tris=70000, bolt=True),
    'G_PortSteel': dict(f=build_portsteel, mat='portst', bmin=(-0.0220, -0.0030, -0.0690), bmax=(0.0250, 0.1890, 0.0120), h=0.00024, tris=80000),
    'G_Trigger': SM.PARTS['G_Trigger'],
    'G_Grip': dict(PG.PARTS['G_Grip'], mat='poly', tris=160000),
    'G_Handguard': dict(f=build_handguard, mat='anodHG', bmin=(-0.0235, HG_Y0 - 0.0010, -0.0235), bmax=(0.0235, HG_Y1 + 0.0010, 0.0310), h=0.00032, tris=340000),
    'G_HGShell': dict(f=build_hgshell, mat='accent', bmin=(-0.0255, 0.2240, -0.0255), bmax=(0.0255, 0.4640, -0.0030), h=0.00030, tris=130000, attr=shell_attr),
    'G_Barrel': dict(f=build_barrel, mat='stainless', bmin=(-0.0125, 0.1580, -0.0125), bmax=(0.0125, 0.7520, 0.0125), h=0.00034, tris=130000),
    'G_Brake': dict(f=build_brake, mat='steelP', bmin=(-0.0160, 0.7410, -0.0130), bmax=(0.0160, 0.8160, 0.0130), h=0.00020, tris=80000),
    'G_Bipod': dict(f=build_bipod, mat='anodHG', bmin=(-0.0260, BY - 0.0110, -0.0370), bmax=(0.0260, BY + 0.1900, -0.0050), h=0.00026, tris=90000),
    'G_BipodFeet': dict(f=build_feet, mat='rubber', bmin=(-0.0185, BY + 0.1840, -0.0310), bmax=(0.0185, BY + 0.2040, -0.0150), h=0.00020, tris=20000),
    'G_Stock': dict(f=build_stock, mat='accent', bmin=(-0.0180, -0.2640, -0.1120), bmax=(0.0180, 0.0010, 0.0145), h=0.00032, tris=260000),
    'G_Cheek': dict(f=build_cheek, mat='poly', bmin=(-0.0180, -0.2180, 0.0175), bmax=(0.0180, -0.0665, 0.0390), h=0.00028, tris=70000),
    'G_StockHW': dict(f=build_stockhw, mat='steelBlk', bmin=(-0.0180, -0.2690, -0.1135), bmax=(0.0225, -0.0950, 0.0230), h=0.00028, tris=60000),
    'G_ButtPad': dict(f=build_pad, mat='rubber', bmin=(-0.0215, -0.2920, -0.1180), bmax=(0.0215, -0.2640, 0.0210), h=0.00030, tris=70000),
    'G_Magazine': dict(f=build_mag, mat='magsteel', bmin=(-0.0155, 0.0870, -0.1470), bmax=(0.0155, 0.1820, -0.0080), h=0.00026, tris=170000, mag=True),
    'G_MagBase': dict(f=build_magbase, mat='poly', bmin=(-0.0165, 0.0960, -0.1580), bmax=(0.0165, 0.1920, -0.1260), h=0.00026, tris=40000, mag=True),
    'G_MagCases': dict(mesh=rounds(CASE, 20), mat='brass', sharp=40, mag=True),
    'G_MagBullets': dict(mesh=rounds(BUL, 16), mat='copper', sharp=60, mag=True),
    'G_OpticBody': dict(f=build_scope, mat='anodOptic', bmin=(-0.0235, -0.0575, SZ - 0.0235), bmax=(0.0235, 0.1995, SZ + 0.0235), h=0.00026, tris=230000),
    'G_OpticCaps': dict(f=build_caps, mat='anodOptic', bmin=(-0.0300, -0.0110, SZ - 0.0150), bmax=(0.0295, TY + 0.0135, SZ + 0.0320), h=0.00018, tris=90000),
    'G_Mount': dict(f=build_mount, mat='anod', bmin=(-0.0240, 0.0240, 0.0235), bmax=(0.0320, 0.1430, SZ + 0.0260), h=0.00024, tris=150000),
    'G_MountHW': dict(f=build_mounthw, mat='steelBlk', bmin=(-0.0215, 0.0330, 0.0250), bmax=(0.0215, 0.1420, SZ + 0.0050), h=0.00016, tris=50000),
    'G_Reflex': dict(f=build_reflex, mat='anodOptic', bmin=(0.0040, RFY - 0.0150, SZ + 0.0040), bmax=(0.0480, RFY + 0.0160, SZ + 0.0440), h=0.00018, tris=60000),
    'G_LensRear': dict(mesh=lens(-0.0470, 0.0183, 0.0022), mat='glass', sharp=80),
    'G_LensFront': dict(mesh=lens(0.1840, 0.0199, 0.0026), mat='glassF', sharp=80),
    'G_OpticInner': dict(mesh=lambda bm: ML.lathe(bm, [(0.0182, -0.0455), (0.0137, -0.0100), (0.0137, 0.1230), (0.0198, 0.1570), (0.0198, 0.1820)], 40, axis_pt=(0, 0, SZ), cap0=False, cap1=False), mat='bore'),
    'G_ReflexGlass': dict(mesh=reflex_glass, mat='smokeglass', sharp=80),
    'G_Dot': dict(mesh=reticle, mat='dot', sharp=80),
    'G_Screws': dict(mesh=screws, mat='steelBlk', sharp=50),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, 0.7600, 0), (0, 0.7605, 0), 0.0049, 24), mat='bore'),
}
