"""第一人稱手臂（Blender，headless bpy）：MakeHuman 前臂＋手 → 戰術手套（手套殼、指節護片、腕帶加厚）＋迷彩袖子（細分、皺褶、捲起來的袖口）
→ 兩個物件合成一張 UV（手套的貼圖密度高一點）→ 烘 AO → 輸出 npz（位置、法線、UV、4 根骨頭權重、材質區、皮膚上的對應點）。
用法：python3 arm_blend.py arm_src.npz arm_geo.npz [--preview out.png]"""
import sys, math
import numpy as np
import bpy, bmesh
from mathutils import Vector

A = sys.argv[1:]
SRC = A[0] if A else '/home/claude/hero/arms/arm_src.npz'
OUT = A[1] if len(A) > 1 else '/home/claude/hero/arms/arm_geo.npz'
D = np.load(SRC)
V0, F0, W0, HEAD = D['V'].astype(float), D['F'], D['W'], D['HEAD'].astype(float)
BONES = [str(b) for b in D['BONES']]
SLEEVE_Z, GLOVE_Z = 0.034, 0.066          # 袖口（離手腕）、手套袖筒上緣
bpy.ops.wm.read_factory_settings(use_empty=True)


def make_obj(name, V, F, W):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for j, bn in enumerate(BONES):
        vg = ob.vertex_groups.new(name=bn); idx = np.nonzero(W[:, j] > 1e-4)[0]
        for i in idx: vg.add([int(i)], float(W[i, j]), 'REPLACE')
    return ob


def bisect(ob, z, keep_above):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=keep_above, clear_outer=not keep_above)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()


