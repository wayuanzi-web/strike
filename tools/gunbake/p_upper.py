"""Upper receiver group: forged flat-top upper with integral Picatinny rail, forward-assist housing, case
deflector, hinge knuckles; open ejection-port cover (hinge rod, coil spring, latch pin); forward-assist plunger;
charging handle with latch; bolt-carrier group visible through the port."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML

RAIL_P = [(0.0080, 0.0190), (0.0080, 0.0244), (0.0106, 0.0270), (0.0106, 0.0274), (0.0078, 0.0302),
          (-0.0078, 0.0302), (-0.0106, 0.0274), (-0.0106, 0.0270), (-0.0080, 0.0244), (-0.0080, 0.0190)]
SLOT_Y0 = 0.0062


def rail(y0, y1, slots=True, k=0.0004):
    body = S.prism(S.fillet(RAIL_P, [0, 0.0003, 0.0003, 0.0003, 0.0004, 0.0004, 0.0003, 0.0003, 0.0003, 0], 3), 'xz', y0, y1, r=0.0004)
    if not slots: return body
    cuts = []
    yc = SLOT_Y0
    while yc - 0.0026 < y1 - 0.0030:
        if yc - 0.0026 > y0 + 0.0025:
            cuts.append(S.boxr(-0.02, 0.02, yc - 0.00262, yc + 0.00262, 0.0272, 0.04))
        yc += 0.0100
    return S.SD(k, body, *cuts)


def upper_body():
    half = [(0.0114, SEAM_Z), (0.0114, -0.0140), (UP_B, -0.0100), (UP_B, 0.0012), (UP_W, 0.0068), (UP_W, 0.0158), (0.0082, 0.0194)]
    P = half + [(-x, z) for x, z in half[::-1]]
    R = [0.0004, 0.002, 0.004, 0.004, 0.004, 0.0025, 0.001]; R = R + R[::-1]
    return S.prism(S.fillet(P, R, 6), 'xz', 0.0, 0.1760, r=0.0007)


def fa_dir():
    d = FA1 - FA0; return d / np.linalg.norm(d)


def build_upper():
    body = upper_body()
    rl = rail(0.0004, 0.1756)
    snout = S.cyl((0, 0.1700, 0), (0, 0.1885, 0), 0.0166, r=0.0004)
    fa0 = FA0 + np.array([0, 0, 0.002]); fa1 = FA1 + np.array([0, 0, 0.002])
    fah = S.cyl(fa0, fa0 + (fa1 - fa0) * 0.80, 0.0079, r=0.0010)
    defl = S.prism(S.fillet([(0.0120, 0.0545), (0.0120, 0.0772), (0.0226, 0.0740), (0.0214, 0.0648)], [0, 0, 0.0016, 0.0030], 6),
                   'xy', -0.0108, 0.0032, r=0.0016)
    knk = S.U(S.cyl((HINGE[0], 0.0712, HINGE[1]), (HINGE[0], 0.0764, HINGE[1]), 0.0024, r=0.0004),
              S.cyl((HINGE[0], 0.1336, HINGE[1]), (HINGE[0], 0.1388, HINGE[1]), 0.0024, r=0.0004))
    solid = S.SU(0.0012, body, rl)
    solid = S.U(solid, snout)
    solid = S.SU(0.0018, solid, fah)
    solid = S.SU(0.0042, solid, defl)
    solid = S.SU(0.0016, solid, knk)
    P = S.fillet([(PORT[0], PORT[2]), (PORT[1], PORT[2]), (PORT[1], PORT[3]), (PORT[0], PORT[3])], 0.0020, 6)
    cuts = [S.prism(P, 'yz', 0.006, 0.03),
            S.cyl((0, -0.02, 0), (0, 0.1950, 0), CARRIER_R),
            S.boxr(-0.0058, 0.0058, -0.01, 0.034, 0.0146, 0.0226),                     # charging-handle channel
            S.boxr(-0.0105, 0.0105, 0.0960, 0.1700, SEAM_Z - 0.01, -0.0080),            # magazine opening
            S.cyl(fa0 + (fa1 - fa0) * 0.30, fa1 + (fa1 - fa0) * 0.3, 0.0051),           # plunger bore
            S.cyl((HINGE[0], 0.060, HINGE[1]), (HINGE[0], 0.150, HINGE[1]), 0.0010),
            S.boxr(0.008, 0.03, 0.0765, 0.1335, HINGE[1] - 0.004, PORT[2] + 0.0004),    # cover clearance between knuckles
            ]
    for k in range(5):     # thread relief rings on the snout (under the barrel nut, visible in the gap)
        cuts.append(S.D(S.cyl((0, 0.1760 + 0.0022 * k, 0), (0, 0.1768 + 0.0022 * k, 0), 0.0190), S.cyl((0, 0.17, 0), (0, 0.19, 0), 0.0160)))
    return S.SD(0.0006, solid, *cuts)


def dust_cover_closed():
    line = [(HINGE[0] + 0.0008, HINGE[1] + 0.0012), (0.0151, -0.0085), (0.0153, -0.0030), (0.0152, 0.0025), (0.0142, 0.0070), (0.0128, 0.0090)]
    L = np.array(line); nrm = []
    for i in range(len(L)):
        a = L[max(i - 1, 0)]; b = L[min(i + 1, len(L) - 1)]; t = b - a; t /= np.linalg.norm(t); nrm.append(np.array([t[1], -t[0]]))
    outer = [p + n * 0.0005 for p, n in zip(L, nrm)]; inner = [p - n * 0.0005 for p, n in zip(L, nrm)]
    P = np.array(outer + inner[::-1])
    plate = S.prism(P, 'xz', 0.0772, 0.1328, r=0.0004)
    rib = S.cyl((0.0153, 0.0830, -0.0020), (0.0153, 0.1270, -0.0020), 0.0011, r=0.0005)
    lip = S.U(S.cyl((HINGE[0], 0.0768, HINGE[1]), (HINGE[0], 0.0950, HINGE[1]), 0.0019, r=0.0003),
              S.cyl((HINGE[0], 0.1150, HINGE[1]), (HINGE[0], 0.1332, HINGE[1]), 0.0019, r=0.0003))
    latch = S.cyl((0.0144, 0.1265, 0.0058), (0.0112, 0.1265, 0.0058), 0.0016, r=0.0004)
    f = S.SU(0.0012, plate, rib, lip, latch)
    return S.D(f, S.cyl((HINGE[0], 0.07, HINGE[1]), (HINGE[0], 0.14, HINGE[1]), 0.0010))


COVER_OPEN = 158.0
def build_cover():
    return S.xform(dust_cover_closed(), S.rot_y(COVER_OPEN, about=(HINGE[0], 0, HINGE[1])))


def build_fa_knob():
    fa0 = FA0 + np.array([0, 0, 0.002]); fa1 = FA1 + np.array([0, 0, 0.002]); d = fa_dir()
    p0 = fa0 + (fa1 - fa0) * 0.78; p1 = fa1 + d * 0.0045
    knob = ML.knurl_sdf(p0, p1, 0.0080, 20, 0.00055, r=0.0006)
    shaft = S.cyl(fa0 + (fa1 - fa0) * 0.35, p0 + d * 0.001, 0.0048)
    face = S.cyl(p1 - d * 0.0006, p1 + d * 0.0003, 0.0068, r=0.0004)
    return S.SU(0.0005, S.U(knob, shaft), face)


def build_ch():
    P = [(-0.0055, 0.0000), (0.0055, 0.0000), (0.0055, -0.0052), (0.0188, -0.0058), (0.0214, -0.0088), (0.0210, -0.0148),
         (0.0186, -0.0174), (-0.0186, -0.0174), (-0.0252, -0.0160), (-0.0292, -0.0122), (-0.0280, -0.0078), (-0.0055, -0.0052)]
    R = [0, 0, 0.0015, 0.0030, 0.0030, 0.0025, 0.0025, 0.0025, 0.0040, 0.0035, 0.0030, 0.0015]
    T = S.prism(S.fillet(P, R, 6), 'xy', 0.0150, 0.0250, r=0.0010)
    shaft = S.boxr(-0.0052, 0.0052, -0.002, 0.034, 0.0152, 0.0212, r=0.0005)
    f = S.U(T, shaft)
    cuts = [S.boxr(-0.0128, -0.0124, -0.03, 0.0, 0.0, 0.04)]                      # latch parting line
    for i in range(5):                                                            # latch grip serrations
        cuts.append(S.cyl((-0.0290 + 0.0026 * i, -0.0190, 0.0258), (-0.0290 + 0.0026 * i, -0.0040, 0.0258), 0.0008))
    for sx in (-1, 1):                                                            # finger scallops under the wings
        cuts.append(S.cyl((sx * 0.0145, -0.030, 0.0118), (sx * 0.0145, 0.0, 0.0118), 0.0042))
    return S.SD(0.0004, f, *cuts)


def build_bcg():
    car = S.cyl((0, 0.0040, 0), (0, 0.1060, 0), 0.0121, r=0.0010)
    bolt = S.cyl((0, 0.1000, 0), (0, 0.1300, 0), 0.0076, r=0.0006)
    ex = S.xform(S.boxr(-0.0022, 0.0022, 0.1040, 0.1290, 0.0062, 0.0086, r=0.0006), S.rot_y(-55))
    f = S.U(car, bolt, ex)
    cuts = []
    for yc in (0.0870, 0.0950):                                                   # exhaust vents on the right side
        cuts.append(S.cyl((0.006, yc, -0.0005), (0.02, yc, -0.0005), 0.0016))
    cuts.append(S.boxr(0.0098, 0.02, 0.0400, 0.0700, -0.0060, 0.0060, r=0.0004))    # forward-assist notch flat
    for k in range(10):
        cuts.append(S.boxr(0.0090, 0.02, 0.0420 + 0.0028 * k, 0.0432 + 0.0028 * k, -0.0050, 0.0050))
    return S.SD(0.0003, f, *cuts)


PARTS = {
    'G_Upper': dict(f=build_upper, mat='anod', bmin=(-0.022, -0.002, -0.017), bmax=(0.030, 0.190, 0.031), h=0.00022, tris=400000),
    'G_DustCover': dict(f=build_cover, mat='anod', bmin=(0.010, 0.075, -0.036), bmax=(0.024, 0.135, -0.008), h=0.00012, tris=60000),
    'G_FAKnob': dict(f=build_fa_knob, mat='steelP', bmin=(0.008, 0.024, -0.008), bmax=(0.036, 0.064, 0.022), h=0.00012, tris=60000),
    'G_ChargingHandle': dict(f=build_ch, mat='anod', bmin=(-0.031, -0.019, 0.013), bmax=(0.023, 0.035, 0.027), h=0.00015, tris=60000),
    'G_BCG': dict(f=build_bcg, mat='bolt', bmin=(-0.013, 0.003, -0.013), bmax=(0.013, 0.131, 0.013), h=0.0002, tris=80000),
    'G_HingeRod': dict(mesh=lambda bm: ML.cyl(bm, (HINGE[0], 0.0700, HINGE[1]), (HINGE[0], 0.1400, HINGE[1]), 0.0009, 16), mat='steelP', bevel=0.0002),
    'G_HingeClip': dict(mesh=lambda bm: ML.cyl(bm, (HINGE[0], 0.1393, HINGE[1]), (HINGE[0], 0.1400, HINGE[1]), 0.0016, 20), mat='steelP', bevel=0.0001),
    'G_CoverSpring': dict(mesh=lambda bm: ML.helix(bm, (HINGE[0], 0.0960, HINGE[1]), 0.0180, 0.00135, 0.00035, 18), mat='steelP'),
}
