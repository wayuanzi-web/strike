"""Polymer pistol grip: 22 deg rake, finger groove/nub on the front strap, palm swell, beavertail, flared base with
a storage-cap parting line; per-vertex 'stip' attribute marks the moulded stipple panels (sides + front/back
strap) for the material."""
import math
import numpy as np
import sdf as S
from spec import *

T = GRIP_TOP; AX = GRIP_AX; FW = GRIP_FWD


def local(x, y, z):
    py, pz = y - T[1], z - T[2]
    u = py * FW[1] + pz * FW[2]
    w = py * AX[1] + pz * AX[2]
    return x, u, w


PROF = S.fillet([(0.0248, -0.0030), (0.0252, 0.0120), (0.0236, 0.0300), (0.0268, 0.0420), (0.0230, 0.0570), (0.0238, 0.0800),
                 (0.0232, 0.1000), (0.0248, 0.1085), (0.0230, 0.1125), (-0.0200, 0.1125), (-0.0228, 0.1080), (-0.0222, 0.0850),
                 (-0.0258, 0.0520), (-0.0240, 0.0200), (-0.0258, 0.0080), (-0.0330, 0.0035), (-0.0345, -0.0005), (-0.0300, -0.0030)],
                [0.002, 0.012, 0.012, 0.006, 0.010, 0.03, 0.01, 0.003, 0.0025, 0.0025, 0.003, 0.03, 0.04, 0.012, 0.006, 0.003, 0.002, 0.002], 10)


def hw(w):
    return 0.0146 - 0.0006 * np.clip(w / 0.10, 0, 1) + 0.0010 * np.clip((w - 0.098) / 0.010, 0, 1)


def build_grip():
    def f(x, y, z):
        lx, u, w = local(x, y, z)
        h = hw(w)
        return S.extrude(S.poly2d(u, w, PROF), lx, h, np.minimum(0.0078, h - 0.0005))
    def groove(x, y, z):           # storage-cap parting groove near the base
        lx, u, w = local(x, y, z)
        return np.maximum(np.abs(w - 0.1010) - 0.00035, -(f(x, y, z) + 0.0006))
    def topcut(x, y, z):           # flat top seating against the lower's grip boss
        return -(local(x, y, z)[2] + 0.0030)
    return S.I(S.SD(0.0005, f, groove, panels), topcut)


def panels(x, y, z):               # 0.35 mm recessed stipple panels on both flanks
    lx, u, w = local(x, y, z)
    return np.maximum(S.rrect2d(u, w, 0.0, 0.0560, 0.0168, 0.0380, 0.0050), (hw(w) - 0.00035) - np.abs(lx))


def grip_attr(V):
    x, u, w = local(V[:, 0], V[:, 1], V[:, 2])
    c = lambda a: np.clip(a, 0.0, 1.0)
    side = c(1.0 - (panels(V[:, 0], V[:, 1], V[:, 2]) + 0.0002) / 0.0006) * (S.rrect2d(u, w, 0.0, 0.0560, 0.0168, 0.0380, 0.0050) < 0.0004)
    front = c((u - 0.0195) / 0.0012) * c((w - 0.060) / 0.002) * c((0.098 - w) / 0.002)
    back = c((-0.0190 - u) / 0.0012) * c((w - 0.028) / 0.002) * c((0.090 - w) / 0.002)
    return {'stip': np.maximum(np.maximum(side, front), back).astype(np.float32)}


PARTS = {
    'G_Grip': dict(f=build_grip, mat='grip', bmin=(-0.017, -0.048, -0.162), bmax=(0.017, 0.055, -0.020), h=0.00022, tris=250000, attr=grip_attr),
}
