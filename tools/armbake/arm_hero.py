"""手套特寫（Cycles）：用跟遊戲一樣的擺法（79-gunasset 的 armPose：手腕位置 w、手指方向 f、手背 n、手肘方向 e、五指彎曲 c）
在 numpy 做線性混合蒙皮，把擺好的右手放進步槍的 hero blend（槍座標 Z 朝上、Y 朝槍口），貼上烘好的三張貼圖，存成新的 blend 給 render_gun.py 算圖。
用法：python3 arm_hero.py arm_geo.npz arm_src.npz tex_dir hero_rifle.blend out.blend"""
import sys, math, json
import numpy as np
import bpy

GEO, SRC, TEX, HERO, OUT = sys.argv[1:6]
G = np.load(GEO); S = np.load(SRC)
V, N, UV, F, W = G['V'].astype(float), G['N'].astype(float), G['UV'], G['F'], G['W'].astype(float)
HEAD, PAR, AX1, AX2 = S['HEAD'].astype(float), S['PARENT'], S['AX1'].astype(float), S['AX2'].astype(float)
POSE = dict(w=[0.030, -0.076, 0.070], f=[0, -0.30, -0.95], n=[1, 0, 0], e=[0.3, -0.1, 0.95],
            c=[[-10, 40, 35, -20], [8, 12, 8, 0], [55, 80, 45, 0], [58, 82, 45, 0], [60, 85, 45, 0]])


def rot(ax, deg):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); t = math.radians(deg)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def from_to(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; s = np.linalg.norm(v)
    if s < 1e-9: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K * ((1 - c) / s ** 2)


f = np.array(POSE['f'], float); f /= np.linalg.norm(f); n = np.array(POSE['n'], float); n -= f * (n @ f); n /= np.linalg.norm(n)
z = -f; x = np.cross(n, z); Rh = np.stack([x, n, z], 1)
Rf = from_to(Rh @ [0, 0, 1], np.array(POSE['e'], float)) @ Rh
M = [None] * len(HEAD)                                         # 每根骨頭的世界變換 (R, t)：p_world = R (p_rest - head) + t
M[0] = (Rf, np.array(POSE['w']) + Rf @ (HEAD[0] - HEAD[1]))
M[1] = (Rh, np.array(POSE['w'], float))
for i in range(2, len(HEAD)):
    f_, k = (i - 2) // 3, (i - 2) % 3; c = POSE['c'][f_]
    Rl = rot(AX1[i], c[k])
    if k == 0 and c[3]: Rl = rot(AX2[i], c[3]) @ Rl
    Rp, tp = M[PAR[i]]; M[i] = (Rp @ Rl, tp + Rp @ (HEAD[i] - HEAD[PAR[i]]))
P = np.zeros_like(V); Nn = np.zeros_like(N)
for i, (R, t) in enumerate(M):
    w = W[:, i:i + 1]
    if not w.any(): continue
    P += w * ((V - HEAD[i]) @ R.T + t); Nn += w * (N @ R.T)
P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)                  # glTF（y 上、-z 槍口）→ 槍座標（z 上、y 槍口）
bpy.ops.wm.open_mainfile(filepath=HERO)
me = bpy.data.meshes.new('Arm'); me.from_pydata([tuple(p) for p in P], [], [tuple(t) for t in F]); me.update()
uvl = me.uv_layers.new(name='UV')
for p in me.polygons:
    for li in p.loop_indices: uvl.data[li].uv = UV[me.loops[li].vertex_index]
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()   # UV 接縫拆開的頂點併回來（細分才不會裂開）
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new('G_Arm', me)
sd = ob.modifiers.new('ss', 'SUBSURF'); sd.levels = sd.render_levels = 2; sd.uv_smooth = 'PRESERVE_BOUNDARIES'   # 特寫才細分（遊戲裡是 6 千三角形）
col = bpy.data.collections.get('G_Rifle') or bpy.context.scene.collection; col.objects.link(ob)
m = bpy.data.materials.new('M_Arm'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
def img(k, cs):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/arm_{k}.png'); t.image.colorspace_settings.name = cs; return t
tb, to, tn = img('base', 'sRGB'), img('orm', 'Non-Color'), img('nrm', 'Non-Color')
# 貼圖是 glTF 方向（列 0 = 上面 = v 1），Blender 的 UV 原點在左下：用原本的 UV 直接取樣（arm_glb 寫檔時才翻 v）
sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(to.outputs['Color'], sep.inputs['Color'])
nt.links.new(tb.outputs['Color'], bs.inputs['Base Color']); nt.links.new(sep.outputs[1], bs.inputs['Roughness']); bs.inputs['Metallic'].default_value = 0.0
nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
ob.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('saved', OUT, 'arm verts', len(P))
