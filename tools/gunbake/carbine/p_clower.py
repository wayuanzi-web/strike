"""嵐式 carbine lower: the rifle kit's forged lower (gun/p_lower.py) with its own oversized angular trigger guard and a
deeper, more flared magwell with a front finger ledge; ambidextrous bolt-release boss on the right."""
import numpy as np
import sdf as S
from spec import *
import p_lower as L

_mw0 = L.magwell_outer


def magwell_outer(x, y, z):
    t = np.clip((-0.0580 - z) / 0.0125, 0.0, 1.0); e = t * t * (3 - 2 * t)
    hx = MW_W + 0.0034 * e
    y0 = 0.0925 - 0.0040 * e; y1 = 0.1738 + 0.0030 * e
    d2 = S.rrect2d(x, y, 0.0, (y0 + y1) / 2, hx, (y1 - y0) / 2, 0.0030 + 0.0016 * e)
    zc, hz = (-0.0205 + -0.0712) / 2, (0.0712 - 0.0205) / 2
    ledge = S.boxr(-0.0110, 0.0110, 0.1700, 0.1790, -0.0712, -0.0560, r=0.0022)              # front finger ledge
    return np.minimum(S.extrude(d2, z - zc, hz, 0.0013), ledge(x, y, z))


def guard2d():
    outer = S.fillet([(0.0965, -0.0440), (0.0965, -0.0700), (0.0920, -0.0735), (0.0560, -0.0735), (0.0480, -0.0690),
                      (0.0450, -0.0560), (0.0450, -0.0440)], [0, 0.002, 0.003, 0.004, 0.006, 0.003, 0], 6)
    inner = S.fillet([(0.0895, -0.0420), (0.0895, -0.0655), (0.0870, -0.0670), (0.0590, -0.0670), (0.0532, -0.0640),
                      (0.0520, -0.0420)], [0, 0.002, 0.003, 0.004, 0.005, 0], 6)
    return outer, inner


L.magwell_outer = magwell_outer; L.guard2d = guard2d
_build0 = L.build


def build():
    f = _build0()
    boss = S.prism(S.fillet([(0.1150, -0.0300), (0.1290, -0.0300), (0.1290, -0.0185), (0.1150, -0.0185)], 0.0025, 5), 'yz', LO_W - 0.0010, MW_W + 0.0012, r=0.0006)
    return S.SU(0.0012, f, boss)


PARTS = {'G_Lower': dict(L.PARTS['G_Lower'], f=build, bmin=(-0.0195, -0.0170, -0.0760), bmax=(0.0195, 0.1820, 0.0160))}
