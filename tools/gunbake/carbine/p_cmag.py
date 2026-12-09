"""嵐式 magazine: FDE polymer 30-round, same 5.56 curve as the rifle magazine but its own body: recessed smoked window
on both sides (attribute 'win' -> the material shows the stacked brass through it), angled grip ribs below the
window, notched spine, wraparound band above the floorplate, floorplate with a pull loop; angled grip (AFG) also here."""
import numpy as np
import sdf as S
from spec import *
import meshlib as ML
import p_mag as PM

MYC, MTZ, ML_, HX, HY = PM.MYC, PM.MTZ, PM.ML_, PM.HX, PM.HY
off = PM.off
WIN = (0.040, 0.116, -0.0225, 0.0170)       # s0, s1, yp0, yp1


def build_mag():
    pb, t, n = PM.frame_end()
    def body(x, y, z):
        s = MTZ - z; yp = y - MYC - off(s)
        return np.maximum(np.maximum(S.rrect2d(x, yp, 0.0, 0.0, HX, HY, 0.0040), z - MTZ), (y - pb[1]) * t[1] + (z - pb[2]) * t[2])
    def ribs(x, y, z):                          # angled ribs (lean forward 25 deg) below the window
        s = MTZ - z; pb_, t_ = pb, t; yp = y - MYC - off(s); out = None
        for k in range(5):
            sc = 0.126 + 0.0068 * k
            d = np.abs((s - sc) * np.cos(0.44) - yp * np.sin(0.44)) - 0.0011
            r = np.maximum(np.maximum(d, np.abs(yp + 0.003) - 0.0215), np.abs(x) - (HX + 0.0007))
            out = r if out is None else np.minimum(out, r)
        a = (y - pb[1]) * t[1] + (z - pb[2]) * t[2]
        return np.maximum(np.maximum(out, np.abs(s - 0.140) - 0.018), a + 0.0165)
    def band(x, y, z):                          # wraparound band parallel to the floorplate
        s = MTZ - z; yp = y - MYC - off(s); a = (y - pb[1]) * t[1] + (z - pb[2]) * t[2]
        return S.extrude(S.rrect2d(x, yp, 0.0, 0.0, HX + 0.0007, HY + 0.0007, 0.0045), a + 0.0115, 0.0022, 0.0006)
    def plate(x, y, z):
        a = (y - pb[1]) * t[1] + (z - pb[2]) * t[2]; b = (y - pb[1]) * n[1] + (z - pb[2]) * n[2]
        d = S.rrect2d(x, b, 0.0, 0.0004, HX + 0.0016, HY + 0.0024, 0.0055)
        return S.extrude(d, a - (-0.0012), 0.0032, 0.0014)
    def loop(x, y, z):                          # pull loop at the rear of the floorplate
        a = (y - pb[1]) * t[1] + (z - pb[2]) * t[2]; b = (y - pb[1]) * n[1] + (z - pb[2]) * n[2]
        ring = np.abs(np.sqrt((b + HY + 0.0060) ** 2 + (a - 0.0010) ** 2) - 0.0052) - 0.0014
        return np.maximum(ring, np.abs(x) - 0.0060)
    f = S.SU(0.0008, body, ribs)
    f = S.SU(0.0008, f, band, plate)
    f = S.SU(0.0010, f, loop)
    def cavity(x, y, z):
        s = MTZ - z; yp = y - MYC - off(s)
        return S.extrude(S.rrect2d(x, yp, 0.0, 0.0, HX - 0.0014, HY - 0.0014, 0.003), z - MTZ, 0.0080)
    def lips(x, y, z):
        return S.extrude(S.rrect2d(np.abs(x), y - MYC, 0.0094, -0.009, 0.0025, 0.0200, 0.0010), z - (MTZ - 0.0012), 0.0012, 0.0004)
    def window(x, y, z):                        # 0.45 mm recessed window panel, both sides
        s = MTZ - z; yp = y - MYC - off(s)
        d = S.rrect2d(s, yp, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2, (WIN[1] - WIN[0]) / 2, (WIN[3] - WIN[2]) / 2, 0.0035)
        return np.maximum(d, (HX - 0.00045) - np.abs(x))
    def spine(x, y, z):                         # notches across the rear spine
        s = MTZ - z; yp = y - MYC - off(s); out = None
        for k in range(8):
            r = np.maximum(np.maximum(np.abs(s - (0.050 + 0.011 * k)) - 0.0013, yp + HY - 0.0006), np.abs(x) - 0.0080)
            out = r if out is None else np.minimum(out, r)
        return out
    f = S.D(f, cavity)
    f = S.SU(0.0005, f, lips)
    return S.SD(0.0004, f, window, spine)


def mag_attr(V):
    s = MTZ - V[:, 2]; yp = V[:, 1] - MYC - off(s)
    d = S.rrect2d(s, yp, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2, (WIN[1] - WIN[0]) / 2, (WIN[3] - WIN[2]) / 2, 0.0035)
    win = np.clip((-d - 0.0003) / 0.0004, 0, 1) * (np.abs(V[:, 0]) > HX - 0.0008)
    stip = (s > 0.0215) & (s < 0.036) & (np.abs(V[:, 0]) > HX - 0.0003) & (np.abs(yp) < 0.024)
    return {'win': win.astype(np.float32), 'stip': stip.astype(np.float32)}


def build_afg():
    P = S.fillet([(0.2480, -0.0168), (0.3160, -0.0168), (0.3005, -0.0470), (0.2880, -0.0520), (0.2780, -0.0480), (0.2560, -0.0250)],
                 [0.002, 0.003, 0.008, 0.006, 0.008, 0.004], 8)
    f = S.prism(P, 'yz', -0.0112, 0.0112, r=0.0040)
    cuts = []
    for k in range(4):                          # finger ridges across the front face
        yc, zc = 0.3115 - 0.0036 * k, -0.0255 - 0.0068 * k
        cuts.append(S.cyl((-0.03, yc + 0.0004, zc), (0.03, yc + 0.0004, zc), 0.0014))
    return S.SD(0.0006, f, *cuts)


def afg_attr(V):
    return {'stip': ((np.abs(V[:, 0]) > 0.0085) & (V[:, 2] < -0.022)).astype(np.float32)}


PARTS = {
    'G_Magazine': dict(f=build_mag, mat='magpoly', bmin=(-0.0150, 0.096, -0.224), bmax=(0.0150, 0.205, MTZ + 0.001), h=0.00022, tris=300000, attr=mag_attr, mag=True),
    'G_MagCases': PM.PARTS['G_MagCases'], 'G_MagBullets': PM.PARTS['G_MagBullets'], 'G_MagPrimers': PM.PARTS['G_MagPrimers'], 'G_MagFollower': PM.PARTS['G_MagFollower'],
    'G_AFG': dict(f=build_afg, mat='afg', bmin=(-0.0115, 0.2430, -0.0540), bmax=(0.0115, 0.3190, -0.0160), h=0.00018, tris=80000, attr=afg_attr),
}
