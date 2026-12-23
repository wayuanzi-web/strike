"""Hero rifle master model builder.
python3 build_gun.py [--only name1,name2] [--force] [--mods p_lower,p_upper] [--clay] [--preview out.png --view right] [--out path.blend]
SDF parts are meshed (sparse marching cubes), decimated to a per-part triangle budget and cached in gun/cache/<name>.npz
with gradient normals and an SDF-Laplacian curvature attribute ('curv') used by the materials for edge wear / dust.
Output: /home/claude/hero/gun/hero_rifle.blend, collection G_Rifle, empty RifleRoot (same frame/origin as the
soldier's rifle: X right, Y muzzle, Z up, origin on the bore at the upper's rear face), hand-contact empties HC_*."""
import sys, os, json, math, time, importlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
# --root DIR: build another gun from the same kit (DIR's part modules / spec.py / gmat module shadow the ones here)
if '--root' in sys.argv:
    HERE = os.path.abspath(sys.argv[sys.argv.index('--root') + 1]); sys.path.insert(0, HERE)
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
import sdf as S

A = sys.argv[1:]
def opt(k, d=None):
    return A[A.index(k) + 1] if k in A else d
ONLY = set(opt('--only', '').split(',')) - {''}
FORCE = '--force' in A
OUT = opt('--out', f'{HERE}/hero_rifle.blend')
COLN = opt('--col', 'G_Rifle')
CACHE = f'{HERE}/cache'; os.makedirs(CACHE, exist_ok=True)
MODS = (opt('--mods') or 'p_lower,p_upper,p_handguard,p_barrel,p_stock,p_grip,p_mag,p_optic,p_small').split(',')
CLAY = '--clay' in A

bpy.ops.wm.read_factory_settings(use_empty=True)
col = bpy.data.collections.new(COLN); bpy.context.scene.collection.children.link(col)
root = bpy.data.objects.new('RifleRoot', None); col.objects.link(root)
root.empty_display_type = 'ARROWS'; root.empty_display_size = 0.1; root['rifle_root'] = True

if CLAY:
    class _C(dict):
        def __missing__(self, k):
            m = bpy.data.materials.get('clay_' + k) or bpy.data.materials.new('clay_' + k); self[k] = m; return m
    MATS = _C()
else:
    MATS = importlib.import_module(opt('--gmat', 'gmat')).build_all()

stats = []


