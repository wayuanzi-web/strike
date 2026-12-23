"""Lower receiver (forged 7075 look): body, flared magwell, integrated trigger guard, buffer tower, grip boss,
mag-release fence, bolt-catch ears, pin bosses, recessed magwell panels. All in one SDF with forged fillets."""
import math
import numpy as np
import sdf as S
from spec import *


def magwell_outer(x, y, z):
    t = np.clip((-0.0595 - z) / 0.0110, 0.0, 1.0); e = t * t * (3 - 2 * t) * 0.6 + t * t * 0.4
    hx = MW_W + 0.0024 * e
    y0 = 0.0925 - 0.0022 * e; y1 = 0.1738 + 0.0016 * e
    r = 0.0030 + 0.0012 * e
    d2 = S.rrect2d(x, y, 0.0, (y0 + y1) / 2, hx, (y1 - y0) / 2, r)
    zc, hz = (-0.0205 + -0.0705) / 2, (0.0705 - 0.0205) / 2
    return S.extrude(d2, z - zc, hz, 0.0011)


def magwell_cavity(x, y, z):
    t = np.clip((z - (-0.0675)) / -0.0040, 0.0, 1.0)          # 4 mm funnel at the mouth
    hx = 0.0122 + 0.0026 * t
    y0 = 0.1000 - 0.0030 * t; y1 = 0.1670 + 0.0024 * t
    d2 = S.rrect2d(x, y, 0.0, (y0 + y1) / 2, hx, (y1 - y0) / 2, 0.0030 + 0.002 * t)
    return S.extrude(d2, z - (-0.0475), 0.0325, 0.0)


def body2d():
    P = [(-0.0065, SEAM_Z), (0.1756, SEAM_Z), (0.1782, -0.0220), (0.1768, -0.0318), (0.1730, -0.0350),
         (0.0930, -0.0350), (0.0930, -0.0466), (0.0500, -0.0466), (0.0487, -0.0492), (0.0028, -0.0306),
         (-0.0030, -0.0272), (-0.0065, -0.0215)]
    R = [0.0007, 0.0007, 0.0030, 0.0040, 0.0, 0.0, 0.0, 0.0010, 0.0, 0.0030, 0.0040, 0.0025]
    return S.fillet(P, R, 6)


def guard2d():
    outer = S.fillet([(0.0960, -0.0440), (0.0960, -0.0630), (0.0890, -0.0712), (0.0600, -0.0712), (0.0505, -0.0672),
                      (0.0455, -0.0560), (0.0455, -0.0440)], [0, 0.004, 0.006, 0.010, 0.010, 0.004, 0], 8)
    inner = S.fillet([(0.0890, -0.0420), (0.0890, -0.0600), (0.0845, -0.0648), (0.0625, -0.0648), (0.0555, -0.0618),
                      (0.0528, -0.0420)], [0, 0.0035, 0.006, 0.008, 0.008, 0], 8)
    return outer, inner


def build():
    body = S.prism(body2d(), 'yz', -LO_W, LO_W, r=0.0007)
    mw = magwell_outer
    go, gi = guard2d()
    guard = S.D(S.prism(go, 'yz', -0.0050, 0.0050, r=0.0018), S.prism(gi, 'yz', -0.02, 0.02, r=0.0))
    tower = S.cyl((0, -0.0150 + 0.0019, BZ), (0, 0.0002, BZ), 0.0178, r=0.0012)
    tower = S.D(tower, S.boxr(-0.03, 0.03, -0.0005, 0.03, SEAM_Z, 0.03))
    # magazine-release fence (right): raised pad, button pocket bored through it -> a fence ring
    fence = S.prism(S.fillet([(0.0915, -0.0478), (0.1118, -0.0478), (0.1128, -0.0312), (0.1015, -0.0268), (0.0915, -0.0300)],
                             [0.002, 0.004, 0.005, 0.006, 0.003], 8), 'yz', LO_W, MW_W + 0.0021, r=0.0008)
    # bolt-catch ears (left)
    ears = S.U(S.prism(S.fillet([(0.0985, -0.0385), (0.1035, -0.0385), (0.1035, -0.0170), (0.0985, -0.0170)], 0.0012, 4), 'yz', -MW_W - 0.0016, -LO_W + 0.001, r=0.0005),
               S.prism(S.fillet([(0.1150, -0.0385), (0.1200, -0.0385), (0.1200, -0.0170), (0.1150, -0.0170)], 0.0012, 4), 'yz', -MW_W - 0.0016, -LO_W + 0.001, r=0.0005))
    bosses = S.U(*[S.cyl((sx * (LO_W - 0.001), y, z), (sx * (LO_W + 0.0007), y, z), 0.0058, r=0.0004)
                   for (y, z) in (TAKEDOWN, PIVOT) for sx in (-1, 1)])
    solid = S.SU(0.0040, body, mw)
    solid = S.SU(0.0035, solid, guard)
    solid = S.SU(0.0030, solid, tower)
    solid = S.SU(0.0015, solid, fence)
    solid = S.SU(0.0012, solid, ears, bosses)
    cuts = []
    cuts.append(magwell_cavity)
    cuts.append(S.cyl((0, -0.03, BZ), (0, 0.004, BZ), 0.0149))                               # receiver-extension thread bore
    cuts.append(S.boxr(-0.0036, 0.0036, 0.0555, 0.0835, -0.054, -0.030, r=0.0006))             # trigger slot
    cuts.append(S.boxr(-0.0090, 0.0090, 0.004, 0.090, -0.040, -0.010, r=0.002))               # fire-control pocket (open top)
    cuts.append(S.cyl((LO_W - 0.003, MAGREL[0], MAGREL[1]), (0.03, MAGREL[0], MAGREL[1]), 0.0059))   # mag-release pocket
    cuts.append(S.boxr(-0.03, -0.0105, 0.1035, 0.1150, -0.0400, -0.0165, r=0.0004))           # bolt-catch slot between ears
    for sx in (-1, 1):   # shallow forged panels on the magwell flats
        y0 = 0.1150 if sx > 0 else 0.1225
        P = S.fillet([(y0, -0.0640), (0.1665, -0.0640), (0.1665, -0.0365), (y0, -0.0365)], 0.0035, 6)
        cuts.append(S.prism(P, 'yz', sx * (MW_W - 0.00035) if sx > 0 else -0.03, 0.03 if sx > 0 else -(MW_W - 0.00035)))
    for (y, z, r) in (SELECTOR + (0.0049,), HAMMER + (0.0024,), TRIGPIN + (0.0024,), TAKEDOWN + (0.0031,), PIVOT + (0.0031,)):
        cuts.append(S.cyl((-0.03, y, z), (0.03, y, z), r))
    cuts.append(S.cyl((-0.03, BCATCH[0], BCATCH[1] - 0.0080), (-LO_W + 0.002, BCATCH[0], BCATCH[1] - 0.0080), 0.0015))   # catch pin
    solid = S.SD(0.0007, solid, *cuts)
    return solid


PARTS = {
    'G_Lower': dict(f=build, mat='anodL', bmin=(-0.019, -0.0170, -0.0735), bmax=(0.019, 0.1820, 0.0160), h=0.00022, tris=400000),
}
