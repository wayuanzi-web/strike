"""第一人稱手臂的貼圖：在 UV 空間逐像素算（每個像素的綁定姿勢 3D 位置、法線、骨頭權重），程式畫：
手套 —— 手背深灰綠彈性尼龍、掌心與指腹狼棕色合成皮、指節一體成形的黑色橡膠護片（四個凸塊＋溝槽）、第一指節軟墊、
       手指側面接縫＋縫線、指尖包邊、魔鬼氈腕帶（鉤面紋理＋車邊）＋拉片、袖筒彈性布；
袖子 —— 美軍 OCP 色系迷彩（多尺度雜訊的斑塊）、格子防撕裂布紋、皺褶的陰影、捲起來的袖口內面比較淡。
輸出 1024² 的 base（sRGB）、orm（R=AO G=粗糙 B=金屬）、nrm（切線空間 OpenGL +Y，切線框跟 three.js 用螢幕導數算的一致：每個三角形的 dP/du、dP/dv）。
用法：python3 arm_paint.py arm_geo.npz arm_src.npz tex_dir"""
import sys
import numpy as np
from PIL import Image

GEO, SRC, OUT = sys.argv[1:4]
R = 1024
G = np.load(GEO); S = np.load(SRC)
V, N, UV, F, K, Wt, AO = G['V'], G['N'], G['UV'], G['F'], G['K'], G['W'], G['AO']
HEAD = S['HEAD']; BONES = [str(b) for b in S['BONES']]
H = lambda n: HEAD[BONES.index(n)]
# ---------- UV 空間光柵化 ----------
px = np.stack([UV[:, 0] * R, (1 - UV[:, 1]) * R], 1)       # 像素座標（列 = 1 - v，跟 glTF 一樣）
tri_id = -np.ones((R, R), np.int32); bary = np.zeros((R, R, 3), np.float32)
for t, (a, b, c) in enumerate(F):
    pa, pb, pc = px[a], px[b], px[c]
    x0, x1 = int(max(0, np.floor(min(pa[0], pb[0], pc[0])))), int(min(R - 1, np.ceil(max(pa[0], pb[0], pc[0]))))
    y0, y1 = int(max(0, np.floor(min(pa[1], pb[1], pc[1])))), int(min(R - 1, np.ceil(max(pa[1], pb[1], pc[1]))))
    if x1 < x0 or y1 < y0: continue
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    d = (pb[1] - pc[1]) * (pa[0] - pc[0]) + (pc[0] - pb[0]) * (pa[1] - pc[1])
    if abs(d) < 1e-12: continue
    l0 = ((pb[1] - pc[1]) * (xs - pc[0]) + (pc[0] - pb[0]) * (ys - pc[1])) / d
    l1 = ((pc[1] - pa[1]) * (xs - pc[0]) + (pa[0] - pc[0]) * (ys - pc[1])) / d
    l2 = 1 - l0 - l1; m = (l0 >= -0.02) & (l1 >= -0.02) & (l2 >= -0.02)
    yy, xx = np.nonzero(m); yy += y0; xx += x0
    tri_id[yy, xx] = t; bary[yy, xx] = np.stack([l0[m], l1[m], l2[m]], 1)
iy, ix = np.nonzero(tri_id >= 0); T = tri_id[iy, ix]; B = bary[iy, ix]
FI = F[T]
interp = lambda A: (A[FI[:, 0]] * B[:, 0:1] + A[FI[:, 1]] * B[:, 1:2] + A[FI[:, 2]] * B[:, 2:3])
P = interp(V); Nn = interp(N); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); Wp = interp(Wt); kind = K[FI[:, 0]]
# 每個三角形的切線框（像素 → 公尺）
e1 = V[F[:, 1]] - V[F[:, 0]]; e2 = V[F[:, 2]] - V[F[:, 0]]; d1 = px[F[:, 1]] - px[F[:, 0]]; d2 = px[F[:, 2]] - px[F[:, 0]]
det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-9, 1e-9, det)
dPdx = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]; dPdy = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]
print('texels', len(P))


# ---------- 雜訊 ----------
def hash3(i, j, k, seed):
    h = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177; h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float64) / 0xFFFFFF


