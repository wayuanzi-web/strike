"""鷲式 sniper chassis (olive-drab cerakoted aluminium): central action bed cradling the round action, integral trigger
guard and flared magazine well, long free-float forend (flat sides, rounded belly) with M-LOK slots and QD sockets,
stock adapter block at the rear; full-length black Picatinny scope rail (separate part)."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_upper as U
import p_lower as L

W2 = 0.0225


def bottom(y):
    return np.interp(y, [-0.032, 0.000, 0.030, 0.105, 0.108, 0.186, 0.189, 0.215, HG_Y1], [-0.030, -0.038, -0.046, -0.046, -0.046, -0.046, -0.038, -0.036, FE[1]])


def build_chassis():
    def bed(x, y, z):
        top = np.where(y < 0.0, 0.004, -0.007)                                            # low walls: the round action shows
        return np.maximum(np.maximum(bottom(y) - z, z - top), np.maximum(np.abs(x) - W2, np.abs(y - 0.0915) - 0.1235))
    def fe(x, y, z):
        zc = (FE[1] + FE[2]) / 2; hz = (FE[2] - FE[1]) / 2
        d = S.rrect2d(x, z, 0.0, zc, FE[0], hz, 0.0080)
        return S.extrude(d, y - (0.200 + HG_Y1) / 2, (HG_Y1 - 0.200) / 2, 0.0010)
    def mw(x, y, z):                                         # flared magwell
        t = np.clip((-0.046 - z) / 0.012, 0, 1)
        d = S.rrect2d(x, y, 0.0, (MW[0] + MW[1]) / 2, 0.0175 + 0.0022 * t, (MW[1] - MW[0]) / 2 + 0.0050 + 0.0020 * t, 0.004)
        return S.extrude(d, z - (-0.052), 0.008, 0.0012)
    go, gi = L.guard2d()
    guard = S.D(S.prism(go, 'yz', -0.0052, 0.0052, r=0.0018), S.prism(gi, 'yz', -0.02, 0.02))
    adapt = S.boxr(-0.0190, 0.0190, -0.0560, -0.0300, -0.0320, 0.0080, r=0.0030)
    f = S.SU(0.0030, bed, fe)
    f = S.SU(0.0030, f, mw, guard)
    f = S.SU(0.0025, f, adapt)
    cuts = [S.cyl((0, -0.06, 0), (0, 0.232, 0), RCV_R + 0.0004),                         # action bedding
            S.cyl((0, 0.205, 0), (0, HG_Y1 + 0.01, 0), 0.0182),                            # free-float channel
            S.boxr(-0.0140, 0.0140, MW[0], MW[1], -0.08, -0.012, r=0.0025),                # magazine well
            S.boxr(-0.0036, 0.0036, 0.0555, 0.0835, -0.058, -0.030, r=0.0006),             # trigger slot
            S.boxr(-0.0105, 0.0105, MW[1] + 0.003, MW[1] + 0.016, -0.050, -0.040, r=0.003),  # mag release cut-out
            S.cyl((-0.03, -0.044, -0.012), (0.03, -0.044, -0.012), 0.0030),
            S.boxr(0.0140, 0.04, -0.004, 0.036, -0.032, 0.02, r=0.0030)]                   # bolt-handle cut-out (handle down)                # stock hinge pin bore
    for k in range(6):                                                                     # M-LOK both sides
        yc = 0.262 + 0.052 * k
        for sx in (-1, 1):
            cuts.append(lambda x, y, z, yc=yc, sx=sx: S.extrude(S.rrect2d(y, z, yc, -0.0095, 0.0160, 0.0035, 0.0012), sx * x - 0.022, 0.0078))
        if k in (1, 2, 4):
            cuts.append(lambda x, y, z, yc=yc: S.extrude(S.rrect2d(y, x, yc, 0.0, 0.0160, 0.0035, 0.0012), z - FE[1], 0.0045))
    for k in range(5):                                                                     # lightening ovals on the upper flanks
        yc = 0.288 + 0.052 * k
        for sx in (-1, 1):
            cuts.append(lambda x, y, z, yc=yc, sx=sx: S.extrude(S.rrect2d(y, z, yc, 0.0060, 0.0090, 0.0030, 0.0029), sx * x - 0.022, 0.0078))
    for sx in (-1, 1): cuts.append(S.cyl((sx * 0.018, 0.555, -0.012), (sx * 0.03, 0.555, -0.012), 0.00478))  # QD sockets
    # side relief pockets on the action bed
    for sx in (-1, 1):
        P = S.fillet([(0.100, -0.032), (0.195, -0.032), (0.195, -0.006), (0.100, -0.006)], 0.004, 5)
        cuts.append(S.prism(P, 'yz', sx * (W2 - 0.0008) if sx > 0 else -0.04, 0.04 if sx > 0 else -(W2 - 0.0008)))
    return S.SD(0.0006, f, *cuts)


def build_rail():
    return U.rail(-0.0300, HG_Y1 - 0.004)


def build_railbase():
    """riser block between the round action and the rail (part of the scope base) + forend rail seat."""
    a = S.boxr(-0.0080, 0.0080, -0.0300, 0.2150, 0.0100, 0.0195, r=0.0010)
    b = S.boxr(-0.0080, 0.0080, 0.2150, HG_Y1 - 0.004, FE[2] - 0.001, 0.0195, r=0.0010)
    f = S.SU(0.0015, a, b)
    cuts = [S.boxr(0.0060, 0.02, 0.1020, 0.1680, 0.0090, 0.0160)]                          # clearance above the port
    return S.SD(0.0004, f, *cuts)


def screws(bm):
    for yc in (0.235, 0.575):
        for sx in (-1, 1):
            ML.lathe(bm, [(0.0, 0.0), (0.0030, 0.0), (0.0030, sx * 0.0018), (0.0020, sx * 0.0024), (0.0, sx * 0.0024)], 20, axis='X',
                     axis_pt=(sx * (FE[0] - 0.0004), yc, 0.004))


PARTS = {
    'G_Chassis': dict(f=build_chassis, mat='odc', bmin=(-0.0265, -0.0600, -0.0760), bmax=(0.0265, HG_Y1 + 0.002, 0.0180), h=0.00032, tris=700000),
    'G_Rail': dict(f=build_rail, mat='anod', bmin=(-0.0115, -0.0320, 0.0180), bmax=(0.0115, HG_Y1, 0.0310), h=0.00022, tris=300000),
    'G_RailBase': dict(f=build_railbase, mat='anod', bmin=(-0.0095, -0.0320, 0.0080), bmax=(0.0095, HG_Y1, 0.0205), h=0.00022, tris=60000),
    'G_ChassisScrews': dict(mesh=screws, mat='steelBlk', bevel=0.0002),
}
