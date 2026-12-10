"""蜂式 SMG use-wear atlases (gun/gen_wear.py strokes) over Y -0.22..0.38."""
import os, sys
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gun'))
import numpy as np
import gen_wear as G
G.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex'); os.makedirs(G.OUT, exist_ok=True)
G.Y0, G.Y1 = -0.22, 0.38; G.PX = (G.Y1 - G.Y0) / G.W


def side(seed):
    z0, z1 = G.SIDE_Z; H = int(round((z1 - z0) / G.PX))
    R = np.zeros((H, G.W), np.uint8); Gn = np.zeros((H, G.W), np.uint8); rng = np.random.default_rng(seed)
    s = lambda *a, **k: G.strokes(R, rng, *a, v0=z1, H=H, **k)
    s(800, None, None, None, None, (-0.07, 0.03), scale=0.5)
    s(380, 0.060, -0.004, 0.030, 0.006, None)
    s(320, 0.240, -0.006, 0.030, 0.008, None, ang_sd=6)
    s(200, 0.125, -0.045, 0.015, 0.010, None, ang_sd=9)
    G.nicks(Gn, rng, 18, 0.12, -0.02, 0.08, 0.02, z1)
    zz = z1 - (np.arange(H) + 0.5) * G.PX
    return (R * np.where(zz > 0.031, 0.4, 1.0)[:, None]).astype(np.uint8), Gn


def bottom(seed):
    x0, x1 = G.BOT_X; H = int(round((x1 - x0) / G.PX))
    R = np.zeros((H, G.W), np.uint8); Gn = np.zeros((H, G.W), np.uint8); rng = np.random.default_rng(seed)
    s = lambda *a, **k: G.strokes(R, rng, *a, v0=x1, H=H, **k)
    s(220, None, None, None, None, (-0.02, 0.02), scale=0.5); s(300, 0.250, 0.0, 0.030, 0.008, None, ang_sd=8)
    G.nicks(Gn, rng, 10, 0.25, 0.0, 0.03, 0.008, x1)
    return R, Gn


if __name__ == '__main__':
    G.save('wear_R.png', *side(901)); G.save('wear_L.png', *side(902)); G.save('wear_B.png', *bottom(903))
