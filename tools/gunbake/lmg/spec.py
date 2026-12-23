"""Shared layout of the 磐式 belt-fed light machine gun (same rifle-local frame and anchors as the soldier rifle's pose_work/rspec.py).
X right, Y muzzle, Z up; origin on the bore axis at the rear face of the upper receiver. Metres."""
import math
import numpy as np

BZ = -0.004                      # receiver-extension (buffer tube) axis height
SEAM_Z = -0.0158                 # upper / lower parting line
UP_W = 0.0118                    # upper flat-side half width
UP_B = 0.0140                    # upper carrier-bulge half width
CARRIER_R = 0.0124
LO_W = 0.0114                    # lower body half width
MW_W = 0.0138                    # magwell outer half width
GRIP_ANG = math.radians(22)
GRIP_TOP = np.array([0.0, 0.026, -0.040])
GRIP_AX = np.array([0.0, -math.sin(GRIP_ANG), -math.cos(GRIP_ANG)])
GRIP_FWD = np.array([0.0, math.cos(GRIP_ANG), -math.sin(GRIP_ANG)])
GRIP_LEN = 0.108
HG_Y0, HG_Y1 = 0.188, 0.470
SUPPORT_Y = 0.338
MUZZLE_Y = 0.705
BUTT_Y = -0.290
RAIL_TOP = 0.0302
TOWER_Y1 = -0.0125               # lower buffer-tower rear face
SELECTOR = (0.0400, -0.0285)
TAKEDOWN = (0.0035, -0.0225)
PIVOT = (0.1690, -0.0262)
HAMMER = (0.0500, -0.0262)
TRIGPIN = (0.0680, -0.0330)
MAGREL = (0.1010, -0.0380)
BCATCH = (0.1092, -0.0262)
PORT = (0.0765, 0.1335, -0.0102, 0.0082)   # ejection port y0 y1 z0 z1
FA0 = np.array([0.0060, 0.0680, 0.0020]); FA1 = np.array([0.0250, 0.0350, 0.0075])
OZ = 0.0718                      # optic axis height
HINGE = (0.0137, -0.0119)        # dust-cover hinge rod (x, z)


def grip_anchor():
    return GRIP_TOP + GRIP_AX * 0.050


def support_anchor():
    return np.array([0.0, SUPPORT_Y, 0.0])

RW = 0.0205                                # receiver half width
CV0, CV1 = 0.0865, 0.2340                  # feed-cover y range; hinge at the front
HNG = (0.2400, 0.0205)                     # cover hinge pin (y, z)
TRAY_Z = 0.0120                            # feed-tray top
RT = 0.0402                                # top of the rail on cover + rear bridge
GZ, GR = -0.0245, 0.0085                   # gas tube
BX = (-0.0480, 0.0340, 0.0985, 0.1955)     # ammo box x0 x1 y0 y1
RND_Y, PITCH = 0.1180, 0.0122              # cartridge base y, belt pitch
# belt path in the XZ plane: out of the box throat, up the left side, over the feed lip into the tray (last point = chamber line)
_BP = [(-0.0300, -0.0660), (-0.0345, -0.0540), (-0.0362, -0.0400), (-0.0366, -0.0240), (-0.0352, -0.0080), (-0.0310, 0.0060), (-0.0230, 0.0148), (-0.0120, 0.0176), (0.0, 0.0178), (0.0110, 0.0178)]


def belt_path(n=200):
    """dense Catmull-Rom polyline of the belt centre line and its cumulative arc length."""
    P = np.array(_BP, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    m = len(P) - 3
    for t in np.linspace(0, m, n):
        i = min(int(t), m - 1); u = t - i; a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    out = np.array(out); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    return out, L


def belt_at(s):
    Q, L = belt_path(); s = min(max(s, 0), L[-1])
    x, z = np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1]); e = 0.0005
    d = np.array([np.interp(min(s + e, L[-1]), L, Q[:, 0]) - np.interp(max(s - e, 0), L, Q[:, 0]), np.interp(min(s + e, L[-1]), L, Q[:, 1]) - np.interp(max(s - e, 0), L, Q[:, 1])])
    return x, z, math.atan2(d[1], d[0])
