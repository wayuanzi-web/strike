"""嵐式 carbine pistol grip (FDE polymer): steeper straight front strap with five horizontal grip grooves, flat palm
swell, short beavertail, flared base; stippled side panels framed by a raised border."""
import numpy as np
import sdf as S
from spec import *
import p_grip as PG

local = PG.local
PROF = S.fillet([(0.0250, -0.0030), (0.0255, 0.0150), (0.0240, 0.0950), (0.0262, 0.1045), (0.0240, 0.1100), (-0.0215, 0.1100), (-0.0235, 0.1040),
                 (-0.0228, 0.0700), (-0.0245, 0.0350), (-0.0232, 0.0120), (-0.0300, 0.0040), (-0.0315, 0.0000), (-0.0285, -0.0030)],
                [0.002, 0.02, 0.03, 0.004, 0.003, 0.003, 0.004, 0.04, 0.04, 0.01, 0.004, 0.002, 0.002], 10)


def hw(w):
    return 0.0144 - 0.0004 * np.clip(w / 0.10, 0, 1) + 0.0012 * np.clip((w - 0.096) / 0.010, 0, 1)


def build_grip():
    def f(x, y, z):
        lx, u, w = local(x, y, z); h = hw(w)
        return S.extrude(S.poly2d(u, w, PROF), lx, h, np.minimum(0.0070, h - 0.0005))
    def grooves(x, y, z):
        lx, u, w = local(x, y, z); out = None
        for k in range(5):
            g = np.maximum(np.abs(w - (0.032 + 0.0125 * k)) - 0.0014, 0.0200 - u)
            out = g if out is None else np.minimum(out, g)
        return np.maximum(out, -(f(x, y, z) + 0.0009))
    def panel(x, y, z):
        lx, u, w = local(x, y, z)
        return np.maximum(S.rrect2d(u, w, -0.0010, 0.0560, 0.0160, 0.0340, 0.0045), (hw(w) - 0.00045) - np.abs(lx))
    def top(x, y, z): return -(local(x, y, z)[2] + 0.0030)
    return S.I(S.SD(0.0005, f, grooves, panel), top)


def grip_attr(V):
    x, u, w = local(V[:, 0], V[:, 1], V[:, 2])
    side = (S.rrect2d(u, w, -0.0010, 0.0560, 0.0160, 0.0340, 0.0045) < 0.0002) & (np.abs(x) > hw(w) - 0.0015)
    back = (u < -0.0200) & (w > 0.020) & (w < 0.095)
    return {'stip': (side | back).astype(np.float32)}


PARTS = {'G_Grip': dict(f=build_grip, mat='grip', bmin=(-0.017, -0.048, -0.162), bmax=(0.017, 0.055, -0.020), h=0.00022, tris=250000, attr=grip_attr)}