def decimate(V, Fc, ratio):
    me = bpy.data.meshes.new('_dec')
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(len(Fc) * 3); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel())
    me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, len(Fc) * 3, 3, dtype=np.int32))
    me.update(calc_edges=True)
    ob = bpy.data.objects.new('_dec', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('D', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me2 = e.to_mesh()
    V2 = np.zeros(len(me2.vertices) * 3); me2.vertices.foreach_get('co', V2)
    me2.calc_loop_triangles()
    F2 = np.zeros(len(me2.loop_triangles) * 3, dtype=np.int32); me2.loop_triangles.foreach_get('vertices', F2)
    e.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return V2.reshape(-1, 3), F2.reshape(-1, 3)


def mesh_part(name, spec):
    mats = [MATS[m] for m in (spec['mat'] if isinstance(spec['mat'], (list, tuple)) else [spec['mat']])]
    if 'f' in spec:
        cf = f'{CACHE}/{name}.npz'
        if os.path.exists(cf) and not FORCE and name not in ONLY:
            d = np.load(cf); V, Fc, Nn = d['V'], d['F'], d['N']
            C = d['C'] if 'C' in d else None
            if C is None:
                C = S.curvature(spec['f'](), V); np.savez(cf, V=V, F=Fc, N=Nn, C=C)
        else:
            f = spec['f']()
            V, Fc, Nn = S.mesh_sdf(f, spec['bmin'], spec['bmax'], spec['h'], name=name)
            tgt = spec.get('tris', 250000)
            if len(Fc) > tgt * 1.2:
                V, Fc = decimate(V, Fc, tgt / len(Fc))
                Nn = S.normals(f, V, spec['h'] * 0.35)
                print(f'    decimated -> {len(Fc)}', flush=True)
            C = S.curvature(f, V)
            np.savez(cf, V=V, F=Fc, N=Nn, C=C)
        ob = S.to_blender(name, V, Fc, Nn, col, root, mats)
        at = ob.data.attributes.new('curv', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.asarray(C, np.float32))
    else:
        bm = bmesh.new(); spec['mesh'](bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.parent = root
        for m in mats: me.materials.append(m)
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(spec.get('sharp', 35)))
        if spec.get('bevel'):
            m = ob.modifiers.new('Bevel', 'BEVEL'); m.width = spec['bevel']; m.segments = spec.get('seg', 3)
            m.limit_method = 'ANGLE'; m.angle_limit = math.radians(spec.get('angle', 30)); m.harden_normals = True
            m.miter_outer = 'MITER_ARC'
    if spec.get('attr'):
        me = ob.data; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V)
        for an, av in spec['attr'](V.reshape(-1, 3)).items():
            at = me.attributes.new(an, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.asarray(av, np.float32))
    if spec.get('mag'): ob['mag_group'] = True
    if spec.get('fold'): ob['fold'] = True
    if spec.get('bolt'): ob['bolt'] = True
    if spec.get('node'): ob['node'] = spec['node']      # extra game node (LMG: cover / belt / herobelt)
    if spec.get('hide'): ob.hide_render = True
    stats.append((name, sum(len(p.vertices) - 2 for p in ob.data.polygons)))
    return ob


t0 = time.time()
for mn in MODS:
    mod = importlib.import_module(mn)
    for name, spec in mod.PARTS.items():
        mesh_part(name, spec)
print(f'built in {time.time() - t0:.0f}s')

# ---------------------------------------------------------------- anchors (hand contacts), root metadata
import spec as SP
def empty(name, loc, size=0.01):
    e = bpy.data.objects.new(name, None); e.empty_display_size = size; col.objects.link(e); e.parent = root; e.location = loc
    return e
HC = {
    'HC_GripCentre': tuple(SP.grip_anchor()), 'HC_GripTop': tuple(SP.GRIP_TOP),
    'HC_Support': tuple(SP.support_anchor()), 'HC_SupportRear': (0.0, 0.250, 0.0), 'HC_SupportFront': (0.0, 0.420, 0.0),
    'HC_TriggerFace': (0.0, 0.0716, -0.0545), 'HC_Cheek': (0.0, -0.150, 0.032), 'HC_Shoulder': (0.0, SP.BUTT_Y, -0.034),
}
for k, v in HC.items(): empty(k, v)
src = '/home/claude/hero/rifle.blend'       # soldier rifle: copy its grip offset so this model can replace it
if os.path.exists(src):
    with bpy.data.libraries.load(src, link=False) as (s, d):
        d.objects = ['RifleRoot']
    o = d.objects[0]
    for k in ('wrist_offset', 'grip_bone'):
        if k in o: root[k] = o[k]
    bpy.data.objects.remove(o)
else:
    print('NOTE: rifle.blend not found; RifleRoot has no wrist_offset (re-run when it exists)')
root['hand_contacts'] = json.dumps({
    'grip_centre': list(map(float, SP.grip_anchor())), 'grip_top': list(map(float, SP.GRIP_TOP)),
    'grip_axis_down': list(map(float, SP.GRIP_AX)), 'grip_forward': list(map(float, SP.GRIP_FWD)),
    'support_centre': [0.0, SP.SUPPORT_Y, 0.0], 'support_zone_y': [0.250, 0.420], 'handguard_apothem': 0.0200,
    'trigger_face': [0.0, 0.0716, -0.0545], 'cheek_weld': [0.0, -0.150, 0.032], 'butt_centre': [0.0, SP.BUTT_Y, -0.034]})

tris = sum(t for _, t in stats)
print('parts', len(stats), 'tris', tris)
for n, t in sorted(stats, key=lambda a: -a[1])[:12]: print(f'   {n:24s} {t}')
json.dump({'tris': tris, 'parts': stats, 'hand_contacts': HC}, open(f'{HERE}/stats.json', 'w'), indent=0)

pv = opt('--preview')
if pv:
    import preview; preview.render(pv, opt('--view', 'right'), col)
else:
    bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=False, compress=False)
    print('saved', OUT)
