"""Product-photo renders of the hero rifle (master model).
python3 render_gun.py VIEW [OUT.png] [--spp N] [--w PX] [--blend path] [--col G_Rifle] [--exp EV] [--key K]
VIEW: right left q34f q34r top recv recvL muzzle optic magwell stock grip mag   (comma list or 'all')
The studio rig is built in a camera-relative frame (rotated with the view azimuth) so every view gets the same
lighting: big soft key disk (casts the floor shadow), overhead strip (long gradient highlights on rail/barrel),
broad front sheen panel, two rim strips, weak fill and kicker, a glow spot on the backdrop, Poly Haven CC0 studio
HDRI (studio_small_09) for reflections only, dark charcoal coved cyclorama.  Renders: /home/claude/hero/out/gun_<view>.png"""
import sys, os, math, time
import bpy
from mathutils import Vector, Matrix, Euler

A = sys.argv[1:]
def opt(k, d):
    return A[A.index(k) + 1] if k in A else d
VIEW = A[0] if A else 'right'
SPP = int(opt('--spp', 96)); W = int(opt('--w', 1200))
BLEND = opt('--blend', '/home/claude/hero/gun/hero_rifle.blend'); COL = opt('--col', 'G_Rifle')
HERO = '/home/claude/hero'

# view: azimuth (deg, 0 = camera on the rifle's right side), elevation, target (rifle-local), frame width (m), lens, aspect
VIEWS = {
    'right':   (0, 1.2, (0, 0.17, -0.040), 0.90, 100, 0.56),
    'left':    (180, 3, (0, 0.17, -0.040), 0.90, 85, 0.56),
    'q34f':    (36, 11, (0, 0.20, -0.04), 0.86, 95, 0.62),
    'q34r':    (-140, 18, (0, 0.13, -0.04), 0.86, 70, 0.62),
    'top':     (0, 90, (0, 0.17, -0.02), 0.90, 85, 0.42),
    'recv':    (22, 10, (0.0, 0.085, -0.020), 0.22, 100, 0.66),
    'recvL':   (-158, 10, (0.0, 0.075, -0.022), 0.22, 100, 0.66),
    'muzzle':  (35, 12, (0.0, 0.50, 0.0), 0.15, 100, 0.66),
    'optic':   (28, 18, (0.0, 0.095, 0.055), 0.14, 100, 0.66),
    'magwell': (25, -6, (0.0, 0.125, -0.075), 0.17, 100, 0.75),
    'stock':   (-30, 12, (0.0, -0.13, -0.025), 0.22, 100, 0.66),
    'grip':    (-15, 4, (0.0, 0.03, -0.065), 0.16, 100, 0.75),
    'bore':    (88.6, 0.6, (0.0, 0.4985, 0.0), 0.0135, 100, 0.75),
    'mag':     (34, 18, (0.0, 0.010, -0.112), 0.27, 100, 0.80),
    'hand':    (-28, 14, (0.03, 0.0, -0.06), 0.30, 100, 0.66),      # 手套特寫（arm_hero.py）
    'handL':   (150, 10, (-0.01, 0.03, -0.07), 0.28, 100, 0.66),
}
if '--viewset' in A and opt('--viewset', '') == 'carbine':
    VIEWS.update({
        'right':   (0, 1.2, (0, 0.11, -0.045), 0.80, 100, 0.56),
        'left':    (180, 3, (0, 0.11, -0.045), 0.80, 85, 0.56),
        'q34f':    (36, 11, (0, 0.13, -0.045), 0.76, 95, 0.62),
        'q34r':    (-140, 18, (0, 0.08, -0.04), 0.76, 70, 0.62),
        'top':     (0, 90, (0, 0.11, -0.02), 0.80, 85, 0.42),
        'optic':   (30, 16, (0.0, 0.086, 0.050), 0.14, 100, 0.66),
        'stock':   (-35, 14, (0.0, -0.12, -0.030), 0.30, 100, 0.66),
        'stockF':  (-150, 16, (-0.02, 0.04, -0.030), 0.36, 100, 0.66),
        'muzzle':  (35, 12, (0.0, 0.40, 0.0), 0.15, 100, 0.66),
        'hg':      (25, -8, (0.0, 0.30, -0.015), 0.20, 100, 0.66),
        'holoR':   (-99, 3, (0.0, 0.115, 0.0625), 0.075, 100, 0.66),
    })
