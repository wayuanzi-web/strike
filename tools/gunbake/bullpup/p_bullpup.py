"""玄武 bullpup (original design): faceted one-piece slate polymer body from butt to fore-end with the magazine behind the
grip; trapezoid carry-handle bridge with a built-in compact optic; full-hand grip loop running from the grip base forward
to the fore-end; folding wedge fore-grip; forward charging handle in a slot on the left (= node 'bolt'); rear ejection
port on the right with a steel brass deflector; ribbed, nearly straight magazine with smoked witness windows."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_small as SM
import p_grip as PG
from mathutils import Matrix


def yz(P, r, x0, x1, rr=0.0, seg=6): return S.prism(S.fillet(P, r, seg), 'yz', x0, x1, r=rr)
def near(f, lo, hi, m=0.003):                                                                              # skip a cut on blocks that are nowhere near it (cuts only: far = +big)
    def g(x, y, z):
        for q, a, b in zip((x, y, z), lo, hi):
            if np.min(q) > b + m or np.max(q) < a - m: return np.full(np.broadcast(x, y, z).shape, 0.05)
        return f(x, y, z)
    return g


def cut(P, r, x0, x1, rr=0.0, seg=6):
    Q = np.asarray(P, float); return near(yz(P, r, x0, x1, rr, seg), (x0, *Q.min(0)), (x1, *Q.max(0)))


def side(sx, a, b): return (min(sx * a, sx * b), max(sx * a, sx * b))


# ---------------------------------------------------------------- body
BODY = S.fillet([(-0.2880, 0.0200), (-0.2600, 0.0290), (-0.0500, 0.0335), (0.2360, 0.0335), (0.2620, 0.0200), (0.2620, -0.0190), (0.2420, -0.0350), (0.1300, -0.0400),
                 (-0.0550, -0.0440), (-0.0760, -0.0640), (-0.1830, -0.0670), (-0.1980, -0.0580), (-0.2260, -0.0620), (-0.2660, -0.1080), (-0.2880, -0.1080)],
                [0.004, 0.02, 0.05, 0.006, 0.006, 0.006, 0.008, 0.02, 0.008, 0.007, 0.006, 0.006, 0.012, 0.008, 0.004], 8)


def facet(x, y, z):                                                                                        # sloped upper shoulders, tucked lower edges on the fore-end
    ax = np.abs(x); up = 0.8 * ax + 0.6 * z - 0.0288; k = np.clip((y - 0.010) / 0.120, 0, 1); k = k * k * (3 - 2 * k)
    lo = 0.8 * ax - 0.6 * z - (0.0312 + (1 - k) * 0.05); waist = ax - (BW - 0.0022 * np.clip((y + 0.05) / 0.10, 0, 1) * np.clip((0.16 - y) / 0.08, 0, 1))
    return np.maximum(np.maximum(up, lo), waist)


LOOP_O = [(0.1640, -0.0300), (0.1240, -0.1210), (0.1060, -0.1460), (-0.0385, -0.1490), (-0.0318, -0.1310), (0.0300, -0.0300)]
LOOP_I = [(0.1390, -0.0420), (0.1080, -0.1130), (0.0920, -0.1335), (-0.0500, -0.1335), (-0.0500, -0.0420)]


def grip_f(x, y, z):
    lx, u, w = PG.local(x, y, z); h = 0.0150 - 0.0012 * np.sin(np.clip(w / 0.10, 0, 1) * math.pi)
    P = grip_f.P; return np.maximum(np.maximum(S.extrude(S.poly2d(u, w, P), lx, h, 0.0088), -(w + 0.004)), -0.1440 - z)
grip_f.P = S.fillet([(0.0250, -0.0060), (0.0232, 0.0200), (0.0252, 0.0400), (0.0226, 0.0640), (0.0240, 0.1000), (0.0240, 0.1300), (-0.0212, 0.1300), (-0.0220, 0.0900), (-0.0250, 0.0500), (-0.0235, 0.0220), (-0.0330, 0.0050), (-0.0360, -0.0060)],
                    [0.001, 0.014, 0.012, 0.014, 0.01, 0.004, 0.006, 0.03, 0.04, 0.014, 0.010, 0.001], 10)

BR_O = [(-0.0520, 0.0200), (-0.0300, 0.0600), (-0.0160, 0.0905), (0.0060, 0.0985), (0.1400, 0.0985), (0.1610, 0.0900), (0.2140, 0.0300), (0.2140, 0.0200)]
BR_I = [(-0.0170, 0.0360), (-0.0040, 0.0592), (0.1430, 0.0592), (0.1690, 0.0360)]


def bridge(x, y, z):
    leg = S.extrude(S.poly2d(y, z, bridge.o), x, 0.0092, 0.0024)
    body = np.maximum(S.extrude(S.rrect2d(x, z, 0.0, OZ, 0.0192, 0.0190, 0.0085), y - (OY0 + OY1) / 2 - 0.002, (OY1 - OY0) / 2 - 0.004, 0.0020), 0.8 * np.abs(x) + 0.6 * (z - OZ) - 0.0205)
    return S.smin(leg, body, 0.0060)
bridge.o = S.fillet(BR_O, [0, 0.02, 0.008, 0.01, 0.010, 0.010, 0.02, 0], 8)

VENT = [(0.1760 + 0.0190 * k) for k in range(4)]


def build_body():
    shell = S.I(S.prism(BODY, 'yz', -0.030, 0.030, r=0.0022), facet)
    lo = S.fillet(LOOP_O, [0, 0.020, 0.018, 0.004, 0.004, 0], 8); far = lambda g, a, b: near(g, a, b, 0.012)
    def loopw(x, y, z):                                                                                    # strap that widens into a foot under the grip
        t = np.clip((0.0480 - y) / 0.0500, 0, 1) * (z < -0.09); return S.extrude(S.poly2d(y, z, lo), x, 0.0098 + 0.0054 * t * t * (3 - 2 * t), 0.0040)
    loop = S.D(loopw, yz(LOOP_I, [0.010, 0.030, 0.014, 0.002, 0.002], -0.05, 0.05, 0, 8))
    f = S.SU(0.0090, shell, far(loop, (-0.02, -0.045, -0.155), (0.02, 0.17, -0.02))); f = S.SU(0.0040, f, far(grip_f, (-0.02, -0.05, -0.15), (0.02, 0.06, -0.02))); f = S.SU(0.0060, f, far(bridge, (-0.022, -0.055, 0.015), (0.022, 0.22, 0.102)))
    well = S.boxr(-0.0186, 0.0186, -0.1730, -0.0960, -0.0690, -0.0500, r=0.0030); f = S.SU(0.0040, f, well)
    # raised shoulder rib that runs down the flank and kicks up behind the port: gives the side a drawn line
    for sx in (-1, 1):
        R = yz([(-0.2600, -0.0020), (-0.1860, -0.0020), (-0.1700, -0.0240), (-0.0500, -0.0240), (-0.0340, -0.0080), (0.1300, -0.0080), (0.1300, -0.0120), (-0.0320, -0.0120), (-0.0480, -0.0290), (-0.1720, -0.0290), (-0.1880, -0.0070), (-0.2600, -0.0070)], 0.0015, *side(sx, BW - 0.004, BW + 0.0013), 0.0006, 3)
        f = S.SU(0.0016, f, near(S.I(R, lambda x, y, z: np.abs(x) - (BW + 0.0012)), (-0.03, -0.27, -0.035), (0.03, 0.135, 0.002)))
    cuts = [cut(BR_I, [0.008, 0.010, 0.010, 0.010], -0.05, 0.05, 0, 8),
            S.cyl((0, -0.05, OZ), (0, 0.18, OZ), 0.0152), S.cyl((0, 0.10, 0), (0, 0.28, 0), 0.0128),                                                             # optic bore, barrel tunnel
            S.boxr(-0.0140, 0.0140, -0.1680, -0.1010, -0.0800, -0.0200, r=0.0020),                                                                            # magazine well
            cut([(-0.1580, -0.0060), (-0.0960, -0.0060), (-0.0900, 0.0010), (-0.0900, 0.0140), (-0.1580, 0.0140)], [0.003, 0.004, 0.004, 0.003, 0.003], 0.0135, 0.05),   # ejection port, right
            S.boxr(-0.0145, 0.0145, -0.1640, -0.0860, -0.0110, 0.0120, r=0.0020),
            S.boxr(-0.05, -0.0150, 0.1380, 0.2250, HND[1] - 0.0030, HND[1] + 0.0030, r=0.0024),                                                                  # handle slot, left
            S.boxr(-0.0036, 0.0036, 0.0600, 0.0830, -0.0600, -0.0300, r=0.0008),
            cut([(-0.2080, -0.0300), (-0.2620, -0.0220), (-0.2660, -0.0840), (-0.2550, -0.0820)], [0.010, 0.010, 0.006, 0.008], -0.05, 0.05, 0, 8)]                     # skeleton window in the butt
    for sx in (-1, 1):
        a = side(sx, BW - 0.0012, 0.05)
        for y in VENT: cuts.append(cut([(y, -0.0060), (y + 0.0095, -0.0060), (y + 0.0020, -0.0235), (y - 0.0075, -0.0235)], 0.0022, *side(sx, 0.0118, 0.05), 0, 5))                  # slanted cooling slots
        cuts.append(cut([(0.0100, 0.0010), (0.1180, 0.0010), (0.1300, 0.0130), (0.0100, 0.0130)], [0.003, 0.004, 0.003, 0.003], *a, 0, 5))                                 # long shallow panel above the grip
        cuts.append(cut([(-0.2440, 0.0040), (-0.1760, 0.0040), (-0.1700, 0.0150), (-0.2440, 0.0150)], 0.0030, *side(sx, BW - 0.0010, 0.05), 0, 5))
        for k in range(5): cuts.append(cut([(-0.0820 + 0.0090 * k, -0.0390), (-0.0790 + 0.0090 * k, -0.0390), (-0.0850 + 0.0090 * k, -0.0320), (-0.0880 + 0.0090 * k, -0.0320)], 0.0006, *a, 0, 3)) if k < 3 else None
        cuts.append(S.cyl((sx * 0.0178, 0.0550, OZ), (sx * 0.03, 0.0550, OZ), 0.0098))                                                                          # recess round the turret
        cuts.append(cut([(0.0750, OZ - 0.0090), (0.1380, OZ - 0.0090), (0.1440, OZ + 0.0040), (0.0750, OZ + 0.0040)], 0.0030, *side(sx, 0.0184, 0.05), 0, 5))
        cuts.append(cut([(-0.0060, OZ - 0.0090), (0.0350, OZ - 0.0090), (0.0350, OZ + 0.0040), (-0.0060, OZ + 0.0040)], 0.0030, *side(sx, 0.0184, 0.05), 0, 5))
        cuts.append(S.cyl((sx * 0.0215, -0.0660, 0.0060), (sx * 0.05, -0.0660, 0.0060), 0.0048)); cuts.append(S.cyl((sx * 0.0215, 0.1360, -0.0220), (sx * 0.05, 0.1360, -0.0220), 0.0048))     # push-pin seats
    # moulding seam of the clamshell body, the upper-shell joint and the fore-end cap joint
    cuts.append(near(lambda x, y, z: np.maximum(np.maximum(np.abs(z - 0.0178 - 0.10 * np.clip(y - 0.13, 0, 0.09)) - 0.00045, BW - 0.0035 - np.abs(x)), np.abs(y - 0.0560) - 0.0800), (-0.03, -0.03, 0.010), (0.03, 0.14, 0.03)))
    cuts.append(near(lambda x, y, z: np.maximum(np.maximum(np.abs(z + 0.0122) - 0.00055, BW - 0.0050 - np.abs(x)), np.abs(y - 0.1900) - 0.0600), (-0.03, 0.12, -0.016), (0.03, 0.26, -0.008)))      # upper / lower shell joint, fore-end
    cuts.append(near(lambda x, y, z: np.maximum(np.maximum(np.abs(y + 0.1860) - 0.00055, z + 0.0285), -(shell(x, y, z) + 0.0009)), (-0.03, -0.19, -0.07), (0.03, -0.18, -0.02)))
    for sx in (-1, 1):
        cuts.append(near(S.cyl((sx * 0.0195, -0.2140, 0.0095), (sx * 0.05, -0.2140, 0.0095), 0.0050), (-0.05, -0.22, 0.004), (0.05, -0.208, 0.015)))                         # sling socket
        for y0, z0 in ((0.0850, -0.0225), (-0.0200, -0.0320), (0.2300, 0.0080)): cuts.append(near(S.cyl((sx * 0.0205, y0, z0), (sx * 0.05, y0, z0), 0.0034), (-0.05, y0 - 0.004, z0 - 0.004), (0.05, y0 + 0.004, z0 + 0.004)))
    cuts.append(near(lambda x, y, z: np.maximum(np.abs(y - 0.2480 + 0.25 * z) - 0.0005, -(shell(x, y, z) + 0.0007)), (-0.03, 0.2350, -0.05), (0.03, 0.2620, 0.04)))
    return S.SD(0.0008, f, *cuts)


def body_attr(V):                                                                                          # moulded stipple: grip flanks + straps, fore-end lower half, bridge underside
    x, y, z = V.T; lx, u, w = PG.local(x, y, z); c = lambda a: np.clip(a, 0, 1)
    g = c(-S.rrect2d(u, w, -0.0020, 0.0520, 0.0215, 0.0355, 0.0060) / 0.0012)
    f = c(-S.rrect2d(y, z, 0.0, 0.0, 0.001, 0.001, 0.0005) / 0.0006) * 0
    return {'stip': np.maximum(g, f).astype(np.float32)}


# ---------------------------------------------------------------- rubber: cheek rest, butt pad, eyecup
def build_cheek():
    def f(x, y, z):
        top = 0.0290 + 0.0045 * np.clip((y + 0.26) / 0.21, 0, 1); ax = np.abs(x)
        sh = np.maximum(np.maximum(z - (top + 0.0032), 0.8 * ax + 0.6 * z - 0.0308), (top - 0.0150) - z)
        return np.maximum(sh, np.abs(y + 0.1550) - 0.0950 + np.clip(0.028 - z, 0, 1) * 0.6)
    cuts = [lambda x, y, z, k=k: np.maximum(np.abs(y + 0.2380 + (np.abs(x) * 0.6) - 0.0120 * k) - 0.0012, 0.0300 - z + 0.0045 * np.clip((y + 0.26) / 0.21, 0, 1)) for k in range(15)]         # chevron ribs
    return S.SD(0.0008, f, *cuts)


def build_pad():
    f = S.I(yz([(-0.2875, 0.0215), (-0.2990, 0.0190), (-0.3010, -0.0400), (-0.2970, -0.1090), (-0.2875, -0.1100)], [0.001, 0.005, 0.08, 0.006, 0.001], -0.0220, 0.0220, 0.0030, 8), lambda x, y, z: S.rrect2d(x, z, 0.0, -0.0445, 0.0212, 0.0665, 0.0120))
    cuts = [S.boxr(-0.0150, 0.0150, -0.32, -0.2962, z - 0.0014, z + 0.0014, r=0.0006) for z in np.arange(0.0060, -0.0980, -0.0078)]
    return S.SD(0.0006, f, *cuts)


def build_eyecup():
    P = [(0.0140, -0.0120), (0.0180, -0.0120), (0.0186, -0.0190), (0.0172, -0.0250), (0.0184, -0.0310), (0.0172, -0.0325), (0.0148, -0.0290), (0.0140, -0.0240)]
    return S.revolve(S.fillet(P, 0.0010, 4), (0, 0, OZ), 'y')


# ---------------------------------------------------------------- optic
def build_tube():
    prof = [(0.0136, OY0 - 0.0010), (0.0162, OY0 - 0.0010), (0.0162, -0.0100), (0.0151, -0.0080), (0.0151, 0.1480), (0.0168, 0.1520), (0.0176, 0.1560), (0.0176, 0.1720), (0.0164, 0.1732), (0.0156, 0.1720), (0.0150, 0.1600), (0.0136, 0.1500)]
    f = S.revolve(prof, (0, 0, OZ), 'y')
    cuts = [S.D(S.cyl((0, y, OZ), (0, y + 0.0009, OZ), 0.03), S.cyl((0, 0.1, OZ), (0, 0.2, OZ), 0.0170)) for y in (0.1595, 0.1625, 0.1655)]
    return S.SD(0.0004, f, *cuts)


def build_turrets():
    R = ML.knurl_sdf((0.0178, 0.0550, OZ), (0.0262, 0.0550, OZ), 0.0088, 26, 0.0005, r=0.0009)                  # brightness drum (right)
    L = S.cyl((-0.0178, 0.0550, OZ), (-0.0218, 0.0550, OZ), 0.0088, r=0.0009)
    T = ML.knurl_sdf((0, 0.0230, 0.0965), (0, 0.0230, 0.1030), 0.0072, 22, 0.0005, r=0.0008)                    # elevation cap on the roof
    cuts = [S.boxr(-0.0050, 0.0050, 0.0224, 0.0236, 0.1018, 0.12), S.boxr(-0.03, -0.0208, 0.0500, 0.0600, OZ - 0.0007, OZ + 0.0007), S.cyl((0.0255, 0.0550, OZ), (0.03, 0.0550, OZ), 0.0052)]
    return S.SD(0.0003, S.U(R, L, T), *cuts)


def lens(y, r, t):
    def b(bm): ML.lathe(bm, [(0.0002, y - t / 2 - 0.0006), (r * 0.55, y - t / 2 - 0.0004), (r, y - t / 2), (r, y + t / 2), (r * 0.55, y + t / 2 + 0.0004), (0.0002, y + t / 2 + 0.0006)], 48, axis_pt=(0, 0, OZ))
    return b


def reticle(bm):                                                                                           # open chevron over a short stem, flanked by two level brackets
    y = 0.1440; w = 0.00016
    def seg(a, b, w=w):
        a, b = np.array(a), np.array(b); d = b - a; n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w
        bm.faces.new([bm.verts.new((p[0], y, OZ + p[1])) for p in (a + n, b + n, b - n, a - n)])
    seg((0, 0), (-0.00130, -0.00140)); seg((0, 0), (0.00130, -0.00140))
    seg((0, -0.00230), (0, -0.00380))
    for s in (-1, 1): seg((s * 0.00330, 0.0), (s * 0.00560, 0.0)); seg((s * 0.00560, 0.00014), (s * 0.00560, -0.00120))


# ---------------------------------------------------------------- metal
def build_barrel():
    b = S.revolve([(0.0, 0.1000), (0.0112, 0.1000), (0.0112, 0.2580), (0.0092, 0.2660), (0.0086, 0.3780), (0.0, 0.3780)], (0, 0, 0), 'y')
    fl = [S.xform(S.cyl((0.0100, 0.2950, 0), (0.0100, 0.3600, 0), 0.0024, r=0.0020), S.rot_y(60 * k + 30)) for k in range(6)]        # short flutes
    return S.SD(0.0004, b, *fl, S.cyl((0, 0.05, 0), (0, 0.5, 0), 0.0030))


def build_gasblock():
    P = S.fillet([(-0.0124, -0.0110), (0.0124, -0.0110), (0.0138, 0.0040), (0.0088, 0.0240), (-0.0088, 0.0240), (-0.0138, 0.0040)], [0.004, 0.004, 0.006, 0.005, 0.005, 0.006], 6)
    f = S.SU(0.0010, S.prism(P, 'xz', 0.2620, 0.2900, r=0.0014), ML.knurl_sdf((0, 0.2890, 0.0165), (0, 0.2990, 0.0165), 0.0066, 16, 0.0005, r=0.0008))
    cuts = [S.boxr(-0.0010, 0.0010, 0.2978, 0.31, 0.0125, 0.0205), S.cyl((-0.03, 0.2690, -0.0060), (0.03, 0.2690, -0.0060), 0.0014), S.cyl((-0.03, 0.2830, -0.0060), (0.03, 0.2830, -0.0060), 0.0014)]
    for sx in (-1, 1): cuts.append(yz([(0.2660, 0.0050), (0.2860, 0.0050), (0.2820, 0.0140), (0.2660, 0.0140)], 0.0020, *side(sx, 0.0118, 0.03)))
    return S.SD(0.0005, f, *cuts)


def build_muzzle():                                                                                        # hexagonal sleeve with three swept gills a side, open bell
    hexa = lambda x, y, z: S.extrude(ML.hex2d(x, z, 0.0122), y - 0.4000, 0.0300, 0.0016)
    b = S.I(hexa, S.revolve([(0, 0.3700), (0.0112, 0.3700), (0.0140, 0.3740), (0.0140, 0.4260), (0.0122, 0.4300), (0, 0.4300)], (0, 0, 0), 'y')); cuts = [S.cyl((0, 0.36, 0), (0, 0.44, 0), 0.0044), S.cyl((0, 0.3860, 0), (0, 0.44, 0), 0.0078), S.revolve([(0, 0.4200), (0.0078, 0.4200), (0.0100, 0.4310), (0, 0.4310)], (0, 0, 0), 'y')]
    for sx in (-1, 1):
        for k in range(3): y = 0.3900 + 0.0105 * k; cuts.append(yz([(y, -0.0050), (y + 0.0050, -0.0050), (y + 0.0090, 0.0060), (y + 0.0040, 0.0060)], 0.0014, *side(sx, 0.0040, 0.03), 0, 4))
    cuts.append(S.D(S.cyl((0, 0.3780, 0), (0, 0.3796, 0), 0.02), S.cyl((0, 0.37, 0), (0, 0.39, 0), 0.0110)))
    return S.SD(0.0004, b, *cuts)


def build_handle():                                                                                        # charging handle: stem in the slot, swept T-paddle with grooves
    y, z = HND
    stem = S.boxr(-0.0320, -0.0130, y - 0.0040, y + 0.0040, z - 0.0026, z + 0.0026, r=0.0014)
    pad = S.prism(S.fillet([(-0.0300, y + 0.0060), (-0.0300, y - 0.0100), (-0.0480, y - 0.0150), (-0.0500, y - 0.0050), (-0.0440, y + 0.0060)], [0.002, 0.003, 0.003, 0.004, 0.004], 6), 'xy', z - 0.0056, z + 0.0056, r=0.0024)
    block = S.boxr(-0.0160, -0.0120, y - 0.0120, y + 0.0060, z - 0.0070, z + 0.0070, r=0.0010)
    cuts = [S.boxr(-0.0465 + 0.0036 * k, -0.0452 + 0.0036 * k, y - 0.03, y + 0.03, z + 0.0050, z + 0.02) for k in range(4)] + [S.boxr(-0.0465 + 0.0036 * k, -0.0452 + 0.0036 * k, y - 0.03, y + 0.03, z - 0.02, z - 0.0050) for k in range(4)]
    return S.SD(0.0004, S.SU(0.0020, stem, pad, block), *cuts)


def build_bolt():                                                                                          # bolt carrier seen through the port
    f = S.U(S.boxr(-0.0118, 0.0138, -0.1620, -0.0880, -0.0085, 0.0110, r=0.0026), S.cyl((0, -0.1000, 0), (0, -0.0850, 0), 0.0092))
    cuts = [S.boxr(0.0126, 0.03, -0.1500, -0.1180, 0.0040, 0.0065, r=0.0006), S.boxr(0.0110, 0.03, -0.1090, -0.0980, -0.0030, 0.0030, r=0.0008)]
    return S.SD(0.0005, f, *cuts)


def build_steel():                                                                                         # deflector, pins, sling loop, magazine catch
    d = yz([(-0.1820, -0.0070), (-0.1600, -0.0070), (-0.1600, 0.0150), (-0.1680, 0.0150)], [0.002, 0.001, 0.001, 0.003], 0.0215, 0.0335, 0.0010, 5)
    d = S.I(d, lambda x, y, z: 0.62 * (y + 0.1600) * -1 * 0 + (x - 0.0250 - np.clip((y + 0.1820) / 0.022, 0, 1) * 0.0085) * 0.9)
    pins = [S.D(S.cyl((sx * 0.0190, y, z), (sx * 0.0226, y, z), 0.0044, r=0.0005), S.cyl((sx * 0.0221, y, z), (sx * 0.03, y, z), 0.0016)) for sx in (-1, 1) for y, z in ((-0.0660, 0.0060), (0.1360, -0.0220))]
    catch = yz([(-0.1760, -0.0600), (-0.1740, -0.0860), (-0.1790, -0.0940), (-0.1830, -0.0920), (-0.1800, -0.0840), (-0.1830, -0.0600)], [0, 0.004, 0.0015, 0.0015, 0.006, 0], -0.0090, 0.0090, 0.0010)
    frame = S.D(yz([(-0.1625, -0.0100), (-0.0930, -0.0100), (-0.0855, -0.0010), (-0.0855, 0.0180), (-0.1625, 0.0180)], [0.004, 0.005, 0.005, 0.004, 0.004], 0.0200, BW + 0.0008, 0.0005), yz([(-0.1575, -0.0055), (-0.0958, -0.0055), (-0.0902, 0.0012), (-0.0902, 0.0136), (-0.1575, 0.0136)], [0.003, 0.004, 0.004, 0.003, 0.003], 0.0, 0.05))      # steel port frame
    frame = S.I(frame, lambda x, y, z: 0.8 * np.abs(x) + 0.6 * z - 0.0296)
    bush = [S.D(S.cyl((sx * 0.0190, -0.2140, 0.0095), (sx * (BW + 0.0006), -0.2140, 0.0095), 0.0049, r=0.0004), S.cyl((sx * 0.0180, -0.2140, 0.0095), (sx * 0.05, -0.2140, 0.0095), 0.0035)) for sx in (-1, 1)]
    return S.U(d, *pins, catch, frame, *bush)


def build_selector():                                                                                      # cross lever over the thumb, both sides
    fs = []
    for sx in (-1, 1):
        a = side(sx, BW - 0.0040, BW + 0.0016); b = side(sx, BW - 0.0010, BW + 0.0040)
        fs.append(S.SU(0.0010, S.cyl((a[0], 0.0290, -0.0230), (a[1], 0.0290, -0.0230), 0.0060, r=0.0006), yz([(0.0250, -0.0250), (0.0250, -0.0210), (0.0520, -0.0180), (0.0540, -0.0210), (0.0500, -0.0240)], 0.0015, *b, 0.0008)))
    f = S.U(*fs); return S.SD(0.0003, f, *[S.boxr(-0.05, 0.05, 0.0440 + 0.0024 * k, 0.0450 + 0.0024 * k, -0.0185, -0.01) for k in range(3)])


def build_foregrip():                                                                                      # folding fore-grip: hinge block + wedge with finger steps
    hinge = S.SU(0.0014, S.boxr(-0.0125, 0.0125, VGY - 0.0230, VGY + 0.0230, -0.0450, -0.0330, r=0.0020), S.cyl((-0.0150, VGY + 0.0140, -0.0440), (0.0150, VGY + 0.0140, -0.0440), 0.0062, r=0.0008))
    P = S.fillet([(VGY - 0.0170, -0.0440), (VGY + 0.0190, -0.0440), (VGY + 0.0165, -0.0620), (VGY + 0.0185, -0.0820), (VGY + 0.0150, -0.1020), (VGY + 0.0165, -0.1220), (VGY + 0.0110, -0.1290), (VGY - 0.0090, -0.1290), (VGY - 0.0140, -0.1200), (VGY - 0.0110, -0.0850)],
                 [0.002, 0.003, 0.02, 0.014, 0.014, 0.006, 0.005, 0.005, 0.01, 0.05], 8)
    def w(x, y, z): return S.extrude(S.poly2d(y, z, P), x, 0.0132 - 0.0016 * np.sin(np.clip((-0.044 - z) / 0.085, 0, 1) * math.pi), 0.0080)
    f = S.SU(0.0030, hinge, w)
    cuts = [S.D(S.boxr(-0.05, 0.05, VGY - 0.05, VGY + 0.05, z - 0.0009, z + 0.0009), lambda x, y, z2: w(x, y, z2) + 0.0010) for z in np.arange(-0.0600, -0.1200, -0.0060)]
    cuts += [S.cyl((-0.03, VGY + 0.0140, -0.0440), (0.03, VGY + 0.0140, -0.0440), 0.0018), S.boxr(-0.0040, 0.0040, VGY - 0.0260, VGY - 0.0205, -0.0430, -0.0370, r=0.0008)]
    return S.SD(0.0005, f, *cuts)


def rail(x, y, z):                                                                                         # low top rail on the bridge
    P = rail.P; f = S.extrude(S.poly2d(x, z, P), y - 0.0850, 0.0490, 0.0006)
    q = (y - 0.0400) / 0.0100; k = np.clip(np.round(q), 0, 9); slot = np.maximum(np.abs(y - 0.0400 - k * 0.0100) - 0.0026, 0.1005 - z)
    return -S.smin(-f, slot, 0.0004)
rail.P = [(-0.0080, 0.0960), (-0.0080, 0.0995), (-0.0104, 0.1010), (-0.0104, 0.1022), (-0.0084, 0.1038), (0.0084, 0.1038), (0.0104, 0.1022), (0.0104, 0.1010), (0.0080, 0.0995), (0.0080, 0.0960)]


# ---------------------------------------------------------------- magazine
CY = MYC + MR


def mag_uv(y, z):
    ang = np.arctan2(MZ0 - z, CY - y); rho = np.hypot(CY - y, MZ0 - z); up_ = z > MZ0
    return np.where(up_, MZ0 - z, MR * ang), np.where(up_, y - MYC, MR - rho)


WIN = lambda s, u: S.rrect2d(s, u, 0.0850, 0.0035, 0.0500, 0.0190, 0.0050)                                   # long witness window


def build_mag():
    def body(x, y, z):
        s, u = mag_uv(y, z); return np.maximum(np.maximum(S.rrect2d(x, u, 0.0, 0.0, MHX, MHY, 0.0045), z + 0.0205), s - MS)
    def bands(x, y, z):                                                                                    # wrap-round bands, stepped forward to back
        s, u = mag_uv(y, z); st = s - 0.22 * u; q = (st - 0.0360) / 0.0200; k = np.clip(np.round(q), 0, 5)
        return np.maximum(S.extrude(S.rrect2d(x, u, 0.0, 0.0, MHX + 0.0013, MHY + 0.0013, 0.0050), st - 0.0360 - k * 0.0200, 0.0052, 0.0011), 0.0035 - WIN(s, u))
    def frame(x, y, z):
        s, u = mag_uv(y, z); d = WIN(s, u); return S.extrude(np.maximum(d - 0.0030, -d), np.abs(x) - MHX, 0.0014, 0.0005)
    def plate(x, y, z):
        s, u = mag_uv(y, z); return S.extrude(S.rrect2d(x, u, 0.0, 0.0030, MHX + 0.0022, MHY + 0.0050, 0.0060), s - MS - 0.0010, 0.0060, 0.0020)
    f = S.SU(0.0012, body, bands); f = S.SU(0.0008, f, frame); f = S.SU(0.0010, f, plate)
    def cav(x, y, z): return S.extrude(S.rrect2d(x, y, 0.0, MYC, MHX - 0.0020, MHY - 0.0022, 0.0025), z + 0.0200, 0.0110)
    def win(x, y, z):
        s, u = mag_uv(y, z); return np.maximum(WIN(s, u), 0.004 - np.abs(x))
    def inner(x, y, z):
        s, u = mag_uv(y, z); return S.extrude(S.rrect2d(x, u, 0.0, 0.0, MHX - 0.0019, MHY - 0.0020, 0.0025), s - 0.0820, 0.0600, 0.001)
    return S.SD(0.0005, f, cav, inner, win)


def window_glass(bm):                                                                                      # smoked pane (flat), hero only
    def at(s, u):
        a = s / MR; return CY - (MR - u) * math.cos(a), MZ0 - (MR - u) * math.sin(a)
    ss = [0.0345 + 0.1010 * k / 12 for k in range(13)]; ring = [(s, -0.0160) for s in ss] + [(s, 0.0230) for s in ss[::-1]]      # one closed slab a side
    for sx in (-1, 1):
        a, b = ([bm.verts.new((sx * (MHX - d), *at(s, u))) for s, u in ring] for d in (0.0008, 0.0016)); bm.faces.new(a); bm.faces.new(b[::-1])
        for k in range(len(ring)): bm.faces.new((a[k], b[k], b[(k + 1) % len(ring)], a[(k + 1) % len(ring)]))


CASE = [(0.0, 0.0), (0.0048, 0.0), (0.0052, 0.0005), (0.0052, 0.0011), (0.0044, 0.0014), (0.0044, 0.0021), (0.0052, 0.0028), (0.0047, 0.0350), (0.0034, 0.0375), (0.0034, 0.0425)]
BUL = [(0.0035, 0.0420), (0.0035, 0.0470), (0.0028, 0.0530), (0.0012, 0.0575), (0.0, 0.0580)]


def rounds(prof, n):
    def b(bm):
        for x, z in ((-0.0030, -0.0180), (0.0038, -0.0262)): ML.lathe(bm, prof, n, M=Matrix.Translation((x, MYC - 0.0280, z)), cap0=False, cap1=False)
        for k in range(14):                                                                                # staggered column behind the windows
            a = (0.0330 + 0.0077 * k) / MR; c = (0.0, CY - MR * math.cos(a), MZ0 - MR * math.sin(a))
            ML.lathe(bm, prof, n, M=Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0.0040 if k % 2 else -0.0040, -0.0275, 0)), cap0=False, cap1=False)
    return b


def screws(bm):
    for sx in (-1, 1):
        for y, z, x in ((-0.0230, 0.0520, 0.0092), (0.1790, 0.0480, 0.0092), (-0.2720, -0.0940, BW), (0.0850, -0.0225, 0.0206), (-0.0200, -0.0320, 0.0206), (0.2300, 0.0080, 0.0206)):
            M = Matrix.Translation((sx * (x - 0.0002), y, z)) @ Matrix.Rotation(-sx * math.pi / 2, 4, 'Z'); r = 0.0031 if x == 0.0206 else 0.0040; ML.lathe(bm, [(r, -0.0004), (r, 0.0008), (r - 0.0007, 0.0014), (0.0017, 0.0014), (0.0015, 0.0004), (0.0, 0.0004)], 20, M=M, cap0=False, cap1=False)
    ML.sweep_circle(bm, [(-0.0225, -0.2680, 0.0060), (-0.0290, -0.2680, 0.0080), (-0.0300, -0.2620, 0.0110), (-0.0300, -0.2480, 0.0110), (-0.0290, -0.2420, 0.0080), (-0.0225, -0.2420, 0.0060)], 0.0017, 10)


PARTS = {
    'G_Body': dict(f=build_body, mat='slate', bmin=(-0.0265, -0.2905, -0.1520), bmax=(0.0265, 0.2640, 0.1000), h=0.00042, tris=620000, attr=body_attr),
    'G_Cheek': dict(f=build_cheek, mat='rubber', bmin=(-0.0240, -0.2580, 0.0120), bmax=(0.0240, -0.0540, 0.0390), h=0.00032, tris=70000),
    'G_ButtPad': dict(f=build_pad, mat='rubber', bmin=(-0.0235, -0.3025, -0.1125), bmax=(0.0235, -0.2865, 0.0235), h=0.00030, tris=70000),
    'G_Eyecup': dict(f=build_eyecup, mat='rubber', bmin=(-0.0200, -0.0335, OZ - 0.0200), bmax=(0.0200, -0.0110, OZ + 0.0200), h=0.00020, tris=30000),
    'G_OpticTube': dict(f=build_tube, mat='anodOptic', bmin=(-0.0185, OY0 - 0.0020, OZ - 0.0185), bmax=(0.0185, 0.1740, OZ + 0.0185), h=0.00022, tris=90000),
    'G_Turrets': dict(f=build_turrets, mat='anodOptic', bmin=(-0.0230, 0.0145, OZ - 0.0100), bmax=(0.0272, 0.0650, 0.1040), h=0.00016, tris=60000),
    'G_LensRear': dict(mesh=lens(-0.0160, 0.0138, 0.0018), mat='glass', sharp=80),
    'G_LensFront': dict(mesh=lens(0.1580, 0.0150, 0.0022), mat='glassF', sharp=80),
    'G_OpticInner': dict(mesh=lambda bm: ML.lathe(bm, [(0.01355, -0.0150), (0.01355, 0.1520)], 40, axis_pt=(0, 0, OZ), cap0=False, cap1=False), mat='bore'),
    'G_Dot': dict(mesh=reticle, mat='dot', sharp=80),
    'G_TopRail': dict(f=lambda: rail, mat='anod', bmin=(-0.0112, 0.0350, 0.0950), bmax=(0.0112, 0.1350, 0.1045), h=0.00018, tris=50000),
    'G_Barrel': dict(f=build_barrel, mat='steelP', bmin=(-0.0120, 0.0980, -0.0120), bmax=(0.0120, 0.3800, 0.0120), h=0.00028, tris=80000),
    'G_GasBlock': dict(f=build_gasblock, mat='steelP', bmin=(-0.0145, 0.2610, -0.0120), bmax=(0.0145, 0.3000, 0.0250), h=0.00020, tris=60000),
    'G_Muzzle': dict(f=build_muzzle, mat='steelP', bmin=(-0.0145, 0.3690, -0.0145), bmax=(0.0145, 0.4310, 0.0145), h=0.00018, tris=80000),
    'G_Handle': dict(f=build_handle, mat='steelBlk', bmin=(-0.0510, 0.1980, 0.0110), bmax=(-0.0110, 0.2240, 0.0270), h=0.00016, tris=40000, bolt=True),
    'G_BoltCarrier': dict(f=build_bolt, mat='boltst', bmin=(-0.0125, -0.1630, -0.0100), bmax=(0.0145, -0.0840, 0.0120), h=0.00024, tris=40000),
    'G_Steel': dict(f=build_steel, mat='portst', bmin=(-0.0245, -0.2200, -0.0950), bmax=(0.0350, 0.1420, 0.0190), h=0.00026, tris=70000),
    'G_Selector': dict(f=build_selector, mat='steelBlk', bmin=(-0.0280, 0.0220, -0.0300), bmax=(0.0280, 0.0550, -0.0160), h=0.00018, tris=30000),
    'G_ForeGrip': dict(f=build_foregrip, mat='poly', bmin=(-0.0165, VGY - 0.0270, -0.1305), bmax=(0.0165, VGY + 0.0250, -0.0320), h=0.00024, tris=90000),
    'G_Trigger': SM.PARTS['G_Trigger'],
    'G_Magazine': dict(f=build_mag, mat='magpoly', bmin=(-0.0165, -0.1740, -0.2150), bmax=(0.0165, -0.0720, -0.0100), h=0.00030, tris=190000, mag=True),
    'G_MagGlass': dict(mesh=window_glass, mat='smokeglass', sharp=80, mag=True),
    'G_MagCases': dict(mesh=rounds(CASE, 20), mat='brassS', sharp=40, mag=True),
    'G_MagBullets': dict(mesh=rounds(BUL, 16), mat='copperS', sharp=60, mag=True),
    'G_Screws': dict(mesh=screws, mat='steelBlk', sharp=50),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, 0.3880, 0), (0, 0.3885, 0), 0.0077, 24), mat='bore'),
}
