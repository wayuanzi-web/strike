"""虎賁 use-wear atlases (gun/gen_wear.py strokes) over Y -0.02..0.30."""
import os, sys
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gun'))
import numpy as np
import gen_wear as G
G.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex'); os.makedirs(G.OUT, exist_ok=True)
G.Y0, G.Y1 = -0.02, 0.30; G.PX = (G.Y1 - G.Y0) / G.W


def side(seed, left):
    z0, z1 = G.SIDE_Z; H = int(round((z1 - z0) / G.PX))
    R = np.zeros((H, G.W), np.uint8); Gn = np.zeros((H, G.W), np.uint8); rng = np.random.default_rng(seed)
    s = lambda *a, **k: G.strokes(R, rng, *a, v0=z1, H=H, **k)
    s(900, None, None, None, None, (-0.045, 0.035), scale=0.5)
    if left: s(300, 0.135, -0.030, 0.026, 0.010, None, ang_sd=9)      # magazine changes scuff the well
    else: s(700, 0.110, 0.006, 0.040, 0.005, None, ang_sd=2); s(260, 0.060, -0.012, 0.022, 0.004, None, ang_sd=14)     # handle slot, safety-lever arc
    s(260, 0.050, -0.010, 0.030, 0.010, None); s(260, 0.090, 0.022, 0.020, 0.006, None, ang_sd=9)
    G.nicks(Gn, rng, 26, 0.13, -0.010, 0.10, 0.022, z1)
    return R, Gn


def bottom(seed):
    x0, x1 = G.BOT_X; H = int(round((x1 - x0) / G.PX))
    R = np.zeros((H, G.W), np.uint8); Gn = np.zeros((H, G.W), np.uint8); rng = np.random.default_rng(seed)
    s = lambda *a, **k: G.strokes(R, rng, *a, v0=x1, H=H, **k)
    s(260, None, None, None, None, (-0.02, 0.02), scale=0.5); s(300, 0.150, 0.0, 0.040, 0.010, None, ang_sd=8); G.nicks(Gn, rng, 12, 0.15, 0.0, 0.06, 0.010, x1)
    return R, Gn


if __name__ == '__main__':
    G.save('wear_R.png', *side(1201, False)); G.save('wear_L.png', *side(1202, True)); G.save('wear_B.png', *bottom(1203))
