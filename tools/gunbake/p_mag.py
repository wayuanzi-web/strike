"""Curved 30-round polymer magazine: real 5.56 curve, raised moulded side frames, front ribs, grip ribs on the lower
third, spine ribs, removable floorplate with rear tab and parting line, feed lips, top two cartridges (brass case
with extractor groove + primer, copper-jacketed bullet), follower. Objects carry ob['mag_group'] = True."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
from mathutils import Matrix

MYC = 0.1335; MTZ = -0.0175; ML_ = 0.172; MST = 0.050; MRC = 0.24
HX, HY = 0.0118, 0.0320


def off(s):
    return np.maximum(s - MST, 0.0) ** 2 / (2 * MRC)


def doff(s):
    return np.maximum(s - MST, 0.0) / MRC


def frame_end():
    pb = np.array([0.0, MYC + off(ML_), MTZ - ML_])
    t = np.array([0.0, doff(ML_), -1.0]); t /= np.linalg.norm(t)
    n = np.array([0.0, 1.0, doff(ML_)]); n /= np.linalg.norm(n)
    return pb, t, n


def build_mag():
    pb, t, n = frame_end()
    def body(x, y, z):
        s = MTZ - z
        yp = y - MYC - off(s)
        d2 = S.rrect2d(x, yp, 0.0, 0.0, HX, HY, 0.0042)
        top = z - MTZ
        bot = (y - pb[1]) * t[1] + (z - pb[2]) * t[2]
        return np.maximum(np.maximum(d2, top), bot)
    def ribs(x, y, z):
        s = MTZ - z; yp = y - MYC - off(s); out = None
        for sk in (0.110, 0.1205, 0.131, 0.1415, 0.152):
            r = S.extrude(S.rrect2d(x, yp, 0.0, -0.002, HX + 0.0007, 0.0250, 0.0020), s - sk, 0.0011, 0.0005)
            out = r if out is None else np.minimum(out, r)
        return out
    def spine(x, y, z):
        s = MTZ - z; yp = y - MYC - off(s)
        ramp = np.clip((np.abs(s - 0.088) - 0.044) / 0.014, 0.0, 1.0)
        sink = 0.0020 * ramp * ramp * (3 - 2 * ramp)
        return S.extrude(S.rrect2d(x, yp, 0.0, -HY - 0.0004 + sink, 0.0060, 0.0012, 0.0008), s - 0.088, 0.060, 0.0010)
    def plate(x, y, z):
        a = (y - pb[1]) * t[1] + (z - pb[2]) * t[2]
        b = (y - pb[1]) * n[1] + (z - pb[2]) * n[2]
        d = np.minimum(S.rrect2d(x, b, 0.0, 0.0008, HX + 0.0012, HY + 0.0020, 0.0050), S.rrect2d(x, b, 0.0, -HY - 0.0040, 0.0095, 0.0045, 0.0020))
        return S.extrude(d, a - (-0.0012), 0.0030, 0.0012)
    def frame(x, y, z):                       # raised moulded frame on the upper side faces
        s = MTZ - z; yp = y - MYC - off(s)
        o = S.extrude(S.rrect2d(x, yp, 0.0, -0.002, HX + 0.0005, 0.0255, 0.004), s - 0.056, 0.038, 0.0004)
        i = S.extrude(S.rrect2d(x, yp, 0.0, -0.002, HX + 0.002, 0.0225, 0.003), s - 0.056, 0.035, 0.0)
        return np.maximum(o, -i)
    def fribs(x, y, z):                       # vertical ribs on the front face
        s = MTZ - z; yp = y - MYC - off(s); out = None
        ramp = np.clip((s - 0.096) / 0.018, 0.0, 1.0)
        sink = 0.0020 * ramp * ramp * (3 - 2 * ramp)          # full height at the top, runs out smoothly toward the floorplate
        for xc in (-0.0058, 0.0, 0.0058):
            r = S.extrude(S.rrect2d(x, yp, xc, HY - 0.0002 - sink, 0.0011, 0.0009, 0.0007), s - 0.071, 0.045, 0.0010)
            out = r if out is None else np.minimum(out, r)
        return out
    f = S.SU(0.0008, body, ribs)
    f = S.SU(0.0006, f, frame)
    f = S.SU(0.0010, f, fribs)
    f = S.SU(0.0010, f, spine)
    f = S.SU(0.0010, f, plate)
    def cavity(x, y, z):
        s = MTZ - z; yp = y - MYC - off(s)
        return S.extrude(S.rrect2d(x, yp, 0.0, 0.0, HX - 0.0014, HY - 0.0014, 0.003), z - MTZ, 0.0080)
    def lips(x, y, z):
        yp = y - MYC
        return S.extrude(S.rrect2d(np.abs(x), yp, 0.0094, -0.009, 0.0025, 0.0200, 0.0010), z - (MTZ - 0.0012), 0.0012, 0.0004)
    f = S.D(f, cavity)
    f = S.SU(0.0005, f, lips)
    def plate_seam(x, y, z):                 # parting line between floorplate and body
        a = (y - pb[1]) * t[1] + (z - pb[2]) * t[2]
        return np.maximum(np.abs(a + 0.0046) - 0.0003, -(body(x, y, z) + 0.0006))
    return S.SD(0.0003, f, plate_seam)


def mag_attr(V):
    s = MTZ - V[:, 2]; yp = V[:, 1] - MYC - off(s)
    m = (s > 0.104) & (s < 0.158) & (np.abs(V[:, 0]) > HX - 0.0003) & (np.abs(yp + 0.002) < 0.026)
    m |= (s > 0.0215) & (s < 0.0905) & (np.abs(V[:, 0]) > HX - 0.0003) & (np.abs(yp + 0.002) < 0.0222)
    return {'stip': m.astype(np.float32)}


CASE = [(0.00478, 0.0), (0.00478, 0.0008), (0.00440, 0.0012), (0.00400, 0.0016), (0.00400, 0.0022), (0.00470, 0.0030),
        (0.00470, 0.0365), (0.00320, 0.0395), (0.00316, 0.0447)]
BUL = [(0.00285, 0.0415), (0.00285, 0.0475), (0.00250, 0.0512), (0.00180, 0.0545), (0.00090, 0.0568), (0.00030, 0.0574)]
ROUNDS = [(0.0033, MTZ - 0.0018, -0.0292), (-0.0033, MTZ - 0.0074, -0.0292)]


def rounds(part):
    def build(bm):
        for x, z, y0 in ROUNDS:
            Mt = Matrix.Translation((x, MYC + y0, z))
            if part == 'case': ML.lathe(bm, CASE, 40, cap0=True, cap1=False, M=Mt)
            elif part == 'bullet': ML.lathe(bm, BUL, 40, cap0=True, cap1=True, M=Mt)
            else: ML.lathe(bm, [(0.0019, -0.0001), (0.0019, 0.0004)], 24, cap0=True, cap1=False, M=Mt)
    return build


PARTS = {
    'G_Magazine': dict(f=build_mag, mat='magpoly', bmin=(-0.0150, 0.096, -0.224), bmax=(0.0150, 0.205, MTZ + 0.001), h=0.00022, tris=300000, attr=mag_attr, mag=True),
    'G_MagCases': dict(mesh=rounds('case'), mat='brass', mag=True, sharp=40),
    'G_MagBullets': dict(mesh=rounds('bullet'), mat='copper', mag=True, sharp=60),
    'G_MagPrimers': dict(mesh=rounds('primer'), mat='primer', mag=True),
    'G_MagFollower': dict(mesh=lambda bm: ML.box(bm, -0.0090, 0.0090, MYC - 0.029, MYC + 0.028, MTZ - 0.0200, MTZ - 0.0160), mat='follower', mag=True, bevel=0.0008),
}
