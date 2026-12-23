"""Generate non-tiling procedural use-wear atlases for the hero rifle in rifle-local space (no texture repeats).
Each atlas covers the whole rifle once: R channel = scratch strokes (value = depth), G = nicks/gouges.
  wear_R.png / wear_L.png : side projections (faces with normal +X / -X), u = Y, v = Z
  wear_B.png              : bottom projection (faces with normal -Z), u = Y, v = X
Strokes are seeded polylines, mostly along Y, with log-normal length, varied width/depth, tapered ends, clustered
where gear rubs (lower rear of the upper, magwell sides, grip area, handguard sides/bottom front); the optic mount
region is damped 60 %.  python3 gen_wear.py  -> gun/tex/wear_*.png"""
import os, math
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/tex'; os.makedirs(OUT, exist_ok=True)
Y0, Y1 = -0.035, 0.485
SIDE_Z = (-0.085, 0.090)
BOT_X = (-0.026, 0.026)
W = 8192
PX = (Y1 - Y0) / W                     # metres per pixel (~0.063 mm)
SS = 16                                # cv2 sub-pixel shift


def strokes(img, rng, n, cy, cv, sy, sv, vrange, ang_sd=6.0, scale=1.0, v0=0.0, H=0):
    for _ in range(n):
        y = rng.normal(cy, sy) if sy else rng.uniform(Y0, Y1)
        v = rng.normal(cv, sv) if sv else rng.uniform(*vrange)
        L = float(np.clip(rng.lognormal(math.log(0.006), 0.7), 0.0012, 0.035))
        a = math.radians(rng.normal(0, ang_sd) if rng.random() > 0.12 else rng.uniform(-90, 90))
        curv = rng.normal(0, 0.15)
        wpx = int(np.clip(rng.lognormal(0.2, 0.45), 1, 4))
        depth = float(np.clip(rng.lognormal(math.log(0.45), 0.5), 0.12, 1.0)) * scale
        k = 6
        pts = []
        for i in range(k + 1):
            s = (i / k - 0.5) * L; aa = a + curv * (i / k - 0.5)
            pts.append((y + s * math.cos(aa), v + s * math.sin(aa)))
        for i in range(k):
            f = math.sin(math.pi * (i + 0.5) / k) ** 0.6        # tapered ends
            (ya, va), (yb, vb) = pts[i], pts[i + 1]
            pa = (int((ya - Y0) / PX * SS), int((v0 - va) / PX * SS)); pb = (int((yb - Y0) / PX * SS), int((v0 - vb) / PX * SS))
            c = int(255 * depth * f)
            cv2.line(img, pa, pb, c, max(1, int(wpx * (0.6 + 0.4 * f))), cv2.LINE_AA, 4)


def nicks(img, rng, n, cy, cv, sy, sv, v0):
    for _ in range(n):
        y = rng.normal(cy, sy); v = rng.normal(cv, sv)
        r1 = rng.uniform(0.00015, 0.0006) / PX; r2 = r1 * rng.uniform(0.3, 0.8)
        ang = rng.uniform(-40, 40)
        cv2.ellipse(img, (int((y - Y0) / PX * SS), int((v0 - v) / PX * SS)), (int(r1 * SS), int(r2 * SS)), ang, 0, 360, 255, -1, cv2.LINE_AA, 4)


def side(seed):
    z0, z1 = SIDE_Z; H = int(round((z1 - z0) / PX))
    R = np.zeros((H, W), np.uint8); G = np.zeros((H, W), np.uint8)
    rng = np.random.default_rng(seed)
    s = lambda *a, **k: strokes(R, rng, *a, v0=z1, H=H, **k)
    s(900, None, None, None, None, (-0.075, 0.040), scale=0.55)               # sparse everywhere
    s(420, 0.045, -0.004, 0.022, 0.006, None)                                 # lower rear of the upper (sling / plate carrier rub)
    s(380, 0.135, -0.052, 0.018, 0.010, None, ang_sd=9)                       # magwell sides
    s(260, 0.030, -0.028, 0.016, 0.006, None)                                 # lower rear above the grip
    s(420, 0.400, -0.004, 0.040, 0.008, None, ang_sd=5)                       # handguard sides, front half
    s(200, 0.270, -0.004, 0.040, 0.008, None, scale=0.7)
    nicks(G, rng, 26, 0.10, -0.03, 0.07, 0.02, z1)
    nicks(G, rng, 14, 0.36, -0.004, 0.08, 0.010, z1)
    zz = z1 - (np.arange(H) + 0.5) * PX
    R = (R * np.where(zz > 0.031, 0.4, 1.0)[:, None]).astype(np.uint8)       # optic mount / sight bases: -60 %
    return R, G


def bottom(seed):
    x0, x1 = BOT_X; H = int(round((x1 - x0) / PX))
    R = np.zeros((H, W), np.uint8); G = np.zeros((H, W), np.uint8)
    rng = np.random.default_rng(seed)
    s = lambda *a, **k: strokes(R, rng, *a, v0=x1, H=H, **k)
    s(250, None, None, None, None, (-0.02, 0.02), scale=0.5)
    s(500, 0.420, 0.0, 0.035, 0.008, None, ang_sd=8)                          # handguard bottom front (barricade / rest wear)
    s(200, 0.135, 0.0, 0.020, 0.008, None, ang_sd=10)                         # magwell lip
    nicks(G, rng, 16, 0.41, 0.0, 0.04, 0.008, x1)
    return R, G


def save(name, R, G):
    img = np.dstack([np.zeros_like(R), G, R])                                  # BGR for cv2 -> R=scratch, G=nick
    cv2.imwrite(f'{OUT}/{name}', img); print(name, R.shape)


if __name__ == '__main__':
    save('wear_R.png', *side(11)); save('wear_L.png', *side(23)); save('wear_B.png', *bottom(37))
