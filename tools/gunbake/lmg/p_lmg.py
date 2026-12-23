"""磐式 belt-fed light machine gun (original design, no real model's silhouette), one module:
stamped receiver with pressed ribs, rivets and a machined front trunnion; hinged top feed cover (front hinge, rail on
top, two rear latch buttons) = node 'cover'; feed tray with a rolled left feed lip; belt of brass rounds in dark links
(hero: whole visible belt; game: ONE round+link = node 'belt', instanced along spec.belt_path); 100-round soft pouch on
an olive polymer frame = 'mag'; heavy quick-change barrel with latch lever, folding carry handle, perforated heat
shield; gas tube + regulator; short ribbed handguard; bipod folded forward; polymer stock with a hinged steel shoulder
rest; low-power prism sight in a square hooded housing on the fixed rear bridge (stays put when the cover opens)."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_upper as U
import p_lower as L
import p_small as SM
import p_grip as PG
from mathutils import Matrix


def up(f, dz):
    M = np.eye(4); M[2, 3] = -dz; return S.xform(f, M)


def mirror_cut(P, d):          # shallow pocket of polygon P (y,z) on both flanks, depth d
    return [S.prism(P, 'yz', RW - d, 0.05), S.prism(P, 'yz', -0.05, -(RW - d))]


# ---------------------------------------------------------------- receiver
def build_receiver():
    P = S.fillet([(-0.0100, 0.0120), (0.0000, 0.0240), (0.0840, 0.0240), (0.0860, TRAY_Z), (0.2340, TRAY_Z), (0.2360, 0.0165), (0.2560, 0.0165),
                  (0.2600, 0.0120), (0.2600, -0.0330), (0.2520, -0.0370), (0.1010, -0.0370), (0.0960, -0.0440), (0.0050, -0.0440), (-0.0100, -0.0300)],
                 [0.004, 0.005, 0.001, 0.001, 0.001, 0.002, 0.002, 0.003, 0.003, 0.004, 0.002, 0.002, 0.006, 0.005], 6)
    body = S.prism(P, 'yz', -RW, RW, r=0.0022)
    trunnion = S.boxr(-0.0225, 0.0225, 0.2330, 0.2620, -0.0350, 0.0150, r=0.0025)
    ears = S.U(*[S.D(S.SU(0.002, S.cyl((min(a, b), HNG[0], HNG[1]), (max(a, b), HNG[0], HNG[1]), 0.0052, r=0.0006), S.boxr(min(a, b), max(a, b), 0.2350, 0.2450, 0.0120, 0.0190, r=0.0006)))
                 for a, b in ((0.0145, 0.0215), (-0.0145, -0.0215))])
    beads = []                                                              # pressed stiffening ribs on the flanks
    for sx in (-1, 1):
        for (y0, y1, z) in ((0.0160, 0.0820, -0.0300), (0.1080, 0.2260, -0.0260)):
            beads.append(S.xform(S.cyl((0, y0, 0), (0, y1, 0), 0.0036, r=0.0034), np.array([[1, 0, 0, -sx * (RW - 0.0014)], [0, 1, 0, 0], [0, 0, 1, -z], [0, 0, 0, 1.0]])))
    lip = S.prism(S.fillet([(-0.0205, 0.0105), (-0.0290, 0.0078), (-0.0302, -0.0010), (-0.0288, -0.0012), (-0.0272, 0.0060), (-0.0205, 0.0062)], [0.001, 0.004, 0.0006, 0.0006, 0.003, 0.001], 5),
                  'xz', 0.1080, 0.1820, r=0.0005)                             # rolled feed lip (left)
    deck = S.boxr(-0.0215, 0.0265, 0.1080, 0.1820, 0.0092, TRAY_Z, r=0.0008)      # tray plate, sticks out on the link-eject side
    go, gi = L.guard2d()
    guard = S.D(S.prism(go, 'yz', -0.0062, 0.0062, r=0.0020), S.prism(gi, 'yz', -0.02, 0.02))
    f = S.SU(0.0030, body, trunnion)
    f = S.SU(0.0014, f, *beads)
    f = S.SU(0.0010, f, lip, deck, ears)
    f = S.SU(0.0035, f, guard)
    bridge = S.SU(0.0025, S.boxr(-0.0155, 0.0155, -0.0040, 0.0820, 0.0220, 0.0300, r=0.0015), up(U.rail(-0.0060, 0.0820), 0.0100))
    f = S.SU(0.0025, f, bridge)
    cuts = [S.prism(S.fillet([(0.1080, -0.0130), (0.1640, -0.0130), (0.1700, -0.0070), (0.1700, 0.0050), (0.1080, 0.0050)], 0.0022, 5), 'yz', 0.0060, 0.05),     # ejection port (right)
            S.cyl((0, 0.095, 0), (0, 0.300, 0), 0.0128),
            S.boxr(0.0170, 0.05, 0.1850, 0.2280, -0.0020, 0.0024, r=0.0010),                                                                          # charging-handle slot
            S.boxr(-0.0040, 0.0040, 0.0555, 0.0835, -0.06, -0.030, r=0.0006),
            S.boxr(-0.0110, 0.0110, 0.1120, 0.1780, 0.0070, 0.0200, r=0.0010),                                                                      # feed slot through the tray
            S.cyl((-0.03, 0.0600, -0.0370), (0.03, 0.0600, -0.0370), 0.0043)]
    cuts += mirror_cut(S.fillet([(0.0120, -0.0215), (0.0830, -0.0215), (0.0830, 0.0085), (0.0200, 0.0085), (0.0120, 0.0010)], 0.0035, 5), 0.0011)
    cuts.append(S.prism(S.fillet([(0.1080, -0.0180), (0.2260, -0.0180), (0.2260, 0.0050), (0.1080, 0.0050)], 0.0035, 5), 'yz', -0.05, -(RW - 0.0011)))
    for sx in (-1, 1):                                                       # spot-weld dimples in the pressed panels
        for y, z in [(0.0200 + 0.0140 * k, 0.0045) for k in range(5)] + [(0.0200 + 0.0140 * k, -0.0175) for k in range(5)] + ([(0.1150 + 0.0170 * k, -0.0145) for k in range(7)] if sx < 0 else []):
            cuts.append(S.cyl((sx * (RW - 0.0016), y, z), (sx * 0.05, y, z), 0.0017, r=0.0004))
    for z in (0.0340,): cuts += [S.boxr(-0.0032, 0.0032, 0.004, 0.074, 0.0385, 0.05, r=0.0010)]
    return S.SD(0.0006, f, *cuts)


RIV = [(0.0060, -0.0060), (0.0060, -0.0330), (0.0900, -0.0300), (0.0900, 0.0050), (0.1020, -0.0320), (0.2340, -0.0310), (0.2340, 0.0080), (0.2480, -0.0260), (0.2480, 0.0060), (0.1700, -0.0320)]


def rivets(bm):
    for y, z in RIV:
        for sx in (-1, 1):
            w = 0.0225 if y > 0.2335 else RW
            M = Matrix.Translation((sx * (w - 0.0003), y, z)) @ Matrix.Rotation(-sx * math.pi / 2, 4, 'Z')
            ML.lathe(bm, [(0.0031, -0.0005), (0.0031, 0.0005), (0.0025, 0.0011), (0.0014, 0.0015), (0.0, 0.0016)], 16, M=M, cap0=False, cap1=False)


def controls(bm):
    ML.cyl(bm, (-RW - 0.0036, 0.0600, -0.0370), (RW + 0.0014, 0.0600, -0.0370), 0.0041, 24)          # cross-bolt safety
    for y, z in ((0.0220, -0.0360), (0.2560, -0.0100)): ML.cyl(bm, (-0.0240, y, z), (0.0240, y, z), 0.0030, 20)
    ML.cyl(bm, (-0.0232, HNG[0], HNG[1]), (0.0232, HNG[0], HNG[1]), 0.0024, 18)                          # cover hinge pin


def build_charge():                                                                                    # folding charging handle (right)
    f = S.SU(0.0020, S.boxr(0.0180, 0.0300, 0.2050, 0.2150, -0.0016, 0.0020, r=0.0008), S.boxr(0.0285, 0.0345, 0.1960, 0.2170, -0.0070, 0.0075, r=0.0024))
    return S.SD(0.0003, f, *[S.boxr(0.0336, 0.04, 0.195, 0.218, z - 0.0005, z + 0.0005) for z in (-0.0040, -0.0010, 0.0020, 0.0050)])


def build_bolt():
    return S.D(S.cyl((0, 0.098, 0), (0, 0.1560, 0), 0.0118, r=0.0010), S.cyl((0.0118, 0.110, 0.0060), (0.0118, 0.160, 0.0060), 0.0030), S.cyl((0, 0.1520, 0), (0, 0.17, 0), 0.0060))


# ---------------------------------------------------------------- feed cover (game node 'cover')
def build_cover():
    W = 0.0232
    half = [(W, 0.0130), (W, 0.0235), (0.0185, 0.0310), (0.0100, 0.0322)]
    P = S.fillet(half + [(-x, z) for x, z in half[::-1]], [0.0004, 0.003, 0.003, 0.002, 0.002, 0.003, 0.003, 0.0004], 6)
    shell = S.prism(P, 'xz', CV0, CV1, r=0.0016)
    rl = up(U.rail(0.0940, 0.2180), 0.0100)
    ribs = [S.xform(S.cyl((0, y0, 0), (0, y1, 0), 0.0026, r=0.0025), np.array([[1, 0, 0, -sx * 0.0158], [0, 1, 0, 0], [0, 0, 1, -0.0308], [0, 0, 0, 1.0]]))
            for sx in (-1, 1) for y0, y1 in ((0.1010, 0.1500), (0.1600, 0.2150))]
    knuckle = S.SU(0.0025, S.cyl((-0.0138, HNG[0], HNG[1]), (0.0138, HNG[0], HNG[1]), 0.0054, r=0.0006), S.boxr(-0.0138, 0.0138, 0.2280, 0.2400, 0.0190, 0.0262, r=0.0012))
    f = S.SU(0.0016, shell, *ribs)
    f = S.SU(0.0022, f, rl, knuckle)
    hollow = S.boxr(-W + 0.0016, W - 0.0016, CV0 + 0.0030, CV1 - 0.0050, 0.0, 0.0238, r=0.0020)
    cuts = [hollow, S.boxr(-0.05, -0.0150, 0.1100, 0.1800, 0.0, 0.0240, r=0.0016),                      # belt mouth (left)
            S.boxr(0.0150, 0.05, 0.1160, 0.1480, 0.0, 0.0212, r=0.0014),                                 # link exit (right)
            S.cyl((-0.02, HNG[0], HNG[1]), (0.02, HNG[0], HNG[1]), 0.0026)]
    return S.SD(0.0005, f, *cuts)


def build_pawl():                                                                                      # feed pawl rails inside the cover (seen when open)
    f = S.SU(0.0008, S.boxr(-0.0185, 0.0185, 0.1220, 0.1290, 0.0205, 0.0238, r=0.0006), S.boxr(-0.0185, 0.0185, 0.1600, 0.1670, 0.0205, 0.0238, r=0.0006),
             S.boxr(-0.0035, 0.0035, 0.0950, 0.2200, 0.0212, 0.0238, r=0.0006))
    return S.SU(0.0006, f, *[S.boxr(x - 0.0016, x + 0.0016, y0, y0 + 0.007, 0.0185, 0.0215, r=0.0005) for x in (-0.0095, 0.0025) for y0 in (0.1220, 0.1600)])


def build_latch():
    b = [S.boxr(min(sx * 0.0215, sx * 0.0262), max(sx * 0.0215, sx * 0.0262), 0.0890, 0.1010, 0.0150, 0.0225, r=0.0012) for sx in (-1, 1)]
    f = S.U(*b)
    return S.SD(0.0002, f, *[S.boxr(min(sx * 0.0256, sx * 0.03), max(sx * 0.0256, sx * 0.03), 0.09 + 0.0024 * k, 0.0910 + 0.0024 * k, 0.014, 0.023) for sx in (-1, 1) for k in range(5)])


# ---------------------------------------------------------------- belt
CASE = [(0.0, 0.0), (0.0044, 0.0), (0.0048, 0.0004), (0.0048, 0.0011), (0.0041, 0.0014), (0.0041, 0.0021), (0.0048, 0.0028), (0.0047, 0.0345), (0.0033, 0.0385), (0.0033, 0.0445)]
BULLET = [(0.00285, 0.0440), (0.00285, 0.0480), (0.0025, 0.0520), (0.0017, 0.0555), (0.0008, 0.0574), (0.0, 0.0576)]


def frame(s):                                 # belt-local -> gun: local X along the belt, Y = cartridge axis, Z = outward
    x, z, a = belt_at(s); return Matrix.Translation((x, RND_Y, z)) @ Matrix.Rotation(-a, 4, 'Y')


def one_round(bm, M, what):
    if what == 'case': ML.lathe(bm, CASE, 20, M=M, cap0=False, cap1=False)
    elif what == 'bullet': ML.lathe(bm, BULLET, 16, M=M, cap0=False, cap1=False)
    else:                                     # disintegrating link: two bands + one offset band + bridge to the next round
        for y0, y1, dx in ((0.0090, 0.0140, 0.0), (0.0210, 0.0260, 0.0), (0.0148, 0.0202, PITCH)):
            Mb = M @ Matrix.Translation((dx, 0, 0))
            ML.lathe(bm, [(0.0049, y0), (0.0056, y0), (0.0056, y1), (0.0049, y1)], 18, M=Mb, cap0=False, cap1=False)
        ML.box(bm, 0.0010, PITCH - 0.0010, 0.0100, 0.0250, 0.0047, 0.0055, M=M)


def belt(what):
    def b(bm):
        _, Ln = belt_path(); n = int(Ln[-1] / PITCH); off = Ln[-1] - n * PITCH
        for k in range(n + 1):
            if what == 'link' and k == n: continue
            one_round(bm, frame(off + k * PITCH - 0.0110), what) if off + k * PITCH - 0.0110 > 0 else None
    return b


RX = -0.30                                    # the single game round is parked far from the gun for the bake


def single(what):
    return lambda bm: one_round(bm, Matrix.Translation((RX, 0, 0)), what)


# ---------------------------------------------------------------- ammo box (game node 'mag')
def build_box_frame():
    x0, x1, y0, y1 = BX
    top = S.boxr(x0, x1, y0, y1, -0.0640, -0.0385, r=0.0050)
    throat = S.boxr(-0.0500, -0.0235, 0.1060, 0.1880, -0.0480, -0.0270, r=0.0035)
    clip = S.boxr(-0.0090, 0.0090, y1 - 0.0030, y1 + 0.0060, -0.0600, -0.0330, r=0.0020)
    f = S.SU(0.0035, top, throat)
    f = S.SU(0.0018, f, clip)
    cuts = [S.boxr(-0.0465, -0.0275, 0.1100, 0.1840, -0.0620, -0.02, r=0.0015), S.boxr(x0 + 0.003, x1 - 0.003, y0 + 0.003, y1 - 0.003, -0.08, -0.0430, r=0.0030)]
    for k in range(5): cuts.append(S.boxr(0.0328, 0.05, 0.1120 + 0.0150 * k, 0.1200 + 0.0150 * k, -0.0580, -0.0440, r=0.0012))        # moulded side ribs
    for k in range(6): cuts.append(S.boxr(-0.0525, -0.0494, 0.1110 + 0.0125 * k, 0.1160 + 0.0125 * k, -0.0600, -0.0300, r=0.0008))
    return S.SD(0.0007, f, *cuts)


def build_pouch():
    x0, x1, y0, y1 = BX; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = (x1 - x0) / 2 - 0.0012, (y1 - y0) / 2 - 0.0012
    zt, zb = -0.0590, -0.1430
    def f(x, y, z):
        t = np.clip((zt - z) / (zt - zb), 0, 1); b = np.sin(t * math.pi) ** 0.8
        bx, by = hx + 0.0052 * b - 0.0030 * t ** 3, hy + 0.0036 * b - 0.0025 * t ** 3
        u, v = np.arctan2(y - cy, x - cx), z
        fold = 0.0009 * np.sin(z * 210 + 2.1 * np.sin(u * 2 + 0.6)) * np.sin(u * 3 + z * 40) * b + 0.0007 * np.sin(z * 90 + u * 5 + 1.7) * b    # soft drape
        d = S.rrect2d(x, y, cx, cy, bx, by, 0.0120) - fold
        return S.extrude(d, z - (zt + zb) / 2, (zt - zb) / 2, 0.0080) * 0.9
    piping = lambda x, y, z: np.sqrt(np.maximum(0, np.abs(S.rrect2d(x, y, cx, cy, hx + 0.0008, hy + 0.0006, 0.0115))) ** 2 + (z - (zb + 0.0085)) ** 2) - 0.0014      # sewn base seam
    flap = lambda x, y, z: S.extrude(S.rrect2d(y, z, cy, -0.0720, 0.0400, 0.0130, 0.0060), x - cx, hx + 0.0068, 0.0015)
    g = S.SU(0.0012, f, piping)
    return S.SU(0.0010, g, S.I(flap, lambda x, y, z: x * 0 + (cx - x) * 0 + np.maximum(f(x, y, z) - 0.0014, -1)))


def build_strap():                                                                                      # webbing straps + side-release buckle on the left face
    x0, x1, y0, y1 = BX; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; pouch = build_pouch(); fs = []
    for yc in (0.1220, 0.1720):
        fs.append(S.I(S.offset(pouch, 0.0016), lambda x, y, z, yc=yc: np.abs(y - yc) - 0.0095, lambda x, y, z: z + 0.0640))
    f = S.D(S.U(*fs), S.offset(pouch, -0.0010))
    bk = S.U(*[S.SU(0.001, S.boxr(x0 - 0.0098, x0 - 0.0030, yc - 0.0125, yc + 0.0125, -0.1010, -0.0840, r=0.0016)) for yc in (0.1220, 0.1720)])
    bk = S.D(bk, *[S.boxr(x0 - 0.02, x0 - 0.0085, yc - 0.0070, yc + 0.0070, -0.0965, -0.0885, r=0.001) for yc in (0.1220, 0.1720)])
    return S.SU(0.0006, f, bk)


# ---------------------------------------------------------------- barrel group
def build_barrel():
    P = [(0.0, 0.2550), (0.0165, 0.2550), (0.0165, 0.2860), (0.0150, 0.2885), (0.0128, 0.2900), (0.0122, 0.3600), (0.0112, 0.5000), (0.0104, 0.5400), (0.0098, 0.6500), (0.0088, 0.6510), (0.0088, 0.6600), (0.0, 0.6600)]
    b = S.revolve(P, (0, 0, 0), 'y')
    cuts = [S.cyl((0, 0.2, 0), (0, 0.72, 0), 0.0030)]
    for k in range(8):                                                                                 # shallow flutes ahead of the gas block
        a = 2 * math.pi * (k + 0.5) / 8
        cuts.append(S.xform(S.cyl((0, 0.5520, 0), (0, 0.6350, 0), 0.0030, r=0.0028), np.array([[1, 0, 0, -0.0118 * math.cos(a)], [0, 1, 0, 0], [0, 0, 1, -0.0118 * math.sin(a)], [0, 0, 0, 1.0]])))
    for k in range(3): cuts.append(S.D(S.cyl((0, 0.2640 + 0.007 * k, 0), (0, 0.2660 + 0.007 * k, 0), 0.03), S.cyl((0, 0.25, 0), (0, 0.30, 0), 0.0156)))
    return S.SD(0.0005, b, *cuts)


def build_barrel_latch():                                                                               # quick-change lever, left of the collar
    f = S.SU(0.0022, S.boxr(-0.0270, -0.0130, 0.2640, 0.2780, -0.0045, 0.0045, r=0.0014), S.boxr(-0.0305, -0.0245, 0.2660, 0.3030, -0.0062, 0.0062, r=0.0022))
    return S.SD(0.0004, f, *[S.boxr(-0.04, -0.0296, 0.2790 + 0.0038 * k, 0.2806 + 0.0038 * k, -0.01, 0.01) for k in range(6)])


def build_shield():
    y0, y1 = 0.2960, 0.4720
    def tube(x, y, z):
        rho = np.sqrt(x * x + z * z)
        return np.maximum(np.maximum(np.abs(rho - 0.0208) - 0.0007, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2), (-0.0040 - z) * 0.95)
    def holes(x, y, z):
        th = np.arctan2(x, z) * 0.0208; out = 1e3
        for row, tc in enumerate((-0.0215, -0.0072, 0.0072, 0.0215)):
            p = 0.0240; yy = (y - y0 - 0.0120 - (row % 2) * 0.0120); k = np.round(yy / p); k = np.clip(k, 0, 6 if row % 2 == 0 else 5)
            out = np.minimum(out, S.rrect2d(yy - k * p, th, 0.0, tc, 0.0078, 0.0032, 0.0031))
        return np.maximum(out, 0.0150 - np.sqrt(x * x + z * z))
    bands = [S.D(S.I(S.cyl((0, y, 0), (0, y + 0.0080, 0), 0.0226, r=0.0006), lambda x, y_, z: -0.0060 - z), S.cyl((0, 0.2, 0), (0, 0.6, 0), 0.0204)) for y in (y0, y1 - 0.0080)]
    feet = [S.boxr(-0.0022, 0.0022, y, y + 0.0060, 0.0100, 0.0208) for y in (y0 + 0.001, y1 - 0.007)]
    return S.SU(0.0006, S.D(tube, holes), *(bands + feet))


def handle_rod(bm):
    ML.sweep_circle(bm, [(0.0120, 0.2905, 0.0070), (0.0220, 0.2905, 0.0165), (0.0300, 0.2915, 0.0250), (0.0355, 0.2960, 0.0310), (0.0375, 0.3040, 0.0332), (0.0378, 0.3200, 0.0335), (0.0378, 0.4040, 0.0335)], 0.0030, 14)


def build_handle():
    p0, p1 = (0.0378, 0.3140, 0.0335), (0.0378, 0.4080, 0.0335)
    g = S.cyl(p0, p1, 0.0092, r=0.0035)
    f = S.SU(0.0012, g, *[S.cyl((p0[0], y, p0[2]), (p0[0], y + 0.0040, p0[2]), 0.0099, r=0.0012) for y in np.arange(0.3220, 0.4010, 0.0085)])
    col = S.SU(0.0015, S.D(S.cyl((0, 0.2872, 0), (0, 0.2950, 0), 0.0162, r=0.0008), S.cyl((0, 0.28, 0), (0, 0.30, 0), 0.0126)), S.boxr(0.0085, 0.0165, 0.2872, 0.2950, 0.0030, 0.0120, r=0.0012))
    return f, col


def front_hw(bm):                                                                                       # shield clamp screws + front sling loop
    for y in (0.3000, 0.4680):
        for sx in (-1, 1): ML.cyl(bm, (sx * 0.0195, y, -0.0040), (sx * 0.0242, y, -0.0040), 0.0026, 16)
    ML.sweep_circle(bm, [(-0.0140, 0.5120, -0.0150), (-0.0215, 0.5120, -0.0160), (-0.0245, 0.5120, -0.0205), (-0.0245, 0.5120, -0.0300), (-0.0205, 0.5120, -0.0335), (-0.0110, 0.5120, -0.0310)], 0.0016, 10)


def gas_tube(bm):
    ML.lathe(bm, [(GR, 0.2550), (GR, 0.5060)], 32, axis_pt=(0, 0, GZ), cap0=False, cap1=False)


def build_gasblock():
    b = S.cyl((0, 0.5040, 0), (0, 0.5360, 0), 0.0155, r=0.0010); g = S.cyl((0, 0.4980, GZ), (0, 0.5400, GZ), 0.0122, r=0.0012)
    web = S.boxr(-0.0088, 0.0088, 0.5060, 0.5340, GZ, 0.0, r=0.0014)
    tower = S.prism(S.fillet([(0.5080, 0.0100), (0.5320, 0.0100), (0.5290, 0.0340), (0.5160, 0.0340)], [0, 0, 0.002, 0.002], 5), 'yz', -0.0060, 0.0060, r=0.0012)
    f = S.SU(0.0025, b, g, web); f = S.SU(0.0022, f, tower)
    post = S.boxr(-0.0011, 0.0011, 0.5205, 0.5245, 0.0320, 0.0410, r=0.0004)
    f = S.SU(0.0006, f, post, *[S.boxr(min(s * 0.0044, s * 0.0060), max(s * 0.0044, s * 0.0060), 0.5170, 0.5280, 0.0320, 0.0425, r=0.0006) for s in (-1, 1)])
    cuts = [S.cyl((0, 0.49, 0), (0, 0.55, 0), 0.0100), S.cyl((-0.02, 0.5200, 0.0200), (0.02, 0.5200, 0.0200), 0.0035)]
    return S.SD(0.0005, f, *cuts)


def build_regulator():
    f = ML.knurl_sdf((0, 0.5400, GZ), (0, 0.5520, GZ), 0.0104, 14, 0.0010, r=0.0010)
    f = S.SU(0.0010, f, S.boxr(-0.0022, 0.0022, 0.5410, 0.5500, GZ - 0.0170, GZ, r=0.0009))
    return S.SD(0.0003, f, S.boxr(-0.0070, 0.0070, 0.5505, 0.56, GZ - 0.0010, GZ + 0.0010))


def build_hider():
    y0, L_ = 0.6560, MUZZLE_Y - 0.6560
    b = S.revolve([(0.0, 0.0), (0.0108, 0.0), (0.0118, 0.0012), (0.0118, 0.0085), (0.0104, 0.0110), (0.0112, L_ - 0.0090), (0.0132, L_ - 0.0050), (0.0132, L_ - 0.0012), (0.0120, L_), (0.0, L_)], (0, y0, 0), 'y')
    cuts = [S.cyl((0, y0 - 0.01, 0), (0, MUZZLE_Y + 0.01, 0), 0.0050), S.cyl((0, MUZZLE_Y - 0.0250, 0), (0, MUZZLE_Y + 0.01, 0), 0.0078)]
    for k in range(5):                                                                                 # five long ports; the front ring stays closed
        a = math.radians(90 + 72 * k)
        cuts.append(S.xform(S.boxr(0.004, 0.03, y0 + 0.0145, MUZZLE_Y - 0.0090, -0.0022, 0.0022, r=0.0018), np.array([[math.cos(a), 0, math.sin(a), 0], [0, 1, 0, 0], [-math.sin(a), 0, math.cos(a), 0], [0, 0, 0, 1.0]])))
    for sx in (-1, 1): cuts.append(S.boxr(min(sx * 0.0112, sx * 0.02), max(sx * 0.0112, sx * 0.02), y0 + 0.0015, y0 + 0.0080, -0.01, 0.01))
    return S.SD(0.0004, b, *cuts)


# ---------------------------------------------------------------- handguard + bipod
def build_handguard():
    y0, y1 = 0.2640, 0.4120
    P = S.fillet([(0.0205, -0.0050), (0.0245, -0.0110), (0.0245, -0.0330), (0.0150, -0.0490), (-0.0150, -0.0490), (-0.0245, -0.0330), (-0.0245, -0.0110), (-0.0205, -0.0050)],
                 [0.002, 0.004, 0.008, 0.007, 0.007, 0.008, 0.004, 0.002], 6)
    def body(x, y, z):
        t = np.clip((y - (y1 - 0.030)) / 0.030, 0, 1); k = 1 + 0.10 * t * t
        return S.extrude(S.poly2d(x * k, (z + 0.005) * k - 0.005, P), y - (y0 + y1) / 2, (y1 - y0) / 2, 0.0030)
    cuts = [S.cyl((0, y0 - 0.01, 0), (0, y1 + 0.01, 0), 0.0212), S.cyl((0, y0 - 0.01, GZ), (0, y1 + 0.01, GZ), GR + 0.0006)]
    for k in range(8):                                                                                 # deep transverse grip ribs
        yc = y0 + 0.0240 + 0.0145 * k
        cuts.append(S.D(S.I(lambda x, y, z, yc=yc: np.abs(y - yc) - 0.0024, lambda x, y, z: z + 0.0145), S.offset(lambda x, y, z: S.poly2d(x, z, P), -0.0022)))
    for sx in (-1, 1):
        for k in range(3): cuts.append(S.boxr(min(sx * 0.0190, sx * 0.04), max(sx * 0.0190, sx * 0.04), y0 + 0.028 + 0.040 * k, y0 + 0.050 + 0.040 * k, -0.0115, -0.0078, r=0.0016))   # vents
    return S.SD(0.0010, body, *cuts)


BPV = (0.4780, -0.0420)


def build_bipod_mount():
    f = S.SU(0.0030, S.cyl((0, 0.4660, GZ), (0, 0.4900, GZ), 0.0118, r=0.0012), S.boxr(-0.0215, 0.0215, 0.4690, 0.4870, -0.0480, -0.0345, r=0.0025))
    return S.SD(0.0005, f, S.cyl((0, 0.45, GZ), (0, 0.50, GZ), GR), S.boxr(-0.0095, 0.0095, 0.46, 0.4830, -0.055, -0.0375, r=0.0015))


def leg(sx, y): t = (y - BPV[0]) / 0.2; return (sx * (0.0165 - 0.0030 * t), y, -0.0425 + 0.0060 * t)


def build_bipod():
    fs = []
    for sx in (-1, 1):
        up_ = S.D(S.cyl(leg(sx, 0.4760), leg(sx, 0.5850), 0.0066, r=0.0012), *[S.cyl(tuple(np.array(leg(sx, y)) + (sx * 0.0066, 0, 0)), tuple(np.array(leg(sx, y)) + (sx * 0.02, 0, 0)), 0.0017) for y in (0.525, 0.545, 0.565)])
        col = ML.knurl_sdf(leg(sx, 0.5830), leg(sx, 0.5950), 0.0080, 12, 0.0007, r=0.0008)
        low = S.cyl(leg(sx, 0.5900), leg(sx, 0.6600), 0.0046, r=0.0006)
        a = leg(sx, 0.6600); foot = S.boxr(a[0] - 0.0085, a[0] + 0.0085, 0.6560, 0.6640, a[2] - 0.0100, a[2] + 0.0060, r=0.0022)
        fs += [S.SU(0.0015, up_, col, low, foot)]
    return S.U(*fs)


def bipod_hw(bm):
    for sx in (-1, 1): ML.cyl(bm, (sx * 0.0225, BPV[0], BPV[1]), (sx * 0.0090, BPV[0], BPV[1]), 0.0040, 20)


# ---------------------------------------------------------------- stock
STK = S.fillet([(-0.0040, 0.0190), (-0.0850, 0.0150), (-0.1350, 0.0200), (BUTT_Y + 0.0180, 0.0200), (BUTT_Y + 0.0180, -0.1080), (BUTT_Y + 0.0480, -0.1080), (-0.1980, -0.0700), (-0.1300, -0.0560), (-0.0560, -0.0400), (-0.0040, -0.0400)],
               [0.003, 0.05, 0.03, 0.006, 0.010, 0.016, 0.050, 0.060, 0.030, 0.003], 10)


def stk_w(y): return np.interp(y, [BUTT_Y + 0.018, -0.160, -0.060, 0.0], [0.0215, 0.0200, 0.0172, 0.0185])


def build_stock():
    f = lambda x, y, z: S.extrude(S.poly2d(y, z, STK), x, stk_w(y), 0.0070)
    pn = S.fillet([(-0.0650, -0.0290), (-0.0650, 0.0020), (-0.2450, 0.0040), (-0.2450, -0.0860), (-0.2250, -0.0860), (-0.1650, -0.0480)], [0.004, 0.004, 0.004, 0.006, 0.012, 0.030], 6)
    panel = lambda x, y, z: np.maximum(S.poly2d(y, z, pn), (stk_w(y) - 0.0018) - np.abs(x))
    cuts = [panel, S.boxr(-0.05, 0.05, -0.0560, -0.0420, -0.0260, -0.0170, r=0.0030)]                         # flank panels, sling slot
    cuts += [S.boxr(-0.05, 0.05, BUTT_Y + 0.010, -0.2280, 0.0168, 0.03, r=0.0010)]                            # seat of the shoulder rest
    g = S.SD(0.0014, f, *cuts)
    ribs = [S.I(lambda x, y, z, k=k: np.abs((y + z * 0.45) - (-0.090 - 0.0230 * k)) * 0.91 - 0.0022, lambda x, y, z: np.abs(x) - (stk_w(y) - 0.0004), lambda x, y, z: S.poly2d(y, z, pn), lambda x, y, z: 0.012 - np.abs(x)) for k in range(6)]
    return S.SU(0.0008, g, *ribs)                                                                       # slanted stiffening ribs inside the panels


def stock_attr(V):
    a = np.clip((V[:, 1] + 0.250) / 0.02, 0, 1) * np.clip((-0.06 - V[:, 1]) / 0.02, 0, 1) * np.clip((np.abs(V[:, 0]) - 0.012) / 0.003, 0, 1)
    return {'stip': (a * 0.5).astype(np.float32)}


def build_pad():
    f = lambda x, y, z: S.extrude(S.rrect2d(x, z, 0.0, -0.0440, 0.0212, 0.0635, 0.0095), y - (BUTT_Y + 0.0090), 0.0090, 0.0030)
    cuts = [S.boxr(-0.04, 0.04, BUTT_Y - 0.01, BUTT_Y + 0.0016, z - 0.0014, z + 0.0014, r=0.0004) for z in np.arange(0.012, -0.104, -0.0085)]
    return S.SD(0.0005, f, *cuts)


def build_rest():                                                                                       # hinged shoulder rest, folded onto the heel
    pl = S.boxr(-0.0165, 0.0165, BUTT_Y + 0.0060, -0.2300, 0.0174, 0.0208, r=0.0012)
    hinge = S.cyl((-0.0165, BUTT_Y + 0.0060, 0.0205), (0.0165, BUTT_Y + 0.0060, 0.0205), 0.0040, r=0.0006)
    lip = S.boxr(-0.0165, 0.0165, -0.2345, -0.2300, 0.0174, 0.0250, r=0.0012)
    f = S.SU(0.0016, pl, hinge, lip)
    return S.SD(0.0005, f, S.boxr(-0.0095, 0.0095, -0.2720, -0.2450, 0.0, 0.05, r=0.0040))


# ---------------------------------------------------------------- prism sight (square hood, fixed bridge)
OY0, OY1 = 0.0020, 0.0800


def tun(y): return 0.0148 + 0.0030 * np.clip((y - 0.030) / 0.050, 0, 1), 0.0128 + 0.0026 * np.clip((y - 0.030) / 0.050, 0, 1)


def build_optic():
    P = S.fillet([(OY0, OZ - 0.0150), (OY0, OZ + 0.0160), (0.0180, OZ + 0.0195), (0.0600, OZ + 0.0205), (OY1 + 0.0080, OZ + 0.0225), (OY1, OZ - 0.0190), (0.0560, OZ - 0.0215), (0.0120, OZ - 0.0215)],
                 [0.003, 0.004, 0.006, 0.006, 0.002, 0.003, 0.005, 0.005], 6)
    def body(x, y, z):
        w = np.interp(y, [OY0, 0.012, 0.050, 0.080], [0.0185, 0.0200, 0.0205, 0.0235])
        return S.extrude(S.poly2d(y, z, P), x, w, 0.0040)
    turret = S.boxr(-0.0085, 0.0085, 0.0280, 0.0450, OZ + 0.0170, OZ + 0.0268, r=0.0022)
    batt = S.boxr(-0.0300, -0.0170, 0.0220, 0.0560, OZ - 0.0090, OZ + 0.0090, r=0.0032)
    knob = ML.knurl_sdf((0.0190, 0.0370, OZ), (0.0282, 0.0370, OZ), 0.0105, 20, 0.0008, r=0.0010)
    base = S.boxr(-0.0140, 0.0140, 0.0060, 0.0720, 0.0366, OZ - 0.0170, r=0.0015)
    f = S.SU(0.0022, body, turret, batt); f = S.SU(0.0010, f, knob); f = S.SU(0.0022, f, base)
    def tunnel(x, y, z):
        a, b = tun(y); return S.rrect2d(x, z, 0.0, OZ, a, b, 0.0050)
    rail = up(S.U(S.prism(np.array(U.RAIL_P) * np.array([1.012, 1.0]) + np.array([0, 0.0001]), 'xz', -0.02, 0.12), S.boxr(-0.0080, 0.0080, -0.02, 0.12, 0.0180, 0.0246)), 0.0100)
    cuts = [tunnel, rail, S.cyl((0, 0.0365, OZ + 0.0258), (0, 0.0365, OZ + 0.03), 0.0060)]
    cuts += [S.boxr(-0.0320, -0.0292, 0.0270 + 0.005 * k, 0.0290 + 0.005 * k, OZ - 0.0055, OZ + 0.0055, r=0.0004) for k in range(5)]
    cuts += [S.boxr(-0.05, 0.05, 0.0610, 0.0632, OZ + 0.0120, OZ + 0.03), S.boxr(-0.05, 0.05, 0.0660, 0.0682, OZ + 0.0120, OZ + 0.03)]                   # hood grooves
    return S.SD(0.0006, f, *cuts)


def optic_hw(bm):
    for y in (0.0180, 0.0600):
        ML.cyl(bm, (-0.0185, y, 0.0420), (0.0185, y, 0.0420), 0.0032, 18)
        M = Matrix.Translation((0.0185, y, 0.0420)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'); ML.lathe(bm, [(0.0055, -0.0040), (0.0055, 0.0010), (0.0045, 0.0018), (0.0, 0.0018)], 6, M=M, cap0=True, cap1=False)
    ML.cyl(bm, (0, 0.0365, OZ + 0.0255), (0, 0.0365, OZ + 0.0276), 0.0052, 24)


def lens(y, t=0.0010):
    def b(bm):
        a, c = tun(y); P = S.fillet([(-a, -c), (a, -c), (a, c), (-a, c)], 0.0049, 5); top, bot = [], []
        for u, v in P: top.append(bm.verts.new((u, y + t, OZ + v))); bot.append(bm.verts.new((u, y, OZ + v)))
        bm.faces.new(top); bm.faces.new(bot[::-1]); n = len(P)
        for i in range(n): bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    return b


def reticle(bm):                                                                                        # chevron + range ticks (own design)
    y = 0.0600; q = lambda pts: bm.faces.new([bm.verts.new((u, y, OZ + v)) for u, v in pts])
    w, h, t = 0.00170, 0.00170, 0.00042
    q([(0, 0), (w, -h), (w - t * 1.3, -h), (0, -t * 1.9)]); q([(0, 0), (0, -t * 1.9), (-w + t * 1.3, -h), (-w, -h)])
    for k, ww in ((1, 0.00085), (2, 0.0006)): z = -h - 0.0010 * k; q([(-ww, z), (ww, z), (ww, z - 0.00022), (-ww, z - 0.00022)])
    for sx in (-1, 1): q([(sx * 0.0040, -0.00012), (sx * 0.0066, -0.00012), (sx * 0.0066, 0.00012), (sx * 0.0040, 0.00012)])


_h, _c = build_handle()
PARTS = {
    'G_Receiver': dict(f=build_receiver, mat='park', bmin=(-0.0330, -0.0130, -0.0750), bmax=(0.0290, 0.2650, 0.0430), h=0.00030, tris=330000),
    'G_Rivets': dict(mesh=rivets, mat='steelBlk', sharp=60),
    'G_Pins': dict(mesh=controls, mat='steelBlk', bevel=0.0004),
    'G_ChargingHandle': dict(f=build_charge, mat='steelBlk', bmin=(0.0165, 0.1930, -0.0090), bmax=(0.0365, 0.2190, 0.0095), h=0.00014, tris=30000),
    'G_BCG': dict(f=build_bolt, mat='bolt', bmin=(-0.0130, 0.0960, -0.0130), bmax=(0.0130, 0.1580, 0.0130), h=0.00020, tris=30000),
    'G_Cover': dict(f=build_cover, mat='park', bmin=(-0.0250, 0.0845, 0.0110), bmax=(0.0250, 0.2475, 0.0425), h=0.00022, tris=200000, node='cover'),
    'G_CoverPawl': dict(f=build_pawl, mat='bolt', bmin=(-0.0200, 0.0930, 0.0170), bmax=(0.0200, 0.2220, 0.0250), h=0.00020, tris=30000, node='cover'),
    'G_CoverLatch': dict(f=build_latch, mat='steelBlk', bmin=(-0.0280, 0.0870, 0.0135), bmax=(0.0280, 0.1030, 0.0240), h=0.00016, tris=24000, node='cover'),
    'G_BeltCases': dict(mesh=belt('case'), mat='brass', sharp=40, node='herobelt'),
    'G_BeltBullets': dict(mesh=belt('bullet'), mat='copper', sharp=60, node='herobelt'),
    'G_BeltLinks': dict(mesh=belt('link'), mat='link', sharp=40, node='herobelt'),
    'G_RndCase': dict(mesh=single('case'), mat='brass', sharp=40, node='belt', hide=True),
    'G_RndBullet': dict(mesh=single('bullet'), mat='copper', sharp=60, node='belt', hide=True),
    'G_RndLink': dict(mesh=single('link'), mat='link', sharp=40, node='belt', hide=True),
    'G_BoxFrame': dict(f=build_box_frame, mat='olivepoly', bmin=(-0.0535, 0.0960, -0.0670), bmax=(0.0370, 0.2045, -0.0245), h=0.00034, tris=110000, mag=True),
    'G_Pouch': dict(f=build_pouch, mat='canvas', bmin=(-0.0600, 0.0880, -0.1470), bmax=(0.0460, 0.2060, -0.0540), h=0.00042, tris=170000, mag=True),
    'G_PouchStraps': dict(f=build_strap, mat='webbing', bmin=(-0.0620, 0.1060, -0.1500), bmax=(0.0480, 0.1880, -0.0600), h=0.00038, tris=90000, mag=True),
    'G_Barrel': dict(f=build_barrel, mat='steelP', bmin=(-0.0180, 0.2530, -0.0180), bmax=(0.0180, 0.6620, 0.0180), h=0.00030, tris=160000),
    'G_BarrelLatch': dict(f=build_barrel_latch, mat='steelBlk', bmin=(-0.0320, 0.2620, -0.0080), bmax=(-0.0110, 0.3050, 0.0080), h=0.00016, tris=30000),
    'G_Shield': dict(f=build_shield, mat='park', bmin=(-0.0240, 0.2940, -0.0070), bmax=(0.0240, 0.4740, 0.0240), h=0.00020, tris=170000),
    'G_HandleRod': dict(mesh=handle_rod, mat='steelBlk', sharp=60),
    'G_Handle': dict(f=lambda: _h, mat='poly', bmin=(0.0260, 0.3120, 0.0220), bmax=(0.0500, 0.4100, 0.0450), h=0.00022, tris=60000),
    'G_HandleCollar': dict(f=lambda: _c, mat='steelBlk', bmin=(-0.0180, 0.2855, -0.0180), bmax=(0.0185, 0.2965, 0.0180), h=0.00020, tris=24000),
    'G_FrontHW': dict(mesh=front_hw, mat='steelBlk', sharp=50),
    'G_GasTube': dict(mesh=gas_tube, mat='steelP', bevel=0.0003),
    'G_GasBlock': dict(f=build_gasblock, mat='steelP', bmin=(-0.0175, 0.4960, -0.0385), bmax=(0.0175, 0.5420, 0.0440), h=0.00022, tris=90000),
    'G_Regulator': dict(f=build_regulator, mat='steelBlk', bmin=(-0.0120, 0.5385, -0.0430), bmax=(0.0120, 0.5535, -0.0125), h=0.00016, tris=30000),
    'G_Muzzle': dict(f=build_hider, mat='steelP', bmin=(-0.0145, 0.6545, -0.0145), bmax=(0.0145, 0.7065, 0.0145), h=0.00016, tris=90000),
    'G_Handguard': dict(f=build_handguard, mat='poly', bmin=(-0.0265, 0.2620, -0.0510), bmax=(0.0265, 0.4140, -0.0030), h=0.00026, tris=170000),
    'G_BipodMount': dict(f=build_bipod_mount, mat='park', bmin=(-0.0235, 0.4640, -0.0500), bmax=(0.0235, 0.4920, -0.0110), h=0.00022, tris=40000),
    'G_Bipod': dict(f=build_bipod, mat='steelP', bmin=(-0.0270, 0.4730, -0.0540), bmax=(0.0270, 0.6670, -0.0270), h=0.00024, tris=90000),
    'G_BipodHW': dict(mesh=bipod_hw, mat='steelBlk', bevel=0.0004),
    'G_Grip': dict(PG.PARTS['G_Grip'], mat='poly'),
    'G_Trigger': SM.PARTS['G_Trigger'],
    'G_Stock': dict(f=build_stock, mat='poly', bmin=(-0.0240, BUTT_Y + 0.0160, -0.1110), bmax=(0.0240, -0.0020, 0.0230), h=0.00030, tris=190000, attr=stock_attr),
    'G_ButtPad': dict(f=build_pad, mat='rubber', bmin=(-0.0235, BUTT_Y - 0.0020, -0.1100), bmax=(0.0235, BUTT_Y + 0.0200, 0.0220), h=0.00024, tris=60000),
    'G_Rest': dict(f=build_rest, mat='steelBlk', bmin=(-0.0185, BUTT_Y - 0.0010, 0.0150), bmax=(0.0185, -0.2280, 0.0270), h=0.00020, tris=40000),
    'G_OpticBody': dict(f=build_optic, mat='anodOptic', bmin=(-0.0330, 0.0000, 0.0340), bmax=(0.0305, 0.0900, OZ + 0.0290), h=0.00024, tris=200000),
    'G_OpticButtons': dict(mesh=optic_hw, mat='steelBlk', bevel=0.0003),
    'G_LensRear': dict(mesh=lens(0.0070), mat='glass', sharp=30),
    'G_LensFront': dict(mesh=lens(0.0720), mat='glassF', sharp=30),
    'G_Dot': dict(mesh=reticle, mat='dot'),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, MUZZLE_Y - 0.0280, 0), (0, MUZZLE_Y - 0.0270, 0), 0.0060, 24), mat='bore'),
}
