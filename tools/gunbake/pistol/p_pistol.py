"""隼式 pistol (original polymer-frame striker design). Origin on the bore at the slide rear face.
SLIDE (tag bolt=True -> separate 'bolt' node in the game export, moves back on each shot / locks back on empty):
black nitride slide with front + rear angled serrations, optics cut covered by a plate (2 screws), ejection port,
plain rear sight with notch and a front post. FRAME: dark grey polymer with dust-cover accessory rail (2 slots),
squared trigger guard, 18-deg grip with stippled panels, palm swell, small beavertail, flared magwell; slide stop,
takedown lever, mag release, flat-face trigger with safety blade; barrel with hood; flush 17-round magazine."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML

SL = MUZZLE_Y                              # slide length 186 mm
SZB, SZT = -0.0095, 0.0205                 # slide bottom / top
SW = 0.0128
SIGHT_Z = 0.0265                           # sight line (rear notch bottom = front post top)
T = GRIP_TOP; AX = GRIP_AX; FW = GRIP_FWD


def local(x, y, z):
    py, pz = y - T[1], z - T[2]
    return x, py * FW[1] + pz * FW[2], py * AX[1] + pz * AX[2]


def slide_sec():
    half = [(0.0100, SZB), (0.0122, SZB + 0.0020), (SW, 0.0000), (SW, 0.0120), (0.0112, 0.0180), (0.0075, SZT)]
    P = half + [(-x, z) for x, z in half[::-1]]
    R = [0.0006, 0.001, 0.001, 0.002, 0.004, 0.002]; return S.fillet(P, R + R[::-1], 5)


def build_slide():
    body = S.prism(slide_sec(), 'xz', 0.0, SL, r=0.0012)
    body = S.SI(0.0012, body, lambda x, y, z: (y - SL) + np.maximum(z - 0.0100, 0.0) * 0.45)       # chamfered nose
    rs = S.boxr(-0.0080, 0.0080, 0.0100, 0.0240, SZT - 0.002, 0.0290, r=0.0012)            # rear sight
    fs = S.boxr(-0.0016, 0.0016, 0.1660, 0.1760, SZT - 0.002, SIGHT_Z, r=0.0006)          # front post
    f = S.SU(0.0018, body, rs, fs)
    cuts = [S.boxr(-0.0016, 0.0016, 0.0050, 0.0300, SIGHT_Z, 0.04),                       # rear notch
            S.cyl((0, 0.02, 0), (0, SL + 0.01, 0), 0.0068),                                 # barrel channel
            S.boxr(-0.0105, 0.0105, -0.01, SL + 0.01, -0.03, SZB + 0.0055),                 # frame rails channel
            S.boxr(-0.0090, 0.0090, 0.0300, 0.0750, SZT - 0.0016, 0.04, r=0.0018),          # optics cut (plate sits in it)
            S.prism(S.fillet([(0.0560, 0.0020), (0.0920, 0.0020), (0.0920, 0.0300), (0.0560, 0.0300)], 0.0015, 4), 'yz', 0.0010, 0.03)]   # ejection port
    for y0, n in ((0.012, 7), (0.136, 5)):                                                 # angled serrations, both sides
        for k in range(n):
            yc = y0 + 0.0042 * k
            for sx in (-1, 1):
                cuts.append(S.xform(S.boxr(sx * SW - 0.0007, sx * SW + 0.0007, -0.00075, 0.00075, -0.004, 0.017), S.rot_x(-8, about=(0, 0, 0)) @
                                    np.array([[1, 0, 0, 0], [0, 1, 0, -yc], [0, 0, 1, 0], [0, 0, 0, 1.0]])))
    return S.SD(0.0004, f, *cuts)


def build_plate():
    f = S.boxr(-0.0088, 0.0088, 0.0302, 0.0748, SZT - 0.0016, SZT + 0.0002, r=0.0012)
    cuts = [S.cyl((0, y, SZT - 0.004), (0, y, SZT + 0.01), 0.0012) for y in (0.036, 0.069)]
    return S.SD(0.0003, f, *cuts)


def plate_screws(bm):
    for y in (0.036, 0.069): ML.lathe(bm, [(0.0, SZT - 0.0005), (0.0020, SZT - 0.0005), (0.0020, SZT), (0.0, SZT + 0.0003)], 16, axis='Z', axis_pt=(0, y, 0))


def barrel(bm):
    ML.lathe(bm, [(0.0062, 0.020), (0.0062, SL - 0.0005), (0.0035, SL - 0.0005)], 40, cap0=False, cap1=False)
    ML.box(bm, -0.0072, 0.0072, 0.040, 0.092, 0.0010, 0.0098)                              # barrel hood (seen in the port)


FRAME_P = S.fillet([(-0.0040, SZB), (0.1830, SZB), (0.1830, -0.0210), (0.1760, -0.0240), (0.0980, -0.0240), (0.0985, -0.0490),
                    (0.0930, -0.0540), (0.0560, -0.0540), (0.0420, -0.0380), (0.0300, -0.0240), (-0.0060, -0.0240),
                    (-0.0170, -0.0150), (-0.0150, -0.0105)],
                   [0, 0, 0.002, 0.003, 0.003, 0.004, 0.006, 0.006, 0.006, 0.004, 0.003, 0.004, 0.002], 6)
GUARD_H = S.fillet([(0.0910, -0.0260), (0.0910, -0.0470), (0.0870, -0.0505), (0.0560, -0.0505), (0.0480, -0.0400), (0.0480, -0.0260)],
                   [0, 0.003, 0.004, 0.006, 0.004, 0], 6)
GP = S.fillet([(0.0190, -0.0060), (0.0205, 0.0400), (0.0200, 0.1020), (0.0235, 0.1100), (-0.0270, 0.1100), (-0.0260, 0.1020),
               (-0.0270, 0.0500), (-0.0235, 0.0100), (-0.0220, -0.0060)], [0.002, 0.03, 0.01, 0.003, 0.003, 0.01, 0.04, 0.02, 0.002], 8)


def ghw(w): return 0.0130 + 0.0010 * np.clip((w - 0.094) / 0.012, 0, 1)


def grip_f(x, y, z):
    lx, u, w = local(x, y, z)
    return S.extrude(S.poly2d(u, w, GP), lx, ghw(w), np.minimum(0.0065, ghw(w) - 0.0005))


def build_frame():
    body = S.prism(FRAME_P, 'yz', -0.0118, 0.0118, r=0.0016)
    f = S.SU(0.0040, body, grip_f)
    def mw(x, y, z):                                                                        # magwell opening at the base
        lx, u, w = local(x, y, z)
        return S.extrude(S.rrect2d(lx, u, 0.0, -0.0020, 0.0108, 0.0182, 0.004), w - 0.110, 0.012)
    def panels(x, y, z):                                                                    # 0.4 mm recessed stipple panels
        lx, u, w = local(x, y, z)
        return np.maximum(S.rrect2d(u, w, -0.0025, 0.0560, 0.0165, 0.0380, 0.004), (ghw(w) - 0.0004) - np.abs(lx))
    def thumb(x, y, z):                                                                     # recessed stippled thumb rests above the guard
        return np.maximum(S.rrect2d(y, z, 0.0760, -0.0185, 0.0150, 0.0040, 0.0025), 0.0114 - np.abs(x))
    cuts = [S.prism(GUARD_H, 'yz', -0.03, 0.03), mw, panels, thumb,
            S.boxr(-0.0105, 0.0105, -0.01, 0.19, SZB - 0.002, SZB + 0.0005),
            S.boxr(-0.0035, 0.0035, 0.0500, 0.0620, -0.0300, -0.0200)]                       # trigger slot
    for yc in (0.1500, 0.1660):                                                             # rail cross-slots
        cuts.append(S.boxr(-0.03, 0.03, yc - 0.0026, yc + 0.0026, -0.0250, -0.0212))
    for sx in (-1, 1): cuts.append(S.boxr(sx * 0.0118 - 0.0005, sx * 0.0118 + 0.0005, 0.110, 0.180, -0.0215, -0.0205))   # rail grooves
    return S.SD(0.0006, f, *cuts)


def frame_attr(V):
    x, u, w = local(V[:, 0], V[:, 1], V[:, 2])
    side = (S.rrect2d(u, w, -0.0025, 0.0560, 0.0165, 0.0380, 0.004) < 0.0002) & (np.abs(x) > ghw(w) - 0.0014)
    front = (u > 0.0185) & (w > 0.035) & (w < 0.098)
    back = (u < -0.0235) & (w > 0.030) & (w < 0.098)
    thumb = (S.rrect2d(V[:, 1], V[:, 2], 0.0760, -0.0185, 0.0150, 0.0040, 0.0025) < 0.0002) & (np.abs(V[:, 0]) > 0.0105)
    return {'stip': (side | front | back | thumb).astype(np.float32)}


def build_controls():
    stop = S.prism(S.fillet([(0.0420, -0.0105), (0.0720, -0.0105), (0.0740, -0.0150), (0.0460, -0.0165)], 0.0012, 4), 'yz', -0.0136, -0.0116, r=0.0005)
    stop_k = S.cyl((-0.0136, 0.0650, -0.0130), (-0.0116, 0.0650, -0.0130), 0.0024, r=0.0004)
    take = S.prism(S.fillet([(0.0840, -0.0130), (0.0920, -0.0130), (0.0920, -0.0175), (0.0840, -0.0175)], 0.0010, 4), 'yz', -0.0130, 0.0130, r=0.0005)
    rel = S.prism(S.fillet([(0.0400, -0.0270), (0.0470, -0.0270), (0.0470, -0.0350), (0.0400, -0.0350)], 0.0012, 4), 'yz', -0.0134, -0.0110, r=0.0006)
    pins = S.U(*[S.cyl((-0.0122, y, z), (0.0122, y, z), 0.0013, r=0.0002) for y, z in ((0.0560, -0.0160), (0.0320, -0.0180))])
    f = S.U(S.SU(0.0008, stop, stop_k), take, rel, pins)
    cuts = [S.boxr(-0.03, -0.0132, 0.0400, 0.0470, z - 0.0003, z + 0.0003) for z in (-0.0290, -0.0310, -0.0330)]
    cuts += [S.boxr(-0.03, -0.0133, 0.0580 + 0.0018 * i, 0.0586 + 0.0018 * i, -0.0170, -0.0100) for i in range(5)]   # slide-stop serrations
    cuts += [S.boxr(-0.03, 0.03, 0.0870, 0.0876, -0.0180, -0.0125)]                                                    # takedown lever ridge
    return S.SD(0.0002, f, *cuts)


def build_trigger():
    blade = S.prism(S.fillet([(0.0600, -0.0250), (0.0590, -0.0460), (0.0570, -0.0470), (0.0545, -0.0460), (0.0548, -0.0250)],
                             [0, 0.0015, 0.0008, 0.0015, 0], 4), 'yz', -0.0032, 0.0032, r=0.0010)
    safe = S.prism(S.fillet([(0.0585, -0.0300), (0.0585, -0.0420), (0.0565, -0.0420), (0.0565, -0.0300)], 0.0005, 3), 'yz', -0.0008, 0.0008, r=0.0003)
    return S.U(S.D(blade, S.boxr(-0.0010, 0.0010, 0.0540, 0.0620, -0.0440, -0.0290)), S.xform(safe, np.array([[1, 0, 0, 0], [0, 1, 0, 0.0018], [0, 0, 1, 0], [0, 0, 0, 1.0]])))


def build_mag():
    def m(x, y, z):
        lx, u, w = local(x, y, z)
        body = S.extrude(S.rrect2d(lx, u, 0.0, -0.0020, 0.0100, 0.0160, 0.0030), w - 0.0560, 0.0490)
        base = S.extrude(S.rrect2d(lx, u, 0.0, -0.0020, 0.0106, 0.0178, 0.0040), w - 0.1075, 0.0028, 0.0012)
        return np.minimum(body, base)
    return m


PARTS = {
    'G_Slide': dict(f=build_slide, mat='slide', bmin=(-0.0145, -0.002, -0.0110), bmax=(0.0145, SL + 0.002, 0.0300), h=0.00013, tris=260000, bolt=True),
    'G_OpticPlate': dict(f=build_plate, mat='slide', bmin=(-0.0100, 0.0290, SZT - 0.0030), bmax=(0.0100, 0.0760, SZT + 0.0015), h=0.00006, tris=30000, bolt=True),
    'G_PlateScrews': dict(mesh=plate_screws, mat='steelBlk', bolt=True),
    'G_Barrel': dict(mesh=barrel, mat='steelP', bevel=0.0003),
    'G_Lower': dict(f=build_frame, mat='framepoly', bmin=(-0.0160, -0.0420, -0.1450), bmax=(0.0160, 0.1850, -0.0060), h=0.00019, tris=330000, attr=frame_attr),
    'G_Controls': dict(f=build_controls, mat='steelBlk', bmin=(-0.0145, 0.0280, -0.0370), bmax=(0.0145, 0.0950, -0.0090), h=0.00006, tris=60000),
    'G_Trigger': dict(f=build_trigger, mat='framepoly', bmin=(-0.0040, 0.0520, -0.0490), bmax=(0.0040, 0.0640, -0.0230), h=0.00006, tris=30000),
    'G_Magazine': dict(f=build_mag, mat='magpoly', bmin=(-0.0125, -0.0350, -0.1350), bmax=(0.0125, 0.0450, -0.0200), h=0.00012, tris=60000, mag=True),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, SL - 0.012, 0), (0, SL - 0.011, 0), 0.0045, 24), mat='bore'),
}
