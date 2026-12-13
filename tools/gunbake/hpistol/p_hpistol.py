"""雷式 heavy pistol (original large-calibre single-action-style steel semi-auto). Origin on the bore at the slide rear.
SLIDE (bolt=True -> game 'bolt' node): satin-stainless, tall flat sides, open-top front section that exposes the
ported barrel, rear cocking serrations as wide scallops, rear sight with notch, front post on the barrel shroud.
BARREL: long, three top ports, black nitride. FRAME: black steel with a squared dust cover + one rail slot, rounded
trigger guard with a hooked front, wide beavertail, extended thumb safety, slide stop, mag release; external
spur hammer (checkered); grip frame with textured G10 panels (original chevron/step pattern, own material);
single-stack steel magazine with a thick baseplate."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML

SL = 0.175; SZB, SZT = -0.0110, 0.0235; SW = 0.0145
SIGHT_Z = 0.0310
BY1 = MUZZLE_Y
T = GRIP_TOP; AX = GRIP_AX; FW = GRIP_FWD


def local(x, y, z):
    py, pz = y - T[1], z - T[2]
    return x, py * FW[1] + pz * FW[2], py * AX[1] + pz * AX[2]


def build_slide():
    half = [(0.0125, SZB), (SW, SZB + 0.0025), (SW, 0.0170), (0.0120, SZT), (0.0080, SZT + 0.0008)]
    P = half + [(-x, z) for x, z in half[::-1]]
    body = S.prism(S.fillet(P, [0.0006, 0.0008, 0.003, 0.002, 0.002] * 2, 5), 'xz', 0.0, SL, r=0.0010)
    rs = S.boxr(-0.0095, 0.0095, 0.0050, 0.0200, SZT - 0.002, 0.0345, r=0.0015)
    f = S.SU(0.0020, body, rs)
    cuts = [S.boxr(-0.0018, 0.0018, 0.0, 0.03, SIGHT_Z, 0.05),
            S.cyl((0, 0.01, 0), (0, SL + 0.01, 0), 0.0098),
            S.boxr(-0.0120, 0.0120, -0.01, SL + 0.01, -0.03, SZB + 0.0060),
            S.boxr(-0.0098, 0.0098, 0.0950, SL + 0.01, 0.0, 0.05, r=0.0030),                  # open top over the ported barrel
            S.prism(S.fillet([(0.0480, 0.0020), (0.0880, 0.0020), (0.0880, 0.0300), (0.0480, 0.0300)], 0.0020, 4), 'yz', 0.0010, 0.03)]
    for k in range(6):                                                                     # rear scallop serrations
        yc = 0.010 + 0.0052 * k
        for sx in (-1, 1): cuts.append(S.cyl((sx * 0.0190, yc, -0.006), (sx * 0.0190, yc, 0.020), 0.0055))
    return S.SD(0.0005, f, *cuts)


def build_barrel():
    b = S.U(S.cyl((0, 0.012, 0), (0, BY1, 0), 0.0092, r=0.0008), S.boxr(-0.0080, 0.0080, 0.040, 0.095, 0.0, 0.0115, r=0.0015))
    fs = S.boxr(-0.0016, 0.0016, BY1 - 0.016, BY1 - 0.004, 0.0060, SIGHT_Z, r=0.0006)       # front post on the barrel shroud
    shroud = S.boxr(-0.0040, 0.0040, BY1 - 0.020, BY1, 0.0050, 0.0120, r=0.0015)
    f = S.SU(0.0012, b, shroud, fs)
    cuts = [S.cyl((0, 0.0, 0), (0, BY1 + 0.01, 0), 0.0055)]
    for k in range(3): cuts.append(S.boxr(-0.0032, 0.0032, 0.120 + 0.016 * k, 0.130 + 0.016 * k, 0.002, 0.02, r=0.0025))
    return S.SD(0.0004, f, *cuts)


FRAME_P = S.fillet([(-0.0060, SZB), (0.1700, SZB), (0.1700, -0.0250), (0.1620, -0.0280), (0.1000, -0.0280), (0.1020, -0.0520),
                    (0.0960, -0.0590), (0.0580, -0.0590), (0.0440, -0.0420), (0.0300, -0.0280), (-0.0060, -0.0280)],
                   [0, 0, 0.002, 0.003, 0.003, 0.005, 0.008, 0.008, 0.006, 0.004, 0.003], 6)
GUARD_H = S.fillet([(0.0930, -0.0300), (0.0940, -0.0510), (0.0900, -0.0550), (0.0600, -0.0550), (0.0500, -0.0430), (0.0500, -0.0300)],
                   [0, 0.004, 0.005, 0.008, 0.005, 0], 6)
GP = S.fillet([(0.0170, -0.0060), (0.0175, 0.1000), (0.0195, 0.1080), (-0.0250, 0.1080), (-0.0240, 0.1000), (-0.0250, 0.0300), (-0.0220, -0.0060)],
              [0.002, 0.01, 0.003, 0.003, 0.01, 0.02, 0.002], 8)


def ghw(w): return 0.0118 + 0.0008 * np.clip((w - 0.096) / 0.012, 0, 1)


def build_frame():
    body = S.prism(FRAME_P, 'yz', -0.0128, 0.0128, r=0.0014)
    grip = lambda x, y, z: (lambda l: S.extrude(S.poly2d(l[1], l[2], GP), l[0], ghw(l[2]), 0.0035))(local(x, y, z))
    beaver = S.prism(S.fillet([(-0.0040, -0.0090), (-0.0300, -0.0120), (-0.0330, -0.0175), (-0.0250, -0.0230), (-0.0040, -0.0260)],
                              [0, 0.006, 0.004, 0.006, 0], 6), 'yz', -0.0145, 0.0145, r=0.0040)
    f = S.SU(0.0040, body, grip)
    f = S.SU(0.0030, f, beaver)
    def mw(x, y, z):
        lx, u, w = local(x, y, z)
        return S.extrude(S.rrect2d(lx, u, 0.0, -0.0030, 0.0072, 0.0175, 0.003), w - 0.110, 0.010)
    cuts = [S.prism(GUARD_H, 'yz', -0.03, 0.03), mw,
            S.boxr(-0.0120, 0.0120, -0.01, 0.18, SZB - 0.002, SZB + 0.0005),
            S.boxr(-0.0035, 0.0035, 0.0520, 0.0640, -0.0340, -0.0240),
            S.boxr(-0.03, 0.03, 0.1480, 0.1532, -0.0300, -0.0250),
            S.boxr(-0.0050, 0.0050, -0.0120, 0.0020, -0.0030, 0.03)]                          # hammer slot
    for sx in (-1, 1):                                                                     # panel seats on the grip
        def seat(x, y, z, sx=sx):
            lx, u, w = local(x, y, z)
            return np.maximum(S.rrect2d(u, w, -0.0030, 0.0550, 0.0175, 0.0440, 0.006), (ghw(w) - 0.0016) - sx * lx)
        cuts.append(seat)
    for k in range(5):                                                                     # front-strap grooves
        def g(x, y, z, k=k):
            lx, u, w = local(x, y, z)
            return np.maximum(np.abs(w - (0.030 + 0.014 * k)) - 0.0010, 0.0160 - u)
        cuts.append(g)
    return S.SD(0.0005, f, *cuts)


def build_panels():
    def panel(x, y, z):
        lx, u, w = local(x, y, z)
        d = S.rrect2d(u, w, -0.0030, 0.0550, 0.0170, 0.0435, 0.0055)
        return S.extrude(d, np.abs(lx) - (ghw(w) - 0.0016 + 0.0012), 0.0013, 0.0006)
    def pattern(x, y, z):                                                                  # original pattern: stepped chevrons
        lx, u, w = local(x, y, z)
        v = w + np.abs(u + 0.0030) * 0.55
        g = np.abs(np.mod(v, 0.0042) - 0.0021) - 0.00055
        return np.maximum(g, (ghw(w) - 0.0016 + 0.0020) - np.abs(lx))
    screws = lambda x, y, z: np.maximum(np.minimum(*[S.rrect2d(*local(x, y, z)[1:], -0.003, wc, 0.0026, 0.0026, 0.0026) for wc in (0.020, 0.090)]),
                                        (ghw(local(x, y, z)[2]) - 0.0016 + 0.0020) - np.abs(x))
    return S.SD(0.0002, panel, pattern, screws)


def build_controls():
    hammer = S.prism(S.fillet([(-0.0020, 0.0000), (-0.0100, 0.0040), (-0.0185, 0.0250), (-0.0140, 0.0290), (-0.0060, 0.0170), (0.0010, 0.0080)],
                              [0, 0.003, 0.004, 0.003, 0.004, 0], 6), 'yz', -0.0042, 0.0042, r=0.0012)
    safe = S.prism(S.fillet([(-0.0020, -0.0120), (0.0260, -0.0140), (0.0280, -0.0165), (0.0020, -0.0175)], 0.0012, 4), 'yz', -0.0160, -0.0128, r=0.0006)
    safe_r = S.prism(S.fillet([(-0.0020, -0.0120), (0.0180, -0.0135), (0.0185, -0.0160), (0.0020, -0.0172)], 0.0012, 4), 'yz', 0.0128, 0.0152, r=0.0006)
    stop = S.prism(S.fillet([(0.0700, -0.0130), (0.1000, -0.0130), (0.1010, -0.0180), (0.0740, -0.0190)], 0.0012, 4), 'yz', -0.0152, -0.0128, r=0.0005)
    rel = S.cyl((-0.0140, 0.0420, -0.0330), (-0.0118, 0.0420, -0.0330), 0.0038, r=0.0006)
    pins = S.U(*[S.cyl((-0.0132, y, z), (0.0132, y, z), 0.0014, r=0.0002) for y, z in ((0.0580, -0.0200), (-0.0060, 0.0020), (0.0860, -0.0160))])
    f = S.U(hammer, safe, safe_r, stop, rel, pins)
    cuts = [S.boxr(-0.03, 0.03, -0.0200 + 0.0016 * i, -0.0192 + 0.0016 * i, 0.020, 0.04) for i in range(5)]   # hammer spur checkering
    return S.SD(0.0002, f, *cuts)


def build_trigger():
    return S.prism(S.fillet([(0.0640, -0.0290), (0.0645, -0.0470), (0.0625, -0.0490), (0.0585, -0.0490), (0.0590, -0.0290)],
                            [0, 0.0015, 0.0010, 0.0015, 0], 4), 'yz', -0.0045, 0.0045, r=0.0010)


def build_mag():
    def m(x, y, z):
        lx, u, w = local(x, y, z)
        body = S.extrude(S.rrect2d(lx, u, 0.0, -0.0030, 0.0068, 0.0165, 0.0025), w - 0.0560, 0.0480)
        base = S.extrude(S.rrect2d(lx, u, 0.0, -0.0010, 0.0098, 0.0200, 0.0040), w - 0.1100, 0.0040, 0.0015)
        return np.minimum(body, base)
    return m


PARTS = {
    'G_Slide': dict(f=build_slide, mat='stainless', bmin=(-0.0165, -0.002, -0.0125), bmax=(0.0165, SL + 0.002, 0.0360), h=0.00013, tris=240000, bolt=True),
    'G_Barrel': dict(f=build_barrel, mat='steelP', bmin=(-0.0105, 0.010, -0.0105), bmax=(0.0105, BY1 + 0.002, 0.0320), h=0.00011, tris=120000),
    'G_Lower': dict(f=build_frame, mat='anod', bmin=(-0.0165, -0.0380, -0.1450), bmax=(0.0165, 0.1720, -0.0080), h=0.00019, tris=320000),
    'G_GripPanels': dict(f=build_panels, mat='g10', bmin=(-0.0160, -0.0400, -0.1350), bmax=(0.0160, 0.0400, -0.0150), h=0.00010, tris=120000),
    'G_Controls': dict(f=build_controls, mat='steelBlk', bmin=(-0.0170, -0.0220, -0.0400), bmax=(0.0170, 0.1050, 0.0320), h=0.00008, tris=90000),
    'G_Trigger': dict(f=build_trigger, mat='steelBlk', bmin=(-0.0050, 0.0560, -0.0510), bmax=(0.0050, 0.0670, -0.0270), h=0.00006, tris=30000),
    'G_Magazine': dict(f=build_mag, mat='steelBlk', bmin=(-0.0115, -0.0380, -0.1400), bmax=(0.0115, 0.0450, -0.0200), h=0.00012, tris=60000, mag=True),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, BY1 - 0.012, 0), (0, BY1 - 0.011, 0), 0.0058, 24), mat='bore'),
}