if '--viewset' in A and opt('--viewset', '') == 'sniper':
    VIEWS.update({
        'right':   (0, 1.2, (0, 0.27, -0.030), 1.30, 100, 0.50),
        'left':    (180, 3, (0, 0.27, -0.030), 1.30, 85, 0.50),
        'q34f':    (36, 11, (0, 0.30, -0.030), 1.22, 95, 0.56),
        'q34r':    (-140, 18, (0, 0.22, -0.02), 1.20, 70, 0.56),
        'recv':    (24, 10, (0.0, 0.085, -0.012), 0.26, 100, 0.66),
        'optic':   (28, 16, (0.0, 0.110, 0.060), 0.34, 100, 0.66),
        'scopeR':  (-120, 6, (0.0, -0.050, 0.068), 0.14, 100, 0.66),
        'stock':   (-35, 12, (0.0, -0.17, -0.040), 0.34, 100, 0.66),
        'muzzle':  (35, 12, (0.0, 0.83, 0.0), 0.15, 100, 0.66),
        'bipod':   (25, -10, (0.0, 0.62, -0.050), 0.30, 100, 0.66),
        'mag':     (34, 18, (0.0, 0.000, -0.150), 0.17, 100, 0.80),
        'bolt':    (35, 16, (0.02, 0.020, 0.008), 0.24, 100, 0.66),
    })
if '--viewset' in A and opt('--viewset', '') == 'smg':
    VIEWS.update({
        'right':   (0, 2, (0, 0.07, -0.075), 0.70, 100, 0.56),
        'left':    (180, 3, (0, 0.07, -0.075), 0.70, 85, 0.56),
        'q34f':    (36, 12, (0, 0.09, -0.070), 0.66, 95, 0.62),
        'q34r':    (-140, 18, (0, 0.06, -0.06), 0.66, 70, 0.62),
        'recv':    (24, 10, (0.0, 0.110, -0.020), 0.22, 100, 0.66),
        'optic':   (28, 16, (0.0, 0.075, 0.040), 0.12, 100, 0.66),
        'muzzle':  (35, 12, (0.0, 0.320, 0.0), 0.13, 100, 0.66),
        'stock':   (-35, 12, (0.0, -0.120, -0.025), 0.24, 100, 0.66),
        'mag':     (34, 18, (0.0, 0.000, -0.110), 0.24, 100, 0.80),
    })
if '--viewset' in A and opt('--viewset', '') == 'pistol':
    VIEWS.update({
        'right':   (0, 2, (0, 0.085, -0.050), 0.30, 100, 0.66),
        'left':    (180, 3, (0, 0.085, -0.050), 0.30, 100, 0.66),
        'q34f':    (36, 14, (0, 0.090, -0.050), 0.30, 100, 0.66),
        'q34r':    (-140, 18, (0, 0.080, -0.050), 0.30, 100, 0.66),
        'top':     (0, 90, (0, 0.090, 0.0), 0.30, 100, 0.5),
        'slide':   (25, 14, (0.0, 0.060, 0.005), 0.14, 100, 0.66),
        'muzzle':  (40, 10, (0.0, 0.175, -0.008), 0.08, 100, 0.66),
        'grip':    (-20, 4, (0.0, 0.020, -0.075), 0.14, 100, 0.75),
        'rear':    (-80, 6, (0.0, 0.000, 0.012), 0.08, 100, 0.66),
        'lock':    (30, 12, (0.0, 0.070, -0.030), 0.26, 100, 0.66),
    })
if '--viewset' in A and opt('--viewset', '') == 'shotgun':
    VIEWS.update({
        'right':   (0, 2, (0, 0.17, -0.050), 1.05, 100, 0.50),
        'left':    (180, 3, (0, 0.17, -0.050), 1.05, 100, 0.50),
        'q34f':    (36, 12, (0, 0.19, -0.050), 1.00, 95, 0.56),
        'recv':    (24, 10, (0.0, 0.090, -0.015), 0.24, 100, 0.66),
        'saddle':  (-150, 8, (0.0, 0.100, -0.012), 0.20, 100, 0.66),
        'forend':  (30, -6, (0.0, 0.390, -0.025), 0.26, 100, 0.66),
        'muzzle':  (35, 12, (0.0, 0.620, -0.010), 0.14, 100, 0.66),
        'stock':   (-35, 12, (0.0, -0.160, -0.050), 0.32, 100, 0.66),
        'sights':  (-95, 6, (0.0, 0.050, 0.035), 0.08, 100, 0.66),
    })
