"""嵐式 carbine controls: the rifle kit's pins / mag release / left bolt catch / trigger, plus an ambidextrous selector
(full lever on both sides, short-throw 45 deg) and a right-side bolt-release paddle."""
import numpy as np
import sdf as S
from spec import *
import p_small as SM


def lever(sx):
    y, z = SELECTOR
    hub = S.cyl((sx * (LO_W - 0.0010), y, z), (sx * (LO_W + 0.0037), y, z), 0.0056, r=0.0008)
    P = S.fillet([(y - 0.0040, z - 0.0018), (y, z - 0.0040), (y + 0.0185, z - 0.0030), (y + 0.0215, z - 0.0005), (y + 0.0190, z + 0.0022),
                  (y, z + 0.0040), (y - 0.0040, z + 0.0018)], [0.002, 0.004, 0.003, 0.003, 0.003, 0.004, 0.002], 6)
    a0, a1 = (sx * (LO_W + 0.0016), sx * (LO_W + 0.0042))
    lv = S.prism(P, 'yz', min(a0, a1), max(a0, a1), r=0.0007)
    f = S.SU(0.0012, hub, lv)
    cuts = [S.boxr(min(sx * 0.03, sx * (LO_W + 0.0036)), max(sx * 0.03, sx * (LO_W + 0.0036)), y + 0.0135 + 0.0019 * i, y + 0.0143 + 0.0019 * i, z - 0.01, z + 0.01) for i in range(4)]
    return S.SD(0.0003, f, *cuts)


def build_selector():
    return S.U(lever(-1), lever(1), S.cyl((-LO_W, SELECTOR[0], SELECTOR[1]), (LO_W, SELECTOR[0], SELECTOR[1]), 0.0047))


def build_rel():
    P = S.fillet([(0.1170, -0.0290), (0.1275, -0.0290), (0.1290, -0.0195), (0.1180, -0.0190)], 0.0015, 5)
    f = S.prism(P, 'yz', MW_W + 0.0006, MW_W + 0.0030, r=0.0006)
    cuts = [S.boxr(MW_W + 0.0022, 0.03, 0.10, 0.14, -0.0272 + 0.0018 * i, -0.0266 + 0.0018 * i) for i in range(4)]
    return S.SD(0.0002, f, *cuts)


PARTS = {
    'G_Pins': SM.PARTS['G_Pins'], 'G_MagRelease': SM.PARTS['G_MagRelease'], 'G_BoltCatch': SM.PARTS['G_BoltCatch'], 'G_Trigger': SM.PARTS['G_Trigger'],
    'G_Selector': dict(f=build_selector, mat='steelBlk', bmin=(-0.0165, 0.0330, -0.0360), bmax=(0.0165, 0.0640, -0.0210), h=0.0001, tris=100000),
    'G_BoltRelR': dict(f=build_rel, mat='steelBlk', bmin=(0.0130, 0.1150, -0.0310), bmax=(0.0180, 0.1310, -0.0175), h=0.00008, tris=40000),
}
