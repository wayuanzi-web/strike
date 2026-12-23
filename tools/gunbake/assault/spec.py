"""Shared layout of the 虎賁 assault rifle (same rifle-local frame and anchors as the soldier rifle's pose_work/rspec.py).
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
SUPPORT_Y = 0.322
MUZZLE_Y = 0.6080
BUTT_Y = -0.2620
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
OZ = 0.0675                      # optic axis height
HINGE = (0.0137, -0.0119)        # dust-cover hinge rod (x, z)


def grip_anchor():
    return GRIP_TOP + GRIP_AX * 0.050


def support_anchor():
    return np.array([0.0, SUPPORT_Y, 0.0])

RW = 0.0168                                 # receiver half width
SLZ = 0.0465                                # sight line height
NOTCH_Y, POST_Y = 0.2000, 0.5010            # rear notch, front post
GZ, GR = 0.0262, 0.0080                     # gas tube above the bore
MYC, MZ0, MR, MS = 0.1350, -0.0440, 0.1560, 0.1600   # magazine: centre y at the top, start of the curve, curve radius, curved length
MHX, MHY = 0.0125, 0.0300                   # magazine half thickness / half depth
HND = (0.1560, 0.0076)                      # charging handle (y, z); travels 0.075 back