if '--viewset' in A and opt('--viewset', '') == 'assault':
    VIEWS.update({
        'right':   (0, 2, (0, 0.17, -0.060), 0.98, 100, 0.56),
        'q34f':    (36, 14, (0, 0.165, -0.050), 0.92, 95, 0.56),
        'q34l':    (146, 18, (0, 0.165, -0.050), 0.92, 95, 0.56),
        'recv':    (28, 16, (0.0, 0.125, -0.012), 0.30, 100, 0.56),
        'recvL':   (-150, 14, (0.0, 0.120, -0.018), 0.30, 100, 0.56),
        'front':   (34, 12, (0.0, 0.430, 0.006), 0.42, 100, 0.56),
        'wood':    (30, 24, (0.0, 0.325, 0.002), 0.20, 100, 0.56),
        'stock':   (-36, 16, (0.0, -0.140, -0.045), 0.32, 100, 0.56),
        'mag':     (30, 6, (0.0, 0.000, -0.135), 0.30, 100, 0.56),
        'sights':  (-93, 4.5, (0.0, 0.200, 0.040), 0.09, 100, 0.56),
    })
if '--viewset' in A and opt('--viewset', '') == 'bullpup':
    VIEWS.update({
        'right':   (0, 2, (0, 0.065, -0.040), 0.84, 100, 0.56),
        'left':    (180, 2, (0, 0.065, -0.040), 0.84, 100, 0.56),
        'q34f':    (36, 14, (0, 0.060, -0.035), 0.78, 95, 0.56),
        'q34l':    (146, 18, (0, 0.060, -0.035), 0.78, 95, 0.56),
        'port':    (-28, 14, (0.0, -0.130, 0.000), 0.26, 100, 0.56),
        'optic':   (-140, 20, (0.0, 0.060, 0.060), 0.28, 100, 0.56),
        'handle':  (152, 16, (0.0, 0.190, 0.000), 0.26, 100, 0.56),
        'front':   (34, 12, (0.0, 0.330, 0.000), 0.30, 100, 0.56),
        'grip':    (24, 8, (0.0, 0.060, -0.080), 0.30, 100, 0.56),
        'mag':     (30, 6, (0.0, 0.000, -0.135), 0.30, 100, 0.56),
        'sights':  (-90, 0, (0.0, 0.050, 0.079), 0.075, 100, 0.56),
    })
if '--viewset' in A and opt('--viewset', '') == 'dmr':
    VIEWS.update({
        'right':   (0, 2, (0, 0.262, -0.020), 1.22, 100, 0.46),
        'q34f':    (36, 14, (0, 0.235, -0.015), 1.10, 95, 0.56),
        'q34l':    (146, 18, (0, 0.235, -0.015), 1.10, 95, 0.56),
        'recv':    (30, 16, (0.0, 0.095, 0.010), 0.32, 100, 0.56),
        'recvL':   (-150, 16, (0.0, 0.080, 0.020), 0.34, 100, 0.56),
        'scope':   (40, 26, (0.010, 0.075, 0.060), 0.30, 100, 0.56),
        'stock':   (-36, 14, (0.0, -0.150, -0.040), 0.32, 100, 0.56),
        'hand':    (30, 8, (0.0, 0.360, -0.006), 0.36, 100, 0.56),
        'brake':   (36, 14, (0.0, 0.745, 0.000), 0.20, 100, 0.56),
        'mag':     (30, 6, (0.0, 0.000, -0.135), 0.30, 100, 0.56),
    })
if '--viewset' in A and opt('--viewset', '') == 'lmg':
    VIEWS.update({
        'right':   (0, 2, (0, 0.205, -0.050), 1.10, 100, 0.56),
        'left':    (180, 3, (0, 0.205, -0.050), 1.10, 100, 0.56),
        'q34f':    (36, 14, (0, 0.20, -0.045), 1.02, 95, 0.56),
        'q34l':    (146, 20, (0, 0.20, -0.045), 1.02, 95, 0.56),
        'feed':    (-146, 20, (0.0, 0.135, -0.018), 0.30, 100, 0.56),
        'recv':    (30, 16, (0.0, 0.130, -0.005), 0.32, 100, 0.56),
        'front':   (34, 12, (0.0, 0.500, -0.012), 0.46, 100, 0.56),
        'optic':   (-128, 16, (0.0, 0.040, 0.050), 0.20, 100, 0.56),
        'stock':   (-34, 14, (0.0, -0.160, -0.040), 0.36, 100, 0.56),
        'open':    (-140, 30, (0.0, 0.140, 0.020), 0.34, 100, 0.56),
    })
