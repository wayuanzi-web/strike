"""Free-float M-LOK handguard (integral top rail, M-LOK slots, lightening ovals, QD sockets, split rear clamp with
two cap screws), notched barrel nut visible in the gap to the upper."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
from p_upper import rail

HG_APO = 0.0200; HG_IN = 0.0168


def octa(apo, rc):
    R = apo / math.cos(math.radians(22.5))
    P = [(R * math.cos(math.radians(22.5 + 45 * k)), R * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    return S.fillet(P, rc, 8)


def slot(phi, yc, L=0.032, W=0.0070, rc=0.0013):
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    def f(x, y, z):
        w = x * c + z * s; v = -x * s + z * c
        return S.extrude(S.rrect2d(y, v, yc, 0.0, L / 2, W / 2, rc), w - 0.022, 0.008)
    return f


QD_Y = 0.4535
SLOTS_Y = [0.2165 + 0.040 * k for k in range(6)]


def build_hg():
    outer = S.prism(octa(HG_APO, 0.0062), 'xz', HG_Y0, HG_Y1, r=0.0010)
    rl = rail(HG_Y0 + 0.0005, HG_Y1 - 0.0004)
    clamp = S.boxr(-0.0105, 0.0105, HG_Y0, HG_Y0 + 0.0255, -0.0245, -0.012, r=0.0030)
    qd = S.U(*[S.cyl((sx * 0.0180, QD_Y, -0.0010), (sx * 0.0212, QD_Y, -0.0010), 0.0080, r=0.0006) for sx in (-1, 1)])
    f = S.SU(0.0015, outer, rl)
    f = S.SU(0.0040, f, clamp)
    f = S.SU(0.0012, f, qd)
    cuts = [S.cyl((0, HG_Y0 - 0.01, 0), (0, HG_Y1 + 0.01, 0), HG_IN)]
    for k, yc in enumerate(SLOTS_Y):
        cuts += [slot(0, yc), slot(180, yc)]
        if k >= 1: cuts.append(slot(-90, yc))
        if k % 2 == 1: cuts += [slot(-45, yc, L=0.024), slot(-135, yc, L=0.024)]
    for k in range(5):
        yc = 0.2365 + 0.040 * k
        cuts += [slot(45, yc, L=0.016, W=0.0060, rc=0.0029), slot(135, yc, L=0.016, W=0.0060, rc=0.0029)]
    cuts.append(S.boxr(-0.0007, 0.0007, HG_Y0 - 0.01, HG_Y0 + 0.0262, -0.04, -0.010))             # clamp split
    for yc in (HG_Y0 + 0.0065, HG_Y0 + 0.0185):                                                  # screw bores + counterbores
        cuts.append(S.cyl((-0.03, yc, -0.0190), (0.0115, yc, -0.0190), 0.0021))
        cuts.append(S.cyl((-0.03, yc, -0.0190), (-0.0058, yc, -0.0190), 0.0037))
        cuts.append(S.cyl((0.0070, yc, -0.0190), (0.03, yc, -0.0190), 0.0040))                  # nut pocket right
    for sx in (-1, 1):
        cuts.append(S.cyl((sx * 0.0150, QD_Y, -0.0010), (sx * 0.030, QD_Y, -0.0010), 0.00478))
    return S.SD(0.0005, f, *cuts)


def build_nut():
    f = S.D(S.cyl((0, 0.1768, 0), (0, 0.2060, 0), 0.0178, r=0.0006), S.cyl((0, 0.16, 0), (0, 0.22, 0), 0.0130))
    cuts = []
    for k in range(16):
        cuts.append(S.xform(S.boxr(-0.0011, 0.0011, 0.170, 0.1830, 0.0162, 0.03), S.rot_y(360.0 * k / 16)))
    return S.SD(0.0003, f, *cuts)


def screw_head(p, axis, rhead=0.0034, hl=0.0036, hexr=0.0013):
    """socket-head cap screw head, axis = direction the head faces (outward)."""
    p = np.asarray(p, float); d = np.asarray(axis, float)
    body = S.cyl(p - d * hl, p, rhead, r=0.0004)
    return S.D(body, ML.hex_socket(p, d, hexr, 0.0022))


def build_screws():
    fs = []
    for yc in (HG_Y0 + 0.0065, HG_Y0 + 0.0185):
        fs.append(screw_head((-0.0098, yc, -0.0190), (-1, 0, 0), hl=0.0034))
        fs.append(S.cyl((-0.0090, yc, -0.0190), (0.0090, yc, -0.0190), 0.0019))
        fs.append(S.D(S.cyl((0.0075, yc, -0.0190), (0.0100, yc, -0.0190), 0.0036, r=0.0003), S.cyl((0.006, yc, -0.0190), (0.02, yc, -0.0190), 0.0019)))
    return S.U(*fs)


def build_qdcups():
    fs = []
    for sx in (-1, 1):
        fs.append(S.D(S.cyl((sx * 0.0150, QD_Y, -0.0010), (sx * 0.0196, QD_Y, -0.0010), 0.00478),
                      S.cyl((sx * 0.0170, QD_Y, -0.0010), (sx * 0.0210, QD_Y, -0.0010), 0.00395)))
        fs.append(S.cyl((sx * 0.0150, QD_Y, -0.0010), (sx * 0.0168, QD_Y, -0.0010), 0.0045))
    return S.U(*fs)


PARTS = {
    'G_Handguard': dict(f=build_hg, mat='anodHG', bmin=(-0.0235, HG_Y0 - 0.001, -0.0255), bmax=(0.0235, HG_Y1 + 0.001, 0.0310), h=0.00024, tris=600000),
    'G_BarrelNut': dict(f=build_nut, mat='steelP', bmin=(-0.019, 0.176, -0.019), bmax=(0.019, 0.207, 0.019), h=0.0002, tris=60000),
    'G_HGScrews': dict(f=build_screws, mat='steelBlk', bmin=(-0.013, HG_Y0, -0.024), bmax=(0.011, HG_Y0 + 0.025, -0.014), h=0.0001, tris=50000),
    'G_HGQDInserts': dict(f=build_qdcups, mat='steelP', bmin=(-0.022, QD_Y - 0.006, -0.007), bmax=(0.022, QD_Y + 0.006, 0.005), h=0.0001, tris=40000),
}
