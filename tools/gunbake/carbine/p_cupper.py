"""嵐式 carbine upper: monolithic upper (receiver + round handguard + continuous rail in one forging), slab sides with a
raised reinforcement rib, compact flush forward-assist in a low fairing, rounded case deflector, ribbed port cover
(open), ambidextrous charging handle; bolt carrier (piston type: no gas key, solid striker face) visible in the port."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_upper as U                     # rifle kit: rail(), RAIL_P, hinge/cover helpers

FAC = np.array([0.0128, 0.0680, 0.0010]); FAD = np.array([0.55, -0.83, 0.10]); FAD = FAD / np.linalg.norm(FAD)


def body():
    half = [(0.0114, SEAM_Z), (0.0114, -0.0138), (0.0136, -0.0112), (0.0136, 0.0006), (0.0122, 0.0040), (0.0122, 0.0150), (0.0084, 0.0194)]
    P = half + [(-x, z) for x, z in half[::-1]]
    R = [0.0004, 0.0012, 0.0018, 0.0018, 0.0010, 0.0030, 0.0012]; R = R + R[::-1]
    return S.prism(S.fillet(P, R, 6), 'xz', 0.0, 0.1780, r=0.0006)


def build_upper():
    b = body()
    rl = U.rail(0.0004, HG_Y1 - 0.0004)
    tube = S.cyl((0, 0.1640, 0), (0, HG_Y1, 0), HG_R, r=0.0012)
    # raised reinforcement rib along both flats, running out into the handguard
    ribs = S.U(*[S.prism(S.fillet([(0.012, 0.0045), (0.205, 0.0045), (0.218, 0.0025), (0.218, 0.0005), (0.012, 0.0005)], 0.0012, 4),
                         'yz', sx * 0.0118 if sx > 0 else -0.0144, 0.0144 if sx > 0 else -0.0118, r=0.0004) for sx in (-1, 1)])
    fai = S.cyl(FAC - FAD * 0.006, FAC + FAD * 0.0085, 0.0062, r=0.0012)                     # flush forward-assist fairing
    defl = S.prism(S.fillet([(0.0120, 0.0585), (0.0120, 0.0768), (0.0185, 0.0748), (0.0195, 0.0680), (0.0172, 0.0612)], [0, 0, 0.0018, 0.003, 0.003], 6),
                   'xy', -0.0095, 0.0030, r=0.0015)
    knk = S.U(S.cyl((HINGE[0], 0.0712, HINGE[1]), (HINGE[0], 0.0764, HINGE[1]), 0.0024, r=0.0004),
              S.cyl((HINGE[0], 0.1336, HINGE[1]), (HINGE[0], 0.1388, HINGE[1]), 0.0024, r=0.0004))
    qd = S.U(*[S.cyl((sx * 0.0160, 0.335, -0.004), (sx * 0.0198, 0.335, -0.004), 0.0072, r=0.0006) for sx in (-1, 1)])
    f = S.SU(0.0010, b, rl)
    f = S.SU(0.0060, f, tube)
    f = S.SU(0.0010, f, ribs)
    f = S.SU(0.0020, f, fai, defl)
    f = S.SU(0.0014, f, knk, qd)
    P = S.fillet([(PORT[0], PORT[2]), (PORT[1], PORT[2]), (PORT[1], PORT[3]), (PORT[0], PORT[3])], 0.0026, 6)
    cuts = [S.prism(P, 'yz', 0.006, 0.03),
            S.cyl((0, -0.02, 0), (0, 0.170, 0), CARRIER_R), S.cyl((0, 0.15, 0), (0, HG_Y1 + 0.01, 0), HG_RI),
            S.boxr(-0.0058, 0.0058, -0.01, 0.034, 0.0146, 0.0226),
            S.boxr(-0.0105, 0.0105, 0.0960, 0.1700, SEAM_Z - 0.01, -0.0080),
            S.cyl(FAC, FAC + FAD * 0.03, 0.0042),
            S.cyl((HINGE[0], 0.060, HINGE[1]), (HINGE[0], 0.150, HINGE[1]), 0.0010),
            S.boxr(0.008, 0.03, 0.0765, 0.1335, HINGE[1] - 0.004, PORT[2] + 0.0004)]
    # handguard: M-LOK slots at 3/9 and 6 o'clock, round vents on the upper diagonals (different look from the rifle's ovals)
    for k in range(4):
        yc = 0.212 + 0.034 * k
        for phi in (0, 180):
            cuts.append(S.xform(lambda x, y, z, yc=yc: S.extrude(S.rrect2d(y, z, yc, 0.0, 0.0130, 0.0035, 0.0012), x - 0.022, 0.008), S.rot_y(phi)))
        if k in (1, 2): cuts.append(S.xform(lambda x, y, z, yc=yc: S.extrude(S.rrect2d(y, x, yc, 0.0, 0.0130, 0.0035, 0.0012), -z - 0.022, 0.008), np.eye(4)))
    for k in range(9):
        yc = 0.200 + 0.0175 * k
        for phi in (40, -40):
            a = math.radians(phi); d = np.array([math.sin(a), 0, math.cos(a)])
            cuts.append(S.cyl(d * 0.010, d * 0.030, 0.0026) if False else S.cyl(np.array([0, yc, 0]) + d * 0.010, np.array([0, yc, 0]) + d * 0.030, 0.0026))
    for sx in (-1, 1): cuts.append(S.cyl((sx * 0.012, 0.335, -0.004), (sx * 0.03, 0.335, -0.004), 0.00478))
    cuts.append(S.D(S.cyl((0, HG_Y1 - 0.0016, 0), (0, HG_Y1 + 0.01, 0), 0.03), S.cyl((0, HG_Y1 - 0.01, 0), (0, HG_Y1 + 0.02, 0), HG_R - 0.0010)))   # front step
    return S.SD(0.0006, f, *cuts)


def build_cover():
    base = U.dust_cover_closed()
    grooves = S.U(*[S.boxr(0.0145, 0.03, 0.0840, 0.1260, z - 0.00035, z + 0.00035) for z in (-0.0062, -0.0042, 0.0042)])
    return S.xform(S.SD(0.0002, base, grooves), S.rot_y(U.COVER_OPEN, about=(HINGE[0], 0, HINGE[1])))


def build_fa():
    """flush round plunger with a dished face and a single grip groove."""
    p0 = FAC + FAD * 0.004; p1 = FAC + FAD * 0.0105
    b = S.cyl(p0, p1, 0.0040, r=0.0008)
    dish = S.cyl(p1 - FAD * 0.0004, p1 + FAD * 0.01, 0.0030)
    ring = S.D(S.cyl(p1 - FAD * 0.0030, p1 - FAD * 0.0022, 0.01), S.cyl(p0 - FAD, p1 + FAD, 0.0036))
    return S.SD(0.0003, b, dish, ring)


def build_ch():
    """ambidextrous charging handle: symmetric wide wings, both latch tabs serrated."""
    P = [(-0.0055, 0.0000), (0.0055, 0.0000), (0.0055, -0.0050), (0.0200, -0.0066), (0.0262, -0.0105), (0.0262, -0.0150),
         (0.0185, -0.0178), (-0.0185, -0.0178), (-0.0262, -0.0150), (-0.0262, -0.0105), (-0.0200, -0.0066), (-0.0055, -0.0050)]
    R = [0, 0, 0.0015, 0.004, 0.003, 0.003, 0.004, 0.004, 0.003, 0.003, 0.004, 0.0015]
    T = S.prism(S.fillet(P, R, 6), 'xy', 0.0150, 0.0245, r=0.0010)
    shaft = S.boxr(-0.0052, 0.0052, -0.002, 0.034, 0.0152, 0.0212, r=0.0005)
    cuts = [S.boxr(sx * 0.0128 - 0.0002, sx * 0.0128 + 0.0002, -0.03, 0.0, 0.0, 0.04) for sx in (-1, 1)]
    for sx in (-1, 1):
        for i in range(4):
            x = sx * (0.0250 - 0.0024 * i); cuts.append(S.cyl((x, -0.0185, 0.0253), (x, -0.0060, 0.0253), 0.0007))
    return S.SD(0.0004, S.U(T, shaft), *cuts)


def build_bcg():
    car = S.cyl((0, 0.0040, 0), (0, 0.1060, 0), 0.0121, r=0.0010)
    bolt = S.cyl((0, 0.1000, 0), (0, 0.1300, 0), 0.0076, r=0.0006)
    strike = S.boxr(-0.0030, 0.0030, 0.020, 0.090, 0.0100, 0.0132, r=0.0008)                 # piston striker pad on top (no gas key)
    f = S.U(car, bolt, strike)
    cuts = [S.boxr(0.0098, 0.02, 0.0400, 0.0700, -0.0060, 0.0060, r=0.0004)]
    for k in range(10): cuts.append(S.boxr(0.0090, 0.02, 0.0420 + 0.0028 * k, 0.0432 + 0.0028 * k, -0.0050, 0.0050))
    for k in range(3): cuts.append(S.cyl((0.003, 0.060 + 0.012 * k, -0.013), (0.003, 0.060 + 0.012 * k, -0.006), 0.0018))
    return S.SD(0.0003, f, *cuts)


PARTS = {
    'G_Upper': dict(f=build_upper, mat='anod', bmin=(-0.0225, -0.002, -0.0200), bmax=(0.0300, HG_Y1 + 0.001, 0.031), h=0.00022, tris=700000),
    'G_DustCover': dict(f=build_cover, mat='anodCover', bmin=(0.010, 0.075, -0.036), bmax=(0.024, 0.135, -0.008), h=0.00012, tris=60000),
    'G_FAKnob': dict(f=build_fa, mat='steelP', bmin=(0.010, 0.052, -0.006), bmax=(0.028, 0.080, 0.010), h=0.0001, tris=30000),
    'G_ChargingHandle': dict(f=build_ch, mat='anod', bmin=(-0.028, -0.019, 0.013), bmax=(0.028, 0.035, 0.027), h=0.00015, tris=60000),
    'G_BCG': dict(f=build_bcg, mat='bolt', bmin=(-0.013, 0.003, -0.014), bmax=(0.013, 0.131, 0.014), h=0.0002, tris=80000),
    'G_HingeRod': U.PARTS['G_HingeRod'], 'G_HingeClip': U.PARTS['G_HingeClip'], 'G_CoverSpring': U.PARTS['G_CoverSpring'],
    'G_HGQDInserts': dict(mesh=lambda bm: [ML.lathe(bm, [(0.0043, 0.0), (0.00478, 0.0), (0.00478, 0.0040), (0.0043, 0.0040)], 32, axis='X',
                                                   axis_pt=(0.0160 if sx > 0 else -0.0200, 0.335, -0.004), cap0=False, cap1=False) for sx in (-1, 1)], mat='steelP'),
}
