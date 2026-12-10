"""鷲式 sniper action (black nitride): round receiver with an ejection port and bolt-handle cut, recoil lug, barrel nut;
heavy fluted free-float barrel (~610 mm) and an original three-chamber muzzle brake with top relief holes;
the BOLT is its own part (body with spiral-cut flutes, shroud with cocking indicator, swept handle with a large
fluted knob) so the game can cycle it: rotate +60 deg about the bore, then pull back BOLT_THROW."""
import math
import numpy as np
import sdf as S
from spec import *
import meshlib as ML

BR0, BR1 = 0.232, 0.798
MZ0, MZ1 = 0.796, MUZZLE_Y


def build_receiver():
    body = S.cyl((0, -0.010, 0), (0, 0.215, 0), RCV_R, r=0.0020)
    tang = S.boxr(-0.0060, 0.0060, -0.030, -0.006, -0.0230, -0.0120, r=0.0015)
    lug = S.cyl((0, 0.203, 0), (0, 0.215, 0), 0.0205, r=0.0008)
    nut = S.cyl((0, 0.215, 0), (0, BR0, 0), 0.0170, r=0.0006)
    f = S.SU(0.0020, body, tang, lug)
    f = S.U(f, nut)
    cuts = [S.cyl((0, -0.02, 0), (0, 0.240, 0), 0.0096),
            S.prism(S.fillet([(0.1050, -0.0040), (0.1650, -0.0040), (0.1650, 0.0120), (0.1050, 0.0120)], 0.0030, 6), 'yz', 0.004, 0.03),   # ejection port
            S.boxr(0.004, 0.03, -0.012, 0.032, -0.0130, 0.0020, r=0.0010),                 # bolt-handle notch (handle down)
            S.boxr(0.004, 0.03, -0.012, 0.004, -0.0130, 0.0180, r=0.0010)]                 # raceway to the rear for the raised handle
    for k in range(8):                                                                     # wrench notches on the barrel nut
        cuts.append(S.xform(S.boxr(-0.0012, 0.0012, 0.218, 0.234, 0.0155, 0.03), S.rot_y(45 * k + 22.5)))
    return S.SD(0.0004, f, *cuts)


def build_bolt():
    body = S.cyl((0, 0.012, 0), (0, 0.203, 0), 0.0092, r=0.0008)
    shroud = S.cyl((0, -0.042, 0), (0, -0.006, 0), 0.0122, r=0.0018)
    ind = S.cyl((0, -0.048, 0.0040), (0, -0.040, 0.0040), 0.0022, r=0.0006)               # cocking indicator
    root = np.array([0.0, 0.018, 0.0]); bend = np.array([0.026, 0.016, -0.0100]); knob = np.array([0.041, 0.006, -0.0250])
    arm = S.U(S.cyl(root, bend, 0.0042, r=0.0012), S.cyl(bend, knob, 0.0036, r=0.0010))
    collar = S.cyl((0, 0.010, 0), (0, 0.026, 0), 0.0115, r=0.0012)
    kd = np.array([0.35, 0.0, -0.94]); kd /= np.linalg.norm(kd)
    kb = ML.knurl_sdf(knob - kd * 0.004, knob + kd * 0.017, 0.0108, 12, 0.0008, r=0.0050)
    f = S.SU(0.0030, body, collar, arm)
    f = S.SU(0.0020, f, kb)
    f = S.U(f, shroud, ind)
    cuts = []
    for k in range(3):                                                                     # spiral flutes on the body
        a0 = 2 * math.pi * k / 3
        def flute(x, y, z, a0=a0):
            th = np.arctan2(z, x); t = (y - 0.060) / 0.120
            d = np.angle(np.exp(1j * (th - a0 - t * math.radians(120)))) * 0.0092
            return np.maximum(np.maximum(np.abs(d) - 0.0016, np.abs(y - 0.120) - 0.062), 0.0080 - np.sqrt(x * x + z * z))
        cuts.append(flute)
    cuts.append(S.cyl((0, 0.198, 0), (0, 0.210, 0), 0.0060))                              # bolt face recess
    return S.SD(0.0004, f, *cuts)


