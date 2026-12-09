"""Carbine use-wear atlases (same stroke generator as gun/gen_wear.py, own clusters & seeds) -> gun_carbine/tex/wear_*.png
Covers the same rifle-local window (Y -0.035..0.485) so gmat's atlas mapping is unchanged."""
import os, sys
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gun'))
import numpy as np
import gen_wear as G
G.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex'); os.makedirs(G.OUT, exist_ok=True)


def side(seed):
    z0, z1 = G.SIDE_Z; H = int(round((z1 - z0) / G.PX))
    R = np.zeros((H, G.W), np.uint8); Gn = np.zeros((H, G.W), np.uint8); rng = np.random.default_rng(seed)
    s = lambda *a, **k: G.strokes(R, rng, *a, v0=z1, H=H, **k)
    s(800, None, None, None, None, (-0.075, 0.040), scale=0.5)
    s(380, 0.060, -0.006, 0.025, 0.006, None)                 # upper flats behind the port (sling / carrier rub)
    s(380, 0.135, -0.052, 0.018, 0.010, None, ang_sd=9)       # magwell
    s(300, 0.250, -0.002, 0.030, 0.007, None, ang_sd=5)       # handguard sides (barricade)
    s(160, 0.330, -0.002, 0.012, 0.006, None, ang_sd=7)       # handguard front
    G.nicks(Gn, rng, 22, 0.10, -0.03, 0.07, 0.02, z1); G.nicks(Gn, rng, 12, 0.28, -0.004, 0.05, 0.010, z1)
    zz = z1 - (np.arange(H) + 0.5) * G.PX
    R = (R * np.where(zz > 0.031, 0.4, 1.0)[:, None]).astype(np.uint8)
    return R, Gn


def bottom(seed):
    x0, x1 = G.BOT_X; H = int(round((x1 - x0) / G.PX))
    R = np.zeros((H, G.W), np.uint8); Gn = np.zeros((H, G.W), np.uint8); rng = np.random.default_rng(seed)
    s = lambda *a, **k: G.strokes(R, rng, *a, v0=x1, H=H, **k)
    s(220, None, None, None, None, (-0.02, 0.02), scale=0.5)
    s(380, 0.320, 0.0, 0.025, 0.008, None, ang_sd=8)          # handguard bottom front
    s(200, 0.135, 0.0, 0.020, 0.008, None, ang_sd=10)
    G.nicks(Gn, rng, 12, 0.33, 0.0, 0.02, 0.008, x1)
    return R, Gn


if __name__ == '__main__':
    G.save('wear_R.png', *side(101)); G.save('wear_L.png', *side(202)); G.save('wear_B.png', *bottom(303))
