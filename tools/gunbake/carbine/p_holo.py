"""Original holographic-style box sight: low base with a transverse battery tube (knurled cap, right side), rail clamp
with a knurled thumb nut (right), two rubber control buttons on the left rear, a rectangular window under a hood with
swept-back pillars and a ridged roof; rear and front window glass (front coated), emissive ring-and-dot reticle.
Flip-up backup sights (folded): rear on the upper rail, front at the end of the handguard rail."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
from p_optic import buis, rail_clear

Y0, Y1 = 0.0420, 0.1300             # body length 88 mm
WZ = HOLO_Z                          # window centre height
WW, WH = 0.0150, 0.0118              # window half width / half height
WY0, WY1 = 0.0560, 0.1180            # window (glass) rear / front


def build_body():
    base = S.boxr(-0.0175, 0.0175, Y0, Y1, 0.0262, 0.0480, r=0.0035)
    clamp = S.U(S.boxr(-0.0128, -0.0094, 0.0840, 0.1120, 0.0244, 0.0300, r=0.0008), S.boxr(0.0094, 0.0128, 0.0860, 0.1100, 0.0244, 0.0300, r=0.0008))
    batt = S.cyl((-0.0190, 0.0620, 0.0360), (0.0205, 0.0620, 0.0360), 0.0082, r=0.0010)     # transverse battery tube
    # hood: outer frame around the window, pillars swept back, roof ridged
    def hood(x, y, z):
        prof = S.fillet([(Y0 + 0.010, 0.0450), (Y1, 0.0450), (Y1, WZ + WH + 0.0040), (Y1 - 0.0080, WZ + WH + 0.0058), (WY0 + 0.004, WZ + WH + 0.0058),
                         (Y0 + 0.0060, 0.0560)], [0.002, 0.003, 0.003, 0.006, 0.008, 0.01], 8)
        return S.extrude(S.poly2d(y, z, prof), x, WW + 0.0040, 0.0018)
    lip = S.D(S.boxr(-WW - 0.0042, WW + 0.0042, Y1 - 0.0010, Y1 + 0.0040, WZ - WH - 0.0042, WZ + WH + 0.0060, r=0.0018),
              S.boxr(-WW + 0.0006, WW - 0.0006, Y1 - 0.01, Y1 + 0.01, WZ - WH + 0.0006, WZ + WH - 0.0006, r=0.0024))     # front sun-shade lip
    f = S.SU(0.0030, base, hood)
    f = S.SU(0.0012, f, lip)
    f = S.SU(0.0020, f, batt)
    f = S.SU(0.0010, f, clamp)
    win = S.boxr(-WW, WW, WY0 - 0.06, WY1 + 0.06, WZ - WH, WZ + WH, r=0.0028)
    cuts = [win, *rail_clear(Y0, Y1), S.cyl((-0.03, 0.0620, 0.0360), (0.0225, 0.0620, 0.0360), 0.0060),
            S.cyl((-0.03, 0.0980, 0.0300), (0.03, 0.0980, 0.0300), 0.0026)]
    for k in range(5):                                                                     # roof ridges
        cuts.append(S.boxr(-0.03, 0.03, 0.0700 + 0.0080 * k, 0.0730 + 0.0080 * k, WZ + WH + 0.0052, 0.1))
    for sx in (-1, 1):                                                                     # recessed side panels on the hood
        def pan(x, y, z, sx=sx):
            P = S.fillet([(0.0620, 0.0520), (0.1120, 0.0520), (0.1120, 0.0700), (0.0700, 0.0700)], [0.003, 0.003, 0.003, 0.006], 6)
            return S.extrude(S.poly2d(y, z, P), sx * x - (WW + 0.0040), 0.0006)
        cuts.append(pan)
    for sx in (-1, 1):
        for yc in (0.0660, 0.1080): cuts.append(S.cyl((sx * 0.0205, yc, 0.0445), (sx * 0.0160, yc, 0.0445), 0.0011))   # screw holes
    for yc in (0.0790, 0.0930):                                                            # button wells (left)
        cuts.append(S.cyl((-0.0200, yc, 0.0385), (-0.0150, yc, 0.0385), 0.0040))
    return S.SD(0.0005, f, *cuts)


def build_hw():
    cap = ML.knurl_sdf((0.0195, 0.0620, 0.0360), (0.0255, 0.0620, 0.0360), 0.0088, 28, 0.0005, r=0.0008)
    nut = ML.knurl_sdf((0.0128, 0.0980, 0.0300), (0.0180, 0.0980, 0.0300), 0.0062, 22, 0.0005, r=0.0006)
    bolt = S.cyl((-0.0140, 0.0980, 0.0300), (0.0190, 0.0980, 0.0300), 0.0024)
    head = ML.hex_prism((-0.0128, 0.0980, 0.0300), (-1, 0, 0), 0.0034, 0.0028, rr=0.0004)
    return S.U(cap, nut, bolt, head)


def build_buttons():
    screws = [S.cyl((sx * 0.0199, yc, 0.0445), (sx * 0.0193, yc, 0.0445), 0.0014, r=0.0003) for sx in (-1, 1) for yc in (0.0660, 0.1080)]
    return S.U(*screws, *[S.cyl((-0.0150, yc, 0.0385), (-0.0198, yc, 0.0385), 0.0034, r=0.0012) for yc in (0.0790, 0.0930)])


def glass(y, t, coated):
    def b(bm):
        ML.box(bm, -WW - 0.0006, WW + 0.0006, y - t / 2, y + t / 2, WZ - WH - 0.0006, WZ + WH + 0.0006)
    return b


def reticle(bm):
    """65-unit ring of 24 dashes and a centre dot, on a plane just behind the front glass."""
    y = WY1 - 0.0030; R = 0.0052
    for k in range(24):
        a0 = 2 * math.pi * k / 24; a1 = a0 + 2 * math.pi / 24 * 0.62
        for (aa, bb) in ((a0, a1),):
            pts = [(R * math.cos(aa + (bb - aa) * j / 3), R * math.sin(aa + (bb - aa) * j / 3)) for j in range(4)]
            for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
                d = np.array([u1 - u0, v1 - v0]); n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * 0.00018
                vs = [bm.verts.new((u0 + n[0] * s, y, WZ + v0 + n[1] * s)) for s in (-1, 1)] + [bm.verts.new((u1 + n[0] * s, y, WZ + v1 + n[1] * s)) for s in (1, -1)]
                bm.faces.new(vs)
    ML.lathe(bm, [(0.00035, 0.0), (0.00035, 0.0002)], 12, axis_pt=(0, y, WZ))


PARTS = {
    'G_OpticBody': dict(f=build_body, mat='anodOptic', bmin=(-0.0205, Y0 - 0.001, 0.0240), bmax=(0.0210, Y1 + 0.005, WZ + WH + 0.0070), h=0.00016, tris=260000),
    'G_OpticCaps': dict(f=build_hw, mat='steelBlk', bmin=(-0.0170, 0.0520, 0.0200), bmax=(0.0265, 0.1080, 0.0460), h=0.0001, tris=90000),
    'G_OpticButtons': dict(f=build_buttons, mat='rubber', bmin=(-0.0210, 0.0620, 0.0340), bmax=(0.0210, 0.1120, 0.0470), h=0.0001, tris=20000),
    'G_LensRear': dict(mesh=glass(WY0, 0.0020, False), mat='glass', sharp=30),
    'G_LensFront': dict(mesh=glass(WY1, 0.0024, True), mat='glassF', sharp=30),
    'G_Dot': dict(mesh=reticle, mat='dot', sharp=80),
    'G_BUISRear': dict(f=lambda: buis(False), mat='anod', bmin=(-0.012, 0.003, 0.0240), bmax=(0.012, 0.037, 0.0420), h=0.00012, tris=80000),
    'G_BUISFront': dict(f=lambda: S.xform(buis(True), np.array([[1, 0, 0, 0], [0, 1, 0, 0.4385 - 0.3080], [0, 0, 1, 0], [0, 0, 0, 1.0]])),
                        mat='anod', bmin=(-0.012, 0.306, 0.0240), bmax=(0.012, 0.340, 0.0430), h=0.00012, tris=80000),
}
