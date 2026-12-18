"""第一人稱的手臂：從 MakeHuman（CC0）基礎網格取右前臂＋手，權重併成 17 根骨頭（前臂、手掌、五指各三節），
轉到「手的座標」：原點在手腕關節、前臂 手肘→手腕 = -Z、手背朝 +Y、拇指在 -X（右手掌心朝下往前伸）。
輸出 npz：V（公尺）、F、W（17 根骨頭的權重）、骨頭的頭位置／父骨頭／彎曲軸。
用法：python3 arm_extract.py /path/to/makehuman/makehuman/data out.npz"""
import sys, json, os
import numpy as np

DATA = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/mh/makehuman/makehuman/data'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/hero/arms/arm_src.npz'


def load_obj(p):
    V, F, G, g = [], [], [], ''
    for ln in open(p):
        if ln.startswith('v '): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith('g '): g = ln.split()[1]
        elif ln.startswith('f '): F.append([int(t.split('/')[0]) - 1 for t in ln.split()[1:]]); G.append(g)
    return np.array(V), F, G


def load_target(name):
    idx, d = [], []
    for ln in open(os.path.join(DATA, 'targets', name + '.target')):
        if ln.startswith('#') or not ln.strip(): continue
        a = ln.split(); idx.append(int(a[0])); d.append([float(a[1]), float(a[2]), float(a[3])])
    return np.array(idx, dtype=int), np.array(d, dtype=float).reshape(-1, 3)


V, F, G = load_obj(os.path.join(DATA, '3dobjs', 'base.obj'))
for name, k in (('macrodetails/caucasian-male-young', 1.0), ('macrodetails/universal-male-young-maxmuscle-averageweight', 0.6),
                ('macrodetails/universal-male-young-averagemuscle-averageweight', 0.4)):
    i, d = load_target(name); V[i] += d * k
V = V * 0.1                                                   # 公寸 → 公尺
SK = json.load(open(os.path.join(DATA, 'rigs', 'default.mhskel'))); W = json.load(open(os.path.join(DATA, 'rigs', 'default_weights.mhw')))['weights']
J = {k: V[v].mean(0) for k, v in SK['joints'].items()}; BN = SK['bones']
head = {b: J[BN[b]['head']] for b in BN}; tail = {b: J[BN[b]['tail']] for b in BN}
S = '.R'
BONES = ['forearm', 'hand'] + [f'f{f}{k}' for f in range(1, 6) for k in range(1, 4)]
PARENT = [-1, 0] + [1 if k == 1 else BONES.index(f'f{f}{k - 1}') for f in range(1, 6) for k in range(1, 4)]
BI = {b: i for i, b in enumerate(BONES)}


def gbone(b):
    n = b[:-2]
    if n.startswith(('lowerarm', 'upperarm')): return BI['forearm']
    if n.startswith(('wrist', 'metacarpal')): return BI['hand']
    if n.startswith('finger'): return BI[f'f{n[6]}{n[8]}']
    return None


GW = np.zeros((len(V), len(BONES))); other = np.zeros(len(V))
for b, lst in W.items():
    i = np.array([x[0] for x in lst]); w = np.array([x[1] for x in lst])
    gb = gbone(b) if b.endswith(S) else None
    if gb is None: other[i] += w
    else: GW[i, gb] += w
armw = GW.sum(1)
elbow, wrist = head['lowerarm01' + S], head['wrist' + S]
ax = (wrist - elbow) / np.linalg.norm(wrist - elbow)
t = (V - elbow) @ ax
keep = (armw > 0.5 * (armw + other)) & (t > -0.035)          # 前臂（從手肘上面 3.5 公分）＋手
faces = [f for f, g in zip(F, G) if g == 'body' and all(keep[i] for i in f)]
T = []
for f in faces:
    T.append([f[0], f[1], f[2]])
    if len(f) == 4: T.append([f[0], f[2], f[3]])
