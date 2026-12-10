"""鷲式 sniper use-wear atlases (gun/gen_wear.py stroke generator) over the sniper's longer window Y -0.34..0.88."""
import os, sys
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gun'))
import numpy as np
import gen_wear as G
G.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex'); os.makedirs(G.OUT, exist_ok=True)
G.Y0, G.Y1 = -0.34, 0.88; G.PX = (G.Y1 - G.Y0) / G.W


def side(seed):
    z0, z1 = G.SIDE_Z; H = int(round((z1 - z0) / G.PX))
    R = np.zeros((H, G.W), np.uint8); Gn = np.zeros((H, G.W), np.uint8); rng = np.random.default_rng(seed)
    s = lambda *a, **k: G.strokes(R, rng, *a, v0=z1, H=H, **k)
    s(900, None, None, None, None, (-0.10, 0.03), scale=0.5)
    s(320, 0.150, -0.030, 0.030, 0.008, None, ang_sd=9)       # magwell / action bed
    s(420, 0.400, -0.010, 0.090, 0.010, None, ang_sd=5)       # forend sides
    s(260, -0.180, -0.040, 0.060, 0.025, None, ang_sd=12)     # stock frame (shoulder / sling rub)
    s(140, 0.650, 0.000, 0.080, 0.006, None)                  # barrel
    G.nicks(Gn, rng, 20, 0.20, -0.02, 0.15, 0.02, z1); G.nicks(Gn, rng, 12, -0.17, -0.05, 0.05, 0.02, z1)
    zz = z1 - (np.arange(H) + 0.5) * G.PX
    return (R * np.where(zz > 0.031, 0.4, 1.0)[:, None]).astype(np.uint8), Gn


def bottom(seed):
    x0, x1 = G.BOT_X; H = int(round((x1 - x0) / G.PX))
    R = np.zeros((H, G.W), np.uint8); Gn = np.zeros((H, G.W), np.uint8); rng = np.random.default_rng(seed)
    s = lambda *a, **k: G.strokes(R, rng, *a, v0=x1, H=H, **k)
    s(260, None, None, None, None, (-0.02, 0.02), scale=0.5)
    s(500, 0.450, 0.0, 0.090, 0.010, None, ang_sd=8)          # forend belly (resting on bags / barricades)
    s(160, -0.250, 0.0, 0.040, 0.008, None, ang_sd=10)        # stock toe
    G.nicks(Gn, rng, 16, 0.45, 0.0, 0.08, 0.008, x1)
    return R, Gn


if __name__ == '__main__':
    G.save('wear_R.png', *side(501)); G.save('wear_L.png', *side(602)); G.save('wear_B.png', *bottom(703))