def arrays(ob):
    me = ob.data; n = len(me.vertices)
    V = np.zeros(n * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    me.calc_loop_triangles() if hasattr(me, 'calc_loop_triangles') else None
    N = np.zeros(n * 3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    W = np.zeros((n, len(BONES)))
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    return V, N, W


def set_co(ob, V):
    ob.data.vertices.foreach_set('co', V.ravel()); ob.data.update()


def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---------- 手套 ----------
glove = make_obj('Glove', V0, F0, W0); bisect(glove, GLOVE_Z, keep_above=False)
Vg, Ng, Wg = arrays(glove); z = Vg[:, 2]
mcp = np.array([HEAD[BONES.index(f'f{f}1')] for f in range(2, 6)]); pip = np.array([HEAD[BONES.index(f'f{f}2')] for f in range(2, 6)])
def dseg(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
back = sstep(0.1, 0.5, Ng[:, 1])
kn = np.min([np.linalg.norm(Vg - (mcp[i] + [0, 0.004, 0.002]), axis=1) for i in range(4)], 0)
knuck = sstep(0.016, 0.009, kn) * back                                  # 指節護片（硬的）
prox = np.min([dseg(Vg, mcp[i] + (pip[i] - mcp[i]) * 0.25, mcp[i] + (pip[i] - mcp[i]) * 0.8) for i in range(4)], 0)
pad2 = sstep(0.0115, 0.0085, prox) * back * (1 - knuck)                 # 第一指節上的軟墊
cuff = sstep(-0.012, 0.004, z)                                          # 手腕往上：袖筒加厚
strap = sstep(0.006, 0.010, z) * sstep(0.038, 0.034, z)                 # 魔鬼氈腕帶
palm = sstep(-0.2, -0.6, Ng[:, 1]) * sstep(0.0, -0.02, z) * sstep(-0.13, -0.10, z)   # 掌心補強
thick = 0.0016 + 0.0026 * cuff + 0.0018 * strap + 0.0007 * back * sstep(-0.01, -0.03, z) + 0.0030 * knuck + 0.0014 * pad2 + 0.0006 * palm
set_co(glove, Vg + Ng * thick[:, None])
# ---------- 袖子 ----------
sleeve = make_obj('Sleeve', V0, F0, W0); bisect(sleeve, SLEEVE_Z, keep_above=True)
md = sleeve.modifiers.new('ss', 'SUBSURF'); md.levels = 1; md.render_levels = 1
bpy.context.view_layer.objects.active = sleeve; bpy.ops.object.modifier_apply(modifier='ss')
Vs, Ns, Ws = arrays(sleeve); z = Vs[:, 2]
th = np.arctan2(Vs[:, 1], Vs[:, 0])
rng = np.random.default_rng(3)
fold = np.zeros(len(Vs))
for k in range(5):                                                       # 前臂的壓縮皺褶：沿手臂方向一圈一圈、斜斜的、會分叉
    fz, ph, tw, am = rng.uniform(55, 95), rng.uniform(0, 6.28), rng.uniform(1.0, 2.6), rng.uniform(0.6, 1.0)
    fold += am * np.sin(z * fz + ph + tw * np.sin(th * rng.integers(1, 3) + rng.uniform(0, 6.28)))
fold = (np.abs(fold / 2.5) ** 0.7 * np.sign(fold)) * (0.6 + 0.8 * sstep(0.16, 0.06, z))
bag = 0.0105 + 0.0035 * sstep(0.10, 0.20, z) + 0.0026 * fold
set_co(sleeve, Vs + Ns * bag[:, None])
# 捲起來的袖口：沿袖口邊界一圈，剖面是「外面翻折的厚邊 + 往內收到手套上的內襯」
bm = bmesh.new(); bm.from_mesh(sleeve.data); bm.verts.ensure_lookup_table()
bnd = [v for v in bm.verts if v.is_boundary and abs(v.co.z - (SLEEVE_Z + 0.0)) < 0.02 and v.co.z < SLEEVE_Z + 0.02]
loop = [bnd[0]]; seen = {bnd[0].index}
while True:
    nxt = [e.other_vert(loop[-1]) for e in loop[-1].link_edges if e.is_boundary and e.other_vert(loop[-1]).index not in seen]
    if not nxt: break
    loop.append(nxt[0]); seen.add(nxt[0].index)
c0 = Vector((0, 0, 0))
for v in loop: c0 += v.co
c0 /= len(loop)
PROF = []                                                                 # (徑向偏移, 沿手臂偏移)：從袖子表面開始，繞過外面的厚邊，再收進去
for k in range(9):
    a = math.pi * 0.5 - math.pi * 1.25 * k / 8                            # 90° → -135°
    PROF.append((0.0028 + 0.0046 * math.cos(a), 0.0090 + 0.0135 * math.sin(a)))
PROF = [(0.0, 0.020)] + PROF + [(-0.0060, 0.0020), (-0.0075, 0.0120)]
dl = bm.verts.layers.deform.active
rings = []
for v in loop:
    r = Vector((v.co.x - c0.x, v.co.y - c0.y, 0)); r.normalize()
    ring = []; ang = math.atan2(r.y, r.x)
    wob = 1.0 + 0.35 * math.sin(ang * 3 + 0.7) + 0.2 * math.sin(ang * 7 + 2.1)      # 捲起來的布不是正圓：厚薄不一
    for k, (dr, dz) in enumerate(PROF):
        s_ = wob if 0 < k < len(PROF) - 2 else 1.0
        nv = bm.verts.new(v.co + r * (dr * s_) + Vector((0, 0, dz + 0.0015 * math.sin(ang * 5 + 1.3) * (0 < k < len(PROF) - 2))))
        nv[dl].clear()
        for g, w in v[dl].items(): nv[dl][g] = w
        ring.append(nv)
    rings.append(ring)
n = len(rings)
for i in range(n):
    a, b = rings[i], rings[(i + 1) % n]
    for k in range(len(PROF) - 1):
        try: bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
        except ValueError: pass
bm.to_mesh(sleeve.data); bm.free(); sleeve.data.update()
dm = sleeve.modifiers.new('dec', 'DECIMATE'); dm.ratio = 0.56
bpy.context.view_layer.objects.active = sleeve; bpy.ops.object.modifier_apply(modifier='dec')
# 法線朝外
for ob in (glove, sleeve):
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    ob.select_set(False)
    for p in ob.data.polygons: p.use_smooth = True
# ---------- UV：兩個物件一起展開、一起排（手套的貼圖密度 2.3 倍）----------
glove.scale = (2.3, 2.3, 2.3); bpy.context.view_layer.update()
for ob in (glove, sleeve): ob.select_set(True)
bpy.context.view_layer.objects.active = glove
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0.006, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.006, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
glove.scale = (1, 1, 1); bpy.context.view_layer.update()
for ob in (glove, sleeve): ob.select_set(False)
# ---------- AO 烘焙（兩個物件互相遮）----------
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.device = 'CPU'
img = bpy.data.images.new('AO', 1024, 1024, alpha=False, float_buffer=True)
for ob in (glove, sleeve):
    m = bpy.data.materials.new('M_' + ob.name); m.use_nodes = True; ob.data.materials.append(m)
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m.node_tree.nodes.active = t
    ob.select_set(True)
bpy.context.view_layer.objects.active = glove
sc.render.bake.margin = 6; sc.world = bpy.data.worlds.new('w') if not sc.world else sc.world
bpy.ops.object.bake(type='AO', use_clear=True, margin=6)
ao = np.array(img.pixels[:]).reshape(1024, 1024, 4)[:, :, 0]
# ---------- 輸出 ----------
OUTD = {}
allV, allN, allUV, allW, allF, allK, base = [], [], [], [], [], [], 0
for kind, ob in enumerate((glove, sleeve)):
    me = ob.data; uvl = me.uv_layers.active.data
    V, N, W = arrays(ob)
    # 按角落（loop）展開：UV 接縫要拆頂點
    key = {}; vv, nn, uu, ww, ff = [], [], [], [], []
    for p in me.polygons:
        tri = []
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; uv = tuple(np.round(uvl[li].uv, 6))
            k = (vi, uv)
            if k not in key:
                key[k] = len(vv); vv.append(V[vi]); nn.append(N[vi]); uu.append(uv); ww.append(W[vi])
            tri.append(key[k])
        ff.append(tri)
    allV.append(np.array(vv)); allN.append(np.array(nn)); allUV.append(np.array(uu)); allW.append(np.array(ww)); allF.append(np.array(ff) + base); allK.append(np.full(len(vv), kind))
    base += len(vv)
V = np.concatenate(allV); N = np.concatenate(allN); UV = np.concatenate(allUV); Wt = np.concatenate(allW); F = np.concatenate(allF); K = np.concatenate(allK)
Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-9)
o = np.argsort(-Wt, 1)[:, :4]; w4 = np.take_along_axis(Wt, o, 1); w4 /= w4.sum(1, keepdims=True)
np.savez(OUT, V=V.astype(np.float32), N=N.astype(np.float32), UV=UV.astype(np.float32), F=F.astype(np.int32), K=K.astype(np.uint8),
         W=Wt.astype(np.float32), J4=o.astype(np.uint8), W4=w4.astype(np.float32), AO=ao.astype(np.float32))
print('glove/sleeve verts', [len(x) for x in allV], 'tris', [len(x) for x in allF], 'total tris', len(F))
if '--blend' in A: bpy.ops.wm.save_as_mainfile(filepath=A[A.index('--blend') + 1])