def barrel_r(y):
    return np.interp(y, [BR0, 0.250, 0.256, 0.420, BR1 - 0.008, BR1 - 0.006, BR1], [0.0150, 0.0150, 0.0138, 0.0126, 0.0120, 0.0100, 0.0100])


def build_barrel():
    def b(x, y, z):
        rho = np.sqrt(x * x + z * z)
        return np.maximum(np.maximum(rho - barrel_r(y), np.abs(y - (BR0 + BR1) / 2) - (BR1 - BR0) / 2), 0.0039 - rho)
    cuts = []
    for k in range(6):                                                                     # straight flutes
        a0 = 2 * math.pi * k / 6 + math.pi / 6
        def fl(x, y, z, a0=a0):
            th = np.arctan2(z, x); d = np.angle(np.exp(1j * (th - a0))) * 0.0124
            rho = np.sqrt(x * x + z * z)
            return np.maximum(np.maximum(np.abs(d) - 0.0019, np.abs(y - 0.545) - 0.205), (barrel_r(y) - 0.0016) - rho)
        cuts.append(fl)
    return S.SD(0.0010, b, *cuts)


def build_brake():
    L = MZ1 - MZ0
    out = [(0.0, 0.0), (0.0135, 0.0), (0.0148, 0.0015), (0.0148, L - 0.0020), (0.0135, L), (0.0, L)]
    body = S.revolve(out, (0, MZ0, 0), 'y')
    flats = S.U(S.boxr(-0.03, 0.03, MZ0 - 0.01, MZ1 + 0.01, 0.0118, 0.03), S.boxr(-0.03, 0.03, MZ0 - 0.01, MZ1 + 0.01, -0.03, -0.0118))
    cuts = [flats, S.cyl((0, MZ0 - 0.01, 0), (0, MZ0 + 0.012, 0), 0.0101), S.cyl((0, MZ0, 0), (0, MZ1 + 0.01, 0), 0.0050)]
    for k, (y0, y1) in enumerate(((MZ0 + 0.016, MZ0 + 0.034), (MZ0 + 0.039, MZ0 + 0.054), (MZ0 + 0.059, MZ0 + 0.071))):   # three side chambers
        cuts.append(S.boxr(-0.03, 0.03, y0, y1, -0.0078, 0.0078, r=0.0022))
        cuts.append(S.boxr(-0.0105, 0.0105, y0 + 0.002, y1 - 0.002, -0.0078, 0.0078, r=0.0020))
    for yc in (MZ0 + 0.025, MZ0 + 0.0465):                                                 # top relief holes (two per chamber)
        for sx in (-1, 1): cuts.append(S.cyl((sx * 0.0048, yc, 0.002), (sx * 0.0048, yc, 0.03), 0.0018))
    return S.SD(0.0004, body, *cuts)


PARTS = {
    'G_Receiver': dict(f=build_receiver, mat='nitride', bmin=(-0.0215, -0.0320, -0.0250), bmax=(0.0215, BR0 + 0.001, 0.0215), h=0.00022, tris=300000),
    'G_Bolt': dict(f=build_bolt, mat='bolt', bmin=(-0.0130, -0.0500, -0.0480), bmax=(0.0620, 0.2045, 0.0130), h=0.00018, tris=120000, bolt=True),
    'G_Barrel': dict(f=build_barrel, mat='nitride', bmin=(-0.0155, BR0 - 0.001, -0.0155), bmax=(0.0155, BR1 + 0.001, 0.0155), h=0.00026, tris=260000),
    'G_Muzzle': dict(f=build_brake, mat='nitride', bmin=(-0.0155, MZ0 - 0.001, -0.0155), bmax=(0.0155, MZ1 + 0.001, 0.0155), h=0.00012, tris=160000),
    'G_BoreDark': dict(mesh=lambda bm: ML.cyl(bm, (0, MZ1 - 0.030, 0), (0, MZ1 - 0.029, 0), 0.0045, 24), mat='bore'),
}