FLOOR_Z = float(opt('--floorz', -0.200))


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
        dst.collections = [COL]
    col = dst.collections[0]; s.collection.children.link(col)
    if '--remat' in A:          # rebuild materials from gmat.py (iterate on shading without rebuilding the meshes)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        for m in list(bpy.data.materials):
            if m.name.startswith('G_'): m.name = m.name + '_old'
        if '--root' in A: sys.path.insert(0, opt('--root', ''))
        import importlib; importlib.import_module(opt('--gmat', 'gmat')).build_all()
        for o in col.objects:
            if o.type != 'MESH': continue
            for sl in o.material_slots:
                if sl.material and sl.material.name.endswith('_old'):
                    sl.material = bpy.data.materials.get(sl.material.name[:-4], sl.material)
    return s, col


def mat_backdrop():
    m = bpy.data.materials.new('S_Backdrop'); m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.030, 0.031, 0.034, 1); bs.inputs['Roughness'].default_value = 0.55
    bs.inputs['Specular IOR Level'].default_value = 0.3
    return m


def cyclorama(s, parent, mat):
    import bmesh
    bm = bmesh.new()
    R = 0.45; wall_y = 1.6
    prof = [(-3.0, FLOOR_Z), (wall_y - R - 0.01, FLOOR_Z)]
    for i in range(0, 13):
        a = math.radians(90 * i / 12)
        prof.append((wall_y - R + R * math.sin(a), FLOOR_Z + R - R * math.cos(a)))
    prof.append((wall_y, 3.0))
    rows = [[bm.verts.new((x, y, z)) for y, z in prof] for x in (-4.0, 4.0)]
    for j in range(len(prof) - 1):
        bm.faces.new((rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]))
    me = bpy.data.meshes.new('S_Cyc'); bm.to_mesh(me); bm.free(); me.shade_smooth()
    o = bpy.data.objects.new('S_Cyc', me); o.data.materials.append(mat); s.collection.objects.link(o); o.parent = parent
    return o


def area(s, parent, name, loc, target, energy, shape, size, size_y=None, col=(1, 1, 1), spread=180):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = col; l.shape = shape; l.size = size
    if size_y: l.size_y = size_y
    l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l); s.collection.objects.link(o); o.parent = parent
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False
    return o


def world(s):
    w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes
    env = N.new('ShaderNodeTexEnvironment'); hp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hdri', 'studio.hdr')
    if not os.path.exists(hp): hp = f'{HERO}/hdri/studio.hdr'
    env.image = bpy.data.images.load(hp)
    mp = N.new('ShaderNodeMapping'); tc = N.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(float(opt('--hdrirot', 70))))
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], N['Background'].inputs['Color'])
    N['Background'].inputs['Strength'].default_value = float(opt('--hdri', 0.05))