def vnoise(Q, seed=0):
    Qf = np.floor(Q); f = Q - Qf; i = Qf.astype(np.int64); u = f * f * (3 - 2 * f)
    acc = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                acc = acc + w * hash3(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return acc


def fbm(Q, oct=4, seed=0, lac=2.03, g=0.5):
    a, s, tot = 1.0, 0.0, 0.0
    for o in range(oct): s = s + a * vnoise(Q, seed + o * 17); tot += a; a *= g; Q = Q * lac + 3.7
    return s / tot


ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
srgb2lin = lambda c: (np.array(c) / 255.0) ** 2.2
n = len(P); col = np.zeros((n, 3)); rough = np.zeros(n); hgt = np.zeros(n)
x, y, z = P[:, 0], P[:, 1], P[:, 2]
gl = kind == 0; sl = ~gl
# ---------- 手套 ----------
back = Nn[:, 1]                                                  # 手背 +1、掌心 -1（綁定姿勢）
fw = lambda pre: sum(Wp[:, BONES.index(b)] for b in BONES if b.startswith(pre))
thumb = fw('f1'); fing = sum(fw(f'f{k}') for k in range(2, 6)); tip = sum(Wp[:, BONES.index(f'f{k}3')] for k in range(1, 6))
NYLON = srgb2lin((66, 68, 60)); LEATH = srgb2lin((104, 92, 74)); RUB = srgb2lin((40, 41, 43)); NEO = srgb2lin((44, 45, 42)); VEL = srgb2lin((36, 37, 35)); THREAD = srgb2lin((92, 90, 80))
palm = ss(0.05, -0.25, back + 0.15 * thumb)                      # 掌心那面（拇指的掌面朝向不同，放寬一點）
palm = np.maximum(palm, ss(0.45, 0.75, tip) * ss(0.55, 0.2, back))   # 指尖包到側面
c = NYLON[None] * (1 - palm[:, None]) + LEATH[None] * palm[:, None]
r = 0.78 * (1 - palm) + 0.62 * palm
h = np.zeros(n)
# 布紋：尼龍細斜紋、合成皮的毛孔
weave = np.sin((x * 0.7 + z) * 2 * np.pi / 0.0007) * np.sin((x - z * 0.7) * 2 * np.pi / 0.0007)
h += 0.00003 * weave * (1 - palm) + 0.00004 * (fbm(P * 2200, 2, 5) - 0.5) * palm
c *= (0.92 + 0.16 * fbm(P * 90, 3, 9))[:, None]
# 手指側面的接縫（手背布和掌心皮的交界）＋兩邊的縫線
seam = ss(0.11, 0.03, np.abs(back - 0.0 + 0.1 * thumb)) * np.clip(fing + thumb, 0, 1) * (z < -0.035)
h -= 0.00035 * seam
along = np.where(np.abs(Nn[:, 2]) < 0.8, z, x)
stitch = ss(0.16, 0.12, np.abs(np.abs(back) - 0.17)) * np.clip(fing + thumb, 0, 1) * (z < -0.035) * (np.sin(along * 2 * np.pi / 0.0032) > 0.1)
h += 0.00012 * stitch; c = c * (1 - 0.6 * stitch[:, None]) + THREAD[None] * 0.6 * stitch[:, None]
# 手背→手掌的大接縫（虎口、小指外側）
side = ss(0.10, 0.03, np.abs(back)) * (1 - np.clip(fing + thumb, 0, 1)) * (z < 0.0) * (z > -0.11)
h -= 0.0003 * side
# 指節護片：沿四個指根的一條硬橡膠，每個指根一個凸塊，中間溝槽
mcp = np.array([H(f'f{k}1') for k in range(2, 6)])
kz = np.interp(x, mcp[::-1, 0], mcp[::-1, 2])
kband = ss(0.016, 0.011, np.abs(z - kz - 0.002)) * ss(-0.05, -0.040, -x + 0.0) * ss(mcp[3, 0] + 0.016, mcp[3, 0] + 0.010, x) * ss(mcp[0, 0] - 0.014, mcp[0, 0] - 0.008, x) * ss(0.25, 0.5, back)
kd = np.min([np.hypot(x - m[0], z - m[2] - 0.002) for m in mcp], 0)
bump = ss(0.0095, 0.004, kd)
kpad = np.clip(kband, 0, 1)
h += kpad * (0.0009 + 0.0007 * bump) - 0.0004 * ss(0.0016, 0.0, np.abs(kd - 0.0098)) * kband
c = c * (1 - kpad[:, None]) + RUB[None] * kpad[:, None]; r = r * (1 - kpad) + 0.38 * kpad
edge_k = ss(0.35, 0.5, kpad) * ss(0.65, 0.5, kpad)               # 護片邊緣的車線
c = c * (1 - 0.5 * edge_k[:, None]) + THREAD[None] * 0.5 * edge_k[:, None]
# 第一指節軟墊（手背那面，長方形、圓角）
pad = np.zeros(n)
for k in range(2, 6):
    a, b = H(f'f{k}1'), H(f'f{k}2'); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    dd = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
    pad = np.maximum(pad, ss(0.0, 0.12, t) * ss(1.0, 0.85, t) * ss(0.0115, 0.0095, dd) * ss(0.35, 0.6, back) * Wp[:, BONES.index(f'f{k}1')])
pad *= (1 - kpad)
h += 0.0006 * ss(0.2, 0.5, pad); c = c * (1 - 0.7 * pad[:, None]) + RUB[None] * 0.7 * pad[:, None]; r = r * (1 - pad) + 0.5 * pad
# 手背中間一塊縫上去的面板（顏色稍淺）、兩條弧形接縫＋縫線
bx = x - 0.004 * np.sin((z + 0.05) * 30); pnl = ss(0.023, 0.020, np.abs(bx)) * ss(-0.098, -0.092, z) * ss(-0.002, -0.008, z) * ss(0.3, 0.55, back) * (1 - kpad)
c = c * (1 + 0.22 * pnl[:, None]); r -= 0.06 * pnl
pseam = ss(0.0012, 0.0003, np.abs(np.abs(bx) - 0.0215)) * ss(-0.098, -0.092, z) * ss(-0.002, -0.008, z) * ss(0.3, 0.55, back)
h -= 0.0003 * pseam
pst = ss(0.0009, 0.0003, np.abs(np.abs(bx) - 0.0195)) * ss(-0.096, -0.090, z) * ss(-0.004, -0.010, z) * ss(0.3, 0.55, back) * (np.sin(z * 2 * np.pi / 0.003) > 0.1)
h += 0.0001 * pst; c = c * (1 - 0.55 * pst[:, None]) + THREAD[None] * 0.55 * pst[:, None]
# 掌心補強（虎口、掌根兩塊比較粗的皮）
pr = ss(0.2, 0.5, palm) * ((np.hypot(x + 0.025, z + 0.06) < 0.022) | (np.hypot(x - 0.02, z + 0.03) < 0.02)) * (fing < 0.3)
h += 0.0004 * pr + 0.00006 * (fbm(P * 1500, 2, 11) - 0.5) * pr; c *= (1 - 0.12 * pr)[:, None]
# 腕帶：魔鬼氈（鉤面細顆粒）、上下車線；手背那側一塊拉片
cuff = ss(-0.014, -0.004, z); strap = ss(0.004, 0.0075, z) * ss(0.037, 0.0335, z)
c = c * (1 - cuff[:, None]) + NEO[None] * cuff[:, None]; r = r * (1 - cuff) + 0.85 * cuff
c = c * (1 - strap[:, None]) + VEL[None] * strap[:, None]; r = r * (1 - strap) + 0.9 * strap
h += strap * (0.0005 + 0.00008 * (vnoise(P * 4000, 21) - 0.5)) + 0.00005 * cuff * np.sin(z * 2 * np.pi / 0.0016)
sedge = (ss(0.0013, 0.0004, np.abs(z - 0.0055)) + ss(0.0013, 0.0004, np.abs(z - 0.0355))) * (np.sin((np.arctan2(y, x)) * 160) > 0)
c = c * (1 - 0.5 * sedge[:, None]) + THREAD[None] * 0.5 * sedge[:, None]
ang = np.arctan2(y, x); tab = strap * ss(0.32, 0.2, np.abs(ang - 0.35)) * ss(0.30, 0.15, np.abs(ang - 0.35))
h += 0.0005 * tab; c = c * (1 - 0.5 * tab[:, None]) + RUB[None] * 0.5 * tab[:, None]
# 使用痕跡：掌心、指腹磨亮、手背灰塵
wear = ss(0.55, 0.8, fbm(P * 160, 3, 31)) * palm
c *= (1 + 0.25 * wear)[:, None]; r -= 0.1 * wear
dust = ss(0.5, 0.75, fbm(P * 60, 3, 41)) * (1 - palm) * 0.35
c = c * (1 - dust[:, None]) + srgb2lin((120, 110, 92))[None] * dust[:, None] * 0.5
col[gl] = c[gl]; rough[gl] = r[gl]; hgt[gl] = h[gl]
# ---------- 袖子：OCP 色系迷彩 ----------
OCP = [srgb2lin(v) for v in ((140, 131, 102), (102, 105, 76), (160, 151, 122), (77, 65, 50))]
Q = P * np.array([1.0, 1.0, 0.75])
n1 = fbm(Q * 26, 4, 101) + 0.35 * (fbm(Q * 70, 3, 107) - 0.5)
n2 = fbm(Q * 30 + 7.1, 4, 203) + 0.35 * (fbm(Q * 80, 3, 211) - 0.5)
n3 = fbm(Q * 95 + 2.3, 3, 307)
cs = np.tile(OCP[0], (n, 1))
m1 = ss(0.56, 0.6, n1); cs = cs * (1 - m1[:, None]) + OCP[1][None] * m1[:, None]
m2 = ss(0.6, 0.64, n2); cs = cs * (1 - m2[:, None]) + OCP[2][None] * m2[:, None]
m3 = ss(0.70, 0.73, n3); cs = cs * (1 - m3[:, None]) + OCP[3][None] * m3[:, None]
# 防撕裂格子（5 公釐）＋細織紋
th = np.arctan2(y, x) * 0.045
grid = np.maximum(ss(0.00035, 0.0001, np.abs(((th + 0.0) % 0.005) - 0.0025) - 0.0022), ss(0.00035, 0.0001, np.abs((z % 0.005) - 0.0025) - 0.0022))
hs = 0.00004 * np.sin(th * 2 * np.pi / 0.0006) * np.sin(z * 2 * np.pi / 0.0006) + 0.00006 * grid
# 皺褶陰影：用高度的低頻雜訊做小皺紋（大的已經在網格上）
cre = fbm(np.stack([th * 30, z * 40, x * 0], 1) * 6, 3, 401)
hs += 0.0004 * (cre - 0.5)
cs *= (0.9 + 0.2 * fbm(P * 40, 3, 501))[:, None]
# 捲起來的袖口：外翻的是布的反面（迷彩比較淡、對比低）
rollz = ss(0.058, 0.050, z)
cs = cs * (1 - 0.45 * rollz[:, None]) + (cs.mean(1, keepdims=True) * np.array([1.0, 0.98, 0.9])) * 0.45 * rollz[:, None]
col[sl] = cs[sl]; rough[sl] = 0.88 + 0.06 * (fbm(P[sl] * 200, 2, 601) - 0.5); hgt[sl] = hs[sl]
# ---------- AO、寫圖 ----------
ao_t = np.flipud(AO)[iy, ix] if AO.shape == (R, R) else np.ones(n)
ao_t = np.clip(ao_t, 0, 1)
col *= (0.55 + 0.45 * ao_t)[:, None]


def img(vals, ch, fill):
    a = np.zeros((R, R, ch), np.float32); m = np.zeros((R, R), bool)
    a[iy, ix] = vals.reshape(n, ch); m[iy, ix] = True
    for _ in range(10):                                         # 邊緣往外補 10 像素（mipmap 不會吃到空白）
        acc = np.zeros_like(a); cnt = np.zeros((R, R), np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sm = np.roll(np.roll(m, dy, 0), dx, 1); sa = np.roll(np.roll(a, dy, 0), dx, 1)
            acc += sa * sm[..., None]; cnt += sm
        nm = (~m) & (cnt > 0); a[nm] = acc[nm] / cnt[nm][:, None]; m = m | nm
    a[~m] = fill; return a


base = img(np.clip(col, 0, 1) ** (1 / 2.2), 3, 0.2)
orm = img(np.stack([ao_t, np.clip(rough, 0.05, 1), np.zeros(n)], 1), 3, 1)
# 高度 → 法線：在 UV 空間差分，除以每個三角形的像素實際長度
Hm = np.zeros((R, R)); Hm[iy, ix] = hgt; Hm = img(hgt, 1, 0)[..., 0]
gx = (np.roll(Hm, -1, 1) - np.roll(Hm, 1, 1)) / 2; gy = (np.roll(Hm, -1, 0) - np.roll(Hm, 1, 0)) / 2
lx = np.linalg.norm(dPdx[T], axis=1); ly = np.linalg.norm(dPdy[T], axis=1)
sx = gx[iy, ix] / np.maximum(lx, 1e-7); sy = gy[iy, ix] / np.maximum(ly, 1e-7)
# glTF / OpenGL：+v 朝上（影像列往上），影像 y 往下 → 綠色要反過來
nt = np.stack([-sx, sy, np.ones(n)], 1); nt /= np.linalg.norm(nt, axis=1, keepdims=True)
nrm = img(nt * 0.5 + 0.5, 3, 0.5); nrm[..., 2] = np.maximum(nrm[..., 2], 0.5)
for nm, a in (('base', base), ('orm', orm), ('nrm', nrm)):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/arm_{nm}.png')
print('wrote', OUT)