T = np.array(T); used = np.unique(T.ravel()); remap = -np.ones(len(V), int); remap[used] = np.arange(len(used)); T = remap[T]
P = V[used]; Wu = GW[used]; Wu /= Wu.sum(1, keepdims=True)
# 手的座標：-Z = 手肘→手腕；手背 +Y；拇指 -X
mcp = {f: head[f'finger{f}-1' + S] for f in range(2, 6)}
a = mcp[2] - mcp[5]; b = (mcp[3] + mcp[4]) / 2 - wrist
nb = np.cross(b, a); nb /= np.linalg.norm(nb)                 # 手背（右手：b×a）
Z = -ax; Y = nb - Z * (nb @ Z); Y /= np.linalg.norm(Y); X = np.cross(Y, Z)
R = np.stack([X, Y, Z])                                       # 列 = 新座標軸
xf = lambda p: (p - wrist) @ R.T
P = xf(P)
thumb_tip = xf(tail['finger1-3' + S][None])[0]
if thumb_tip[0] > 0: print('拇指在 +X，鏡射', thumb_tip); R[0] *= -1; P[:, 0] *= -1; T = T[:, [0, 2, 1]]
# 法線朝外
fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
if (fn * (P[T].mean(1) - P.mean(0))).sum() < 0: T = T[:, [0, 2, 1]]
MHB = {'forearm': 'lowerarm01', 'hand': 'wrist'}
HEAD = np.array([xf(head[(MHB.get(bn) or f'finger{bn[1]}-{bn[2]}') + S][None])[0] for bn in BONES])
TAIL = np.array([xf(tail[(MHB.get(bn) or f'finger{bn[1]}-{bn[2]}') + S][None])[0] for bn in BONES])
TAIL[0] = HEAD[1]
# 彎曲軸：手指往掌心彎（繞「手背 × 骨頭方向」）；拇指另外有一個往掌心靠的軸（繞手背法線）
up = np.array([0, 1.0, 0]); AX1 = np.zeros((len(BONES), 3)); AX2 = np.zeros((len(BONES), 3))
for i, bn in enumerate(BONES):
    d = TAIL[i] - HEAD[i]; d /= np.linalg.norm(d)
    if bn[0] == 'f':
        if bn[1] == '1':
            pn = np.cross(d, np.array([0, 0, -1.0])); pn /= np.linalg.norm(pn) + 1e-9      # 拇指：彎曲平面約在手掌平面內
            c = np.cross(up, d); c -= d * (c @ d); c /= np.linalg.norm(c)
            AX1[i] = -c if True else c; AX2[i] = up - d * (up @ d); AX2[i] /= np.linalg.norm(AX2[i])
        else:
            c = np.cross(up, d); c -= d * (c @ d); c /= np.linalg.norm(c)
            AX1[i] = c; AX2[i] = up - d * (up @ d); AX2[i] /= np.linalg.norm(AX2[i])
    elif bn == 'hand':
        AX1[i] = np.array([1.0, 0, 0]); AX2[i] = up
# 每個頂點最多 4 根骨頭
o = np.argsort(-Wu, 1)[:, :4]; w4 = np.take_along_axis(Wu, o, 1); w4 /= w4.sum(1, keepdims=True)
np.savez(OUT, V=P.astype(np.float32), F=T.astype(np.int32), W=Wu.astype(np.float32), J4=o.astype(np.uint8), W4=w4.astype(np.float32),
         HEAD=HEAD.astype(np.float32), TAIL=TAIL.astype(np.float32), PARENT=np.array(PARENT), AX1=AX1.astype(np.float32), AX2=AX2.astype(np.float32),
         BONES=np.array(BONES))
print('verts', len(P), 'tris', len(T), 'forearm len', round(float(np.linalg.norm(HEAD[1] - HEAD[0])), 3))
print('bbox', P.min(0).round(3), P.max(0).round(3))
for i, bn in enumerate(BONES): print(bn, HEAD[i].round(3), 'ax', AX1[i].round(2))