def main(view, out):
    t0 = time.time()
    s, col = setup_scene()
    az, el, tgt, fw, lens, asp = VIEWS[view]
    if view == 'mag':          # magazine pulled out, standing on the floor, rest of the rifle hidden
        for o in col.objects:
            if o.type != 'MESH': continue
            if o.get('mag_group'):
                ms = [m for m in col.objects if m.get('mag_group') and m.type == 'MESH']
                zmin = min(v.co.z for m in ms for v in m.data.vertices); yc = sum(v.co.y for v in ms[0].data.vertices) / len(ms[0].data.vertices)
                o.matrix_world = Matrix.Translation((0.0, -yc, FLOOR_Z - zmin)) @ Matrix.Rotation(math.radians(-8), 4, 'Z')
            else:
                o.hide_render = True
    if '--fold' in A or view == 'stockF':     # side-folding stock: rotate the fold group about the vertical hinge pin
        import importlib.util
        hp = Vector((-0.0215, -0.0405, 0.0))
        Mf = Matrix.Translation(hp) @ Matrix.Rotation(math.radians(-float(opt('--foldang', 178))), 4, 'Z') @ Matrix.Translation(-hp)
        for o in col.objects:
            if o.get('fold'): o.matrix_world = Mf @ o.matrix_world
    if view == 'open':   # LMG feed cover swung open about its front hinge
        hy, hz = map(float, opt('--hinge', '0.2400,0.0205').split(','))
        H = Vector((0, hy, hz)); Mo = Matrix.Translation(H) @ Matrix.Rotation(math.radians(-72), 4, 'X') @ Matrix.Translation(-H)
        for o in col.objects:
            if o.get('node') == 'cover': o.matrix_world = Mo @ o.matrix_world
    if '--pump' in A:   # shotgun: forend (bolt-tagged) racked back
        for o in col.objects:
            if o.get('bolt'): o.matrix_world = Matrix.Translation((0, -0.070, 0)) @ o.matrix_world
    if '--slideback' in A or view == 'lock':   # pistol slide locked back (bolt-tagged parts slide 30 mm rearward)
        for o in col.objects:
            if o.get('bolt'): o.matrix_world = Matrix.Translation((0, -float(opt('--travel', 0.030)), 0)) @ o.matrix_world
    if '--boltopen' in A or view == 'bolt':    # bolt-action: handle up 60 deg about the bore, pulled back 80 mm
        Mb = Matrix.Translation((0, -0.080, 0)) @ Matrix.Rotation(math.radians(-60), 4, 'Y')
        for o in col.objects:
            if o.get('bolt'): o.matrix_world = Mb @ o.matrix_world
    REST = view in ('right', 'q34f') and '--float' not in A and opt('--viewset', '') not in ('lmg', 'assault', 'bullpup', 'dmr')
    if REST:     # rest the rifle on a matte surface: magazine floorplate + stock toe both touching the floor
        import numpy as np
        root = [o for o in col.objects if o.get('rifle_root')][0]
        def verts(names):
            out = []
            for o in col.objects:
                if o.name in names:
                    v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); out.append(v.reshape(-1, 3))
            return np.vstack(out)
        Vm = verts({'G_Magazine'}); Vs = verts({'G_Stock', 'G_ButtPad'})
        def zmin(V, a): return (V[:, 1] * math.sin(a) + V[:, 2] * math.cos(a)).min()
        lo, hi = 0.0, math.radians(30)
        for _ in range(40):
            a = (lo + hi) / 2
            if zmin(Vm, a) < zmin(Vs, a): lo = a
            else: hi = a
        a = (lo + hi) / 2; dz = FLOOR_Z - min(zmin(Vm, a), zmin(Vs, a)) + 0.0002
        Mr = Matrix.Translation((0, 0, dz)) @ Matrix.Rotation(a, 4, 'X')
        root.matrix_world = Mr; tgt = tuple(Mr @ Vector(tgt) + Vector((0, 0, 0.012)))
        print(f'rest tilt {math.degrees(a):.1f} deg', flush=True)
    rig = bpy.data.objects.new('S_Rig', None); s.collection.objects.link(rig)
    rig.rotation_euler = (0, 0, math.radians(az) + math.pi / 2)
    tgt_v = Vector(tgt)
    cam = bpy.data.cameras.new('S_Cam'); cam.lens = lens; cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36
    co = bpy.data.objects.new('S_Cam', cam); s.collection.objects.link(co); s.camera = co
    dist = fw / 2 / math.tan(math.atan(18.0 / lens))
    d = Vector((math.cos(math.radians(el)) * math.cos(math.radians(az)), math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))))
    co.location = tgt_v + d * dist
    co.rotation_euler = (tgt_v - co.location).to_track_quat('-Z', 'Y').to_euler()
    if el > 75:   # straight down, muzzle to the right
        co.location = tgt_v + Vector((0, 0, dist)); co.rotation_euler = Euler((0, 0, math.pi / 2), 'XYZ')
    cam.clip_start = 0.01; cam.clip_end = 30
    close = fw < 0.3
    if REST:                      # shallow DOF, focus on the receiver
        cam.dof.use_dof = True; cam.dof.focus_distance = (co.location - Vector(tgt) + Vector((0, 0, 0))).length if view == 'right' else \
            (co.location - (root.matrix_world @ Vector((0.012, 0.085, -0.01)))).length
        cam.dof.aperture_fstop = float(opt('--fstop', 4.0 if view == 'right' else 2.8))
    elif close or '--dof' in A:
        cam.dof.use_dof = True; cam.dof.focus_distance = dist
        cam.dof.aperture_fstop = float(opt('--fstop', 16 if close else 16))
    if el < 75:
        cyclorama(s, rig, mat_backdrop())
    else:
        import bmesh
        fl = bpy.data.objects.new('S_Floor', bpy.data.meshes.new('S_Floor')); s.collection.objects.link(fl)
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3.0); bm.to_mesh(fl.data); bm.free()
        fl.location = (0, 0, FLOOR_Z); bd = mat_backdrop(); bd.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.016, 0.017, 0.019, 1); fl.data.materials.append(bd)
    k = float(opt('--key', 1.0))
    if view == 'bore':     # light the rifling: small warm emitter just past the dark chamber stop, focus on the crown
        pl = bpy.data.lights.new('L_BoreLamp', 'POINT'); pl.energy = float(opt('--lamp', 0.00025)); pl.shadow_soft_size = 0.0008; pl.color = (1.0, 0.93, 0.85)
        po = bpy.data.objects.new('L_BoreLamp', pl); s.collection.objects.link(po); po.location = (0.0, 0.4745, 0.0); po.visible_camera = False
        cam.dof.use_dof = False; cam.clip_start = 0.002
    if el > 75:            # top view: raking key from the rifle's right side + a weaker opposite rake; no flat overhead fill
        area(s, None, 'L_RakeR', (1.2, 0.15, 0.13), (0, 0.15, 0), 40 * k, 'RECTANGLE', 0.35, 2.2, col=(1.0, 0.97, 0.93), spread=50)
        area(s, None, 'L_RakeL', (-1.3, 0.25, 0.20), (0, 0.15, 0), 9 * k, 'RECTANGLE', 0.3, 2.2, col=(0.9, 0.95, 1.0), spread=50)
        area(s, None, 'L_TopSoft', (0.3, 0.1, 1.6), (0, 0.15, 0), 7 * k, 'RECTANGLE', 1.6, 0.6)
        world(s)
        _finish(s, view, out, asp, t0); return
    # rig frame: camera on -Y, +Z up
    if REST:   # big soft key from upper front (~35 deg), gentle falloff on the backdrop
        area(s, rig, 'L_Key', (-0.6, -1.55, 1.15), (0, 0.1, -0.05), 34 * k, 'DISK', 1.5, col=(1.0, 0.97, 0.93))
    else:
        area(s, rig, 'L_Key', (-0.55, -0.70, 1.30), (0, 0, 0), 20 * k, 'DISK', 0.6, col=(1.0, 0.97, 0.93))
    area(s, rig, 'L_Top', (0.0, 0.12, 1.35), (0, 0.10, 0), 17 * k, 'RECTANGLE', 2.4, 0.40)
    area(s, rig, 'L_Front', (0.25, -1.7, 0.55), (0, 0, 0), float(opt('--front', 32)) * k * (0.6 if REST else 1.0), 'RECTANGLE', 1.8, 0.7, col=(1.0, 0.99, 0.97))
    area(s, rig, 'L_RimL', (-1.4, 1.0, 0.40), (0, 0, 0), 22 * k, 'RECTANGLE', 0.30, 1.6, col=(0.92, 0.96, 1.0))
    area(s, rig, 'L_RimR', (1.5, 0.8, 0.60), (0, 0, 0), 19 * k, 'RECTANGLE', 0.30, 1.6, col=(0.92, 0.96, 1.0))
    area(s, rig, 'L_Fill', (1.3, -1.4, 0.05), (0, 0, 0), 3.0 * k, 'DISK', 1.8, col=(0.95, 0.97, 1.0))
    area(s, rig, 'L_Kick', (0.0, -1.0, -0.20), (0, 0, -0.05), 1.3 * k, 'RECTANGLE', 2.0, 0.3)
    if el < 75:
        area(s, rig, 'L_Glow', (0.0, 0.7, 0.05), (0, 1.6, 0.25), 4.5 * k, 'DISK', 0.9, col=(0.85, 0.9, 1.0), spread=60)
    world(s)
    _finish(s, view, out, asp, t0)


def _finish(s, view, out, asp, t0):
    s.render.engine = 'CYCLES'; cy = s.cycles; cy.device = 'CPU'
    cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
    cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.max_bounces = 8; cy.glossy_bounces = 4; cy.transmission_bounces = 8; cy.diffuse_bounces = 3
    cy.caustics_reflective = False; cy.caustics_refractive = False
    s.render.resolution_x = W; s.render.resolution_y = int(round(W * asp / 2) * 2); s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = opt('--look', 'AgX - Medium High Contrast')
    except TypeError: pass
    s.view_settings.exposure = float(opt('--exp', 0.0))
    s.render.image_settings.file_format = 'PNG'
    s.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print(f'rendered {out} in {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    views = list(VIEWS) if VIEW == 'all' else VIEW.split(',')
    for v in views:
        out = A[1] if len(A) > 1 and not A[1].startswith('--') and len(views) == 1 else f"{HERO}/out/{opt('--prefix', 'gun')}_{v}.png"
        main(v, out)
