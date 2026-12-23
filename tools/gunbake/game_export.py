"""Game-ready LODs of the hero rifle: decimated low meshes, UV atlas, bake from the hero (Cycles), GLB export.
python3 game_export.py [fp|tp|all] [--samples-ao N]
  FP: ~20k tris, 2048^2 atlas (body + magazine share it; magazine is a separate node 'mag' for the reload anim),
      lens node 'lens' (glass, untextured), red dot node 'dot' (emissive).
  TP: ~2.5k tris, 512^2 atlas, one node 'body' (magazine included), lens baked dark.
Textures: basecolor (sRGB, wear/soot/dust baked in), tangent normal (OpenGL +Y), ORM (R=AO, G=roughness, B=metallic).
Frame: glTF Y-up export of the rifle-local frame -> glTF (X right, Y up, -Z = muzzle); origin on the bore at the
rear face of the upper receiver; metres (real size). Output: gun/game/rifle_{fp,tp}.glb (+ preview PNGs of the maps)."""
import sys, os, math, time
import numpy as np
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
_A = sys.argv[1:]
def _o(k, d): return _A[_A.index(k) + 1] if k in _A else d
BLEND = _o('--blend', f'{HERE}/hero_rifle.blend'); COLN = _o('--col', 'G_Rifle'); NAME = _o('--name', 'rifle')
OUT = _o('--outdir', f'{HERE}/game'); os.makedirs(OUT, exist_ok=True)
AO_DIST = float(_o('--aodist', 0.012)); OPTIC_Z = float(_o('--optic-z', 0.0675))
A = sys.argv[1:]
WHICH = A[0] if A and not A[0].startswith('--') else 'all'
def opt(k, d):
    return A[A.index(k) + 1] if k in A else d
AO_SPP = int(opt('--samples-ao', 16)); EMIT_SPP = int(opt('--spp', 2))

SKIP = {'G_Rifling', 'G_LensRear', 'G_LensFront', 'G_Dot', 'G_MagGlass', 'G_ReflexGlass'}                    # never part of the baked body
LOW_IMPORT = {'G_Slide': 2.2, 'G_GripPanels': 1.4, 'G_BCG': 0.5, 'G_Bolt': 3.0, 'G_Magazine': 1.6, 'G_OpticInner': 0.2, 'G_BoreDark': 0.2, 'G_CoverSpring': 0.3, 'G_HingeRod': 0.3, 'G_HingeClip': 0.2,
              'G_MagPrimers': 0.3, 'G_MagFollower': 0.3, 'G_Washer': 0.4, 'G_StockQDInserts': 0.4, 'G_HGQDInserts': 0.5,
              'G_Upper': 1.6, 'G_Lower': 1.6, 'G_Handguard': 1.4, 'G_OpticBody': 1.4, 'G_Mount': 1.2, 'G_Muzzle': 1.3, 'G_Magazine': 1.3,
              'G_Grip': 1.2, 'G_Stock': 1.2, 'G_OpticCaps': 1.1,
              'G_Forend': 1.6, 'G_Saddle': 1.3, 'G_SaddleHulls': 1.2, 'G_SaddleHullsG': 1.2, 'G_Ghost': 1.3, 'G_ActionBars': 0.3, 'G_SaddleScrews': 0.3,
              'G_Cover': 1.8, 'G_CoverPawl': 0.7, 'G_CoverLatch': 0.7, 'G_Rivets': 0.5, 'G_Shield': 1.5, 'G_Pouch': 1.2, 'G_PouchStraps': 0.9, 'G_BoxFrame': 1.2, 'G_Bipod': 0.8, 'G_Handle': 1.0, 'G_RndCase': 5.0, 'G_RndBullet': 3.5, 'G_RndLink': 5.0, 'G_BipodHW': 0.4, 'G_Rest': 0.7,
              'G_TopCover': 1.6, 'G_Carrier': 1.6, 'G_HGLower': 1.3, 'G_HGUpper': 1.3, 'G_RearSight': 2.2, 'G_FrontSight': 1.8, 'G_CoverButton': 0.6, 'G_Selector': 0.9, 'G_Ferrules': 0.9}
TP_SKIP = {'G_PlateScrews', 'G_Controls', 'G_ChassisScrews', 'G_RailBase', 'G_Spacers', 'G_BipodFeet', 'G_StockHW', 'G_OpticButtons', 'G_BoltRelR', 'G_OpRod', 'G_CoverSpring', 'G_HingeRod', 'G_HingeClip', 'G_MagPrimers', 'G_MagFollower', 'G_MagCases', 'G_MagBullets', 'G_Washer',
           'G_StockQDInserts', 'G_HGQDInserts', 'G_HGScrews', 'G_MountHW', 'G_OpticInner', 'G_Pins', 'G_MagRelease', 'G_BoltCatch', 'G_StockPins', 'G_SaddleScrews', 'G_ActionBars', 'G_CoverPawl', 'G_CoverLatch', 'G_Rivets', 'G_BipodHW', 'G_BeltLinks', 'G_CoverButton'}
UV_W = {'G_Slide': 2.0, 'G_GripPanels': 2.0, 'G_OpticPlate': 1.3, 'G_PlateScrews': 0.3, 'G_Controls': 0.8,
        'G_Chassis': 2.0, 'G_Receiver': 2.0, 'G_Bolt': 1.6, 'G_Rail': 1.0, 'G_RailBase': 0.6, 'G_Barrel': 1.3, 'G_Bipod': 1.0, 'G_Spacers': 0.6, 'G_ChassisScrews': 0.4, 'G_BipodFeet': 0.6,
        'G_AFG': 2.0, 'G_StockBlock': 1.3, 'G_StockLeaf': 1.0, 'G_Cheek': 1.3, 'G_OpRod': 0.3, 'G_StockHW': 0.5, 'G_BoltRelR': 0.5, 'G_OpticButtons': 1.0,
        'G_Upper': 2.0, 'G_Lower': 2.0, 'G_Handguard': 2.0, 'G_Magazine': 2.0, 'G_Grip': 2.0, 'G_OpticBody': 2.0, 'G_OpticCaps': 2.0, 'G_Mount': 2.0,
        'G_Stock': 1.3, 'G_Muzzle': 1.3, 'G_ChargingHandle': 1.3, 'G_BUISRear': 1.3, 'G_BUISFront': 1.3, 'G_DustCover': 1.3, 'G_FAKnob': 1.3,
        'G_BCG': 0.3, 'G_OpticInner': 0.3, 'G_BoreDark': 0.3, 'G_MagFollower': 0.3, 'G_MagPrimers': 0.3, 'G_CoverSpring': 0.3, 'G_HingeRod': 0.3,
        'G_HingeClip': 0.3, 'G_Washer': 0.3, 'G_StockQDInserts': 0.3, 'G_HGQDInserts': 0.3, 'G_StockPins': 0.3, 'G_Pins': 0.5, 'G_GasTube': 0.5, 'G_BarrelNut': 0.6,
        'G_Forend': 2.0, 'G_Saddle': 1.5, 'G_SaddleHulls': 1.4, 'G_SaddleHullsG': 1.4, 'G_SaddleHeads': 1.2, 'G_Ghost': 1.4, 'G_TubeCap': 1.0, 'G_MagTube': 1.0,
        'G_ActionBars': 0.3, 'G_SaddleScrews': 0.3,
        'G_Cover': 2.2, 'G_CoverPawl': 0.7, 'G_CoverLatch': 1.0, 'G_Rivets': 0.6, 'G_Shield': 1.4, 'G_Pouch': 1.5, 'G_PouchStraps': 1.5, 'G_BoxFrame': 1.6, 'G_Bipod': 0.6, 'G_BipodMount': 0.6, 'G_Handle': 1.4,
        'G_RndCase': 5.0, 'G_RndBullet': 4.0, 'G_RndLink': 5.0, 'G_GasBlock': 0.9, 'G_ButtPad': 0.5, 'G_Rest': 0.9, 'G_ChargingHandle': 1.0,
        'G_TopCover': 2.2, 'G_Carrier': 1.4, 'G_HGLower': 2.0, 'G_HGUpper': 2.0, 'G_RearSight': 2.4, 'G_FrontSight': 1.2, 'G_Selector': 1.1, 'G_Ferrules': 1.0, 'G_MagRelease': 0.5}
OPTIC = {'G_OpticBody', 'G_OpticCaps', 'G_Mount'}
MAG = {'G_Magazine', 'G_MagCases', 'G_MagBullets', 'G_MagPrimers', 'G_MagFollower'}


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def open_hero():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    hi = {o.name: o for o in bpy.data.collections[COLN].objects if o.type == 'MESH'}
    return sc, hi


def eval_mesh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(e); return me


def area(me):
    return sum(p.area for p in me.polygons)


def hi_joined(hi, names, ratio=0.35):
    """one high-poly bake source (Blender's selected-to-active cost grows with the number of source objects):
    evaluated copies (modifiers applied), parts over 150k tris decimated, joined; materials/attributes kept."""
    col = bpy.data.collections.new('HI_BAKE'); bpy.context.scene.collection.children.link(col); objs = []
    for n in names:
        me = eval_mesh(hi[n]); ob = bpy.data.objects.new(n + '_hb', me); col.objects.link(ob)
        ntri = sum(len(p.vertices) - 2 for p in me.polygons)
        if ntri > 150000:
            m = ob.modifiers.new('D', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True
            dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear()
            ob.data = me2; bpy.data.meshes.remove(me)
        objs.append(ob)
    for o in hi.values(): o.hide_render = True
    hb = join(objs, 'HI_BAKE_SRC'); hb.data.shade_smooth()
    log('hi bake source tris', sum(len(p.vertices) - 2 for p in hb.data.polygons))
    return hb


NODES = ['cover', 'belt']            # extra game nodes (material slots 3, 4 ...); 'herobelt' = hero/TP only


def make_low(hi, names, total, tag):
    """decimate each hero part to a budget ~ importance * area^0.7; return list of new low objects."""
    col = bpy.data.collections.new('LOW_' + tag); bpy.context.scene.collection.children.link(col)
    meshes = {n: eval_mesh(hi[n]) for n in names}
    w = {n: LOW_IMPORT.get(n, 1.0) * area(meshes[n]) ** 0.7 for n in names}
    W = sum(w.values()); lows = []
    for n in names:
        me = meshes[n]; ntri = sum(len(p.vertices) - 2 for p in me.polygons)
        tgt = max(24 if tag == 'tp' else 60, int(total * w[n] / W))
        ob = bpy.data.objects.new(n + '_' + tag, me); col.objects.link(ob)
        if hasattr(me, 'free_normals_split'): pass
        if me.has_custom_normals: me.free_normals_split() if hasattr(me, 'free_normals_split') else None
        try: bpy.context.view_layer.objects.active = ob
        except Exception: pass
        if ntri > tgt * 1.1:
            m = ob.modifiers.new('D', 'DECIMATE'); m.ratio = max(0.0005, tgt / ntri); m.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg)
        me2 = bpy.data.meshes.new_from_object(e); ob.modifiers.clear(); old = ob.data; ob.data = me2; bpy.data.meshes.remove(old)
        bm = bmesh.new(); bm.from_mesh(me2); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me2); bm.free()
        if me2.has_custom_normals:
            bpy.context.view_layer.objects.active = ob; ob.select_set(True)
            bpy.ops.mesh.customdata_custom_splitnormals_clear(); ob.select_set(False)
        me2.shade_smooth(); me2.set_sharp_from_angle(angle=math.radians(48))
        for k in [a.name for a in me2.attributes if a.name in ('curv', 'stip', 'sharp_face')]:
            try: me2.attributes.remove(me2.attributes[k])
            except Exception: pass
        me2.materials.clear()
        ob['mag'] = n in MAG or bool(hi[n].get('mag_group')); ob['bolt'] = bool(hi[n].get('bolt')); ob['node'] = hi[n].get('node') or ''
        # texel weight per face: visible parts x2, internal parts x0.3, faces looking at the bore / optic axis (inside of tubes) x0.3
        az = OPTIC_Z if n in OPTIC else 0.0
        fw = []
        for p in me2.polygons:
            c = p.center; rx, rz = c.x, c.z - az; rho = math.hypot(rx, rz) or 1e-6
            inner = (p.normal.x * rx + p.normal.z * rz) / rho < -0.5 and rho < 0.019
            fw.append(UV_W.get(n, 1.0) * (0.3 if inner else 1.0))
        at = me2.attributes.new('uvw', 'FLOAT', 'FACE'); at.data.foreach_set('value', fw)
        lows.append(ob)
    log(tag, 'low tris', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in lows))
    return lows


def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; ob.name = name; ob.data.name = name
    return ob


def unwrap(ob, margin, ang=66):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(ang), island_margin=margin, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    weight_islands(ob)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=margin, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')


def weight_islands(ob):
    """scale each UV island about its centre by sqrt(mean face weight 'uvw') -> texel area ~ weight after packing."""
    bm = bmesh.new(); bm.from_mesh(ob.data); uv = bm.loops.layers.uv.active
    wl = bm.faces.layers.float.get('uvw'); bm.faces.ensure_lookup_table()
    par = list(range(len(bm.faces)))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    key = {}                      # faces sharing a vertex with the same UV belong to the same island
    for f in bm.faces:
        for l in f.loops:
            k = (l.vert.index, round(l[uv].uv.x, 6), round(l[uv].uv.y, 6))
            if k in key: par[find(f.index)] = find(key[k])
            else: key[k] = f.index
    isl = {}
    for f in bm.faces: isl.setdefault(find(f.index), []).append(f)
    for fs in isl.values():
        w = sum(f[wl] for f in fs) / len(fs) if wl else 1.0; k = math.sqrt(max(0.05, w))
        ls = [l for f in fs for l in f.loops]; cu = sum(l[uv].uv.x for l in ls) / len(ls); cv = sum(l[uv].uv.y for l in ls) / len(ls)
        for l in ls: l[uv].uv.x = cu + (l[uv].uv.x - cu) * k; l[uv].uv.y = cv + (l[uv].uv.y - cv) * k
    bm.to_mesh(ob.data); bm.free()
    log('uv islands', len(isl))


# ------------------------------------------------------------------ bake plumbing
PASS_SOCK = {'base': 'Base Color', 'rough': 'Roughness', 'metal': 'Metallic'}
_saved = {}


def hi_materials(hi_objs):
    ms = {m for o in hi_objs for m in o.data.materials if m}
    for m in ms:   # ray-traced nodes make the bake ~10x slower: AO -> 1 (cavity comes from the AO bake), Bevel -> true normal
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type == 'AMBIENT_OCCLUSION':
                v = nt.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = 1.0
                for l in list(n.outputs['AO'].links): nt.links.new(v.outputs[0], l.to_socket)
                src = n.inputs['Color'].links[0].from_socket if n.inputs['Color'].links else None
                for l in list(n.outputs['Color'].links):
                    if src: nt.links.new(src, l.to_socket)
                nt.nodes.remove(n)
            elif n.type == 'BEVEL':
                g = nt.nodes.new('ShaderNodeNewGeometry')
                for l in list(n.outputs[0].links): nt.links.new(g.outputs['Normal'], l.to_socket)
                nt.nodes.remove(n)
    return ms


def set_emit_pass(mats, which):
    """route the given Principled input into an Emission shader on every hero material."""
    for m in mats:
        nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
        if m.name not in _saved:
            _saved[m.name] = out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else None
        bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        em = nt.nodes.get('_BAKE_EM') or nt.nodes.new('ShaderNodeEmission'); em.name = '_BAKE_EM'; em.inputs['Strength'].default_value = 1.0
        for l in list(em.inputs['Color'].links): nt.links.remove(l)
        if bs is None:
            em.inputs['Color'].default_value = (0.02, 0.02, 0.02, 1) if which == 'base' else ((0.8,) * 3 + (1,) if which == 'rough' else (0, 0, 0, 1))
        else:
            sk = bs.inputs[PASS_SOCK[which]]
            if sk.links:
                src = sk.links[0].from_socket
                if which != 'base' and src.type == 'VALUE':
                    cb = nt.nodes.get('_BAKE_CB') or nt.nodes.new('ShaderNodeCombineColor'); cb.name = '_BAKE_CB'
                    for i in range(3): nt.links.new(src, cb.inputs[i])
                    nt.links.new(cb.outputs[0], em.inputs['Color'])
                else:
                    nt.links.new(src, em.inputs['Color'])
            else:
                v = sk.default_value
                em.inputs['Color'].default_value = tuple(v) if which == 'base' else (v, v, v, 1)
        if m.name in ('G_Dot',): em.inputs['Color'].default_value = (1, 0.05, 0.03, 1)
        nt.links.new(em.outputs[0], out.inputs['Surface'])


def restore(mats):
    for m in mats:
        nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
        src = _saved.get(m.name)
        if src is not None: nt.links.new(src, out.inputs['Surface'])


def bake(low, hi_objs, img, btype, samples, extr, dist):
    mat = low.data.materials[0]; nt = mat.node_tree
    tn = nt.nodes.get('_TARGET'); tn.image = img; nt.nodes.active = tn
    for m in low.data.materials[1:]:
        t2 = m.node_tree.nodes.get('_TARGET'); t2.image = img; m.node_tree.nodes.active = t2
    sc = bpy.context.scene; sc.cycles.samples = samples
    bpy.ops.object.select_all(action='DESELECT')
    for o in hi_objs: o.select_set(True)
    low.select_set(True); bpy.context.view_layer.objects.active = low
    t0 = time.time()
    kw = dict(type=btype, use_selected_to_active=True, cage_extrusion=extr, max_ray_distance=dist, margin=8, margin_type='EXTEND')
    if btype == 'NORMAL': kw.update(normal_space='TANGENT', normal_r='POS_X', normal_g='POS_Y', normal_b='POS_Z')
    bpy.ops.object.bake(**kw)
    log('  baked', btype, img.name, f'{time.time() - t0:.0f}s')


def new_img(name, res, noncolor=True):
    im = bpy.data.images.new(name, res, res, alpha=False, float_buffer=True)
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    return im


def pixels(im):
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def save_png(arr, path):
    from PIL import Image
    a = np.clip(arr[::-1, :, :3] * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(path)


def bake_all(low, hi_objs, res, tag, extr, dist):
    mats = hi_materials(hi_objs)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
    sc.render.bake.margin = 8
    if sc.world is None: sc.world = bpy.data.worlds.new('W')
    sc.world.light_settings.distance = AO_DIST
    res_imgs = {}
    for which in ('base', 'rough', 'metal'):
        set_emit_pass(mats, which)
        im = new_img(f'{tag}_{which}', res, noncolor=(which != 'base'))
        bake(low, hi_objs, im, 'EMIT', EMIT_SPP, extr, dist); res_imgs[which] = pixels(im)
    restore(mats)
    im = new_img(f'{tag}_nrm', res); bake(low, hi_objs, im, 'NORMAL', EMIT_SPP, extr, dist); res_imgs['nrm'] = pixels(im)
    im = new_img(f'{tag}_ao', res); bake(low, hi_objs, im, 'AO', AO_SPP, extr, dist); res_imgs['ao'] = pixels(im)
    # files: basecolor is linear in Blender's float buffer for sRGB images? Emission bake into an sRGB byte image
    # stores display-referred values, so pixels() returns linear -> convert to sRGB for the JPEG.
    base = res_imgs['base'][..., :3]
    ao = res_imgs['ao'][..., :1]           # dust in recesses (the hero shader's AO-driven dust, re-applied from the AO bake)
    dk = np.clip((0.85 - ao) / 0.5, 0, 1) * 0.45
    base = base * (1 - dk) + np.array([0.10, 0.09, 0.078]) * dk
    # game-distance grade: the hero wear/scratches are tuned for 1200 px close-ups; in game they read silvery.
    # compress everything brighter than the anodise floor by 50 % (unsaturated pixels only: brass/copper rounds keep their colour),
    # pull worn-edge metallic and gloss back toward the satin anodise.
    mx = base.max(-1, keepdims=True); mn = base.min(-1, keepdims=True); sat = (mx - mn) / np.maximum(mx, 1e-4)
    keep = np.clip((sat - 0.25) / 0.15, 0, 1)
    L = base.mean(-1, keepdims=True); dark = 0.03
    comp = np.where(L > dark, (dark + (L - dark) * 0.5) / np.maximum(L, 1e-5), 1.0)
    base = base * (keep + (1 - keep) * comp)
    k2 = (1 - keep[..., 0])
    res_imgs['metal'][..., 0] = res_imgs['metal'][..., 0] * (1 - k2) + k2 * np.minimum(res_imgs['metal'][..., 0], 0.25 + np.maximum(res_imgs['metal'][..., 0] - 0.25, 0) * 0.45)
    r = res_imgs['rough'][..., 0]; res_imgs['rough'][..., 0] = r * (1 - k2) + k2 * np.where(r < 0.46, r + (0.46 - r) * 0.5, r)
    srgb = np.where(base <= 0.0031308, base * 12.92, 1.055 * np.power(np.clip(base, 0, 1), 1 / 2.4) - 0.055)
    P = {}
    P['base'] = f'{OUT}/{NAME}_{tag}_base.png'; save_png(np.dstack([srgb, np.ones_like(srgb[..., :1])]), P['base'])
    orm = np.dstack([res_imgs['ao'][..., 0], res_imgs['rough'][..., 0], res_imgs['metal'][..., 0], np.ones_like(base[..., 0])])
    P['orm'] = f'{OUT}/{NAME}_{tag}_orm.png'; save_png(orm, P['orm'])
    P['nrm'] = f'{OUT}/{NAME}_{tag}_nrm.png'; save_png(res_imgs['nrm'], P['nrm'])
    return P


def target_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.name = '_TARGET'
    return m


def gltf_mat(name, P):
    """Principled material wired the way the glTF exporter understands (baseColor, ORM, normal, occlusion)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    def tex(path, nc):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
        if nc: t.image.colorspace_settings.name = 'Non-Color'
        return t
    tb = tex(P['base'], False); nt.links.new(tb.outputs['Color'], bs.inputs['Base Color'])
    to = tex(P['orm'], True); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(to.outputs['Color'], sp.inputs[0])
    nt.links.new(sp.outputs[1], bs.inputs['Roughness']); nt.links.new(sp.outputs[2], bs.inputs['Metallic'])
    tn = tex(P['nrm'], True); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
    grp = bpy.data.node_groups.get('glTF Material Output')
    if grp is None:
        grp = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
        grp.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = grp; nt.links.new(sp.outputs[0], g.inputs['Occlusion'])
    return m


def simple_mat(name, col, rough, metal=0.0, emit=None, alpha=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    if emit: bs.inputs['Emission Color'].default_value = (*emit, 1); bs.inputs['Emission Strength'].default_value = 1.0
    if alpha is not None: bs.inputs['Alpha'].default_value = alpha
    return m


def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                              export_texcoords=True, export_normals=True, export_tangents=True, export_materials='EXPORT',
                              export_image_format='JPEG', export_jpeg_quality=88, export_animations=False, export_skins=False,
                              export_morph=False, export_cameras=False, export_lights=False, export_extras=False)
    log('exported', path, os.path.getsize(path) // 1024, 'KB')


def build(tag, total, res, margin, extr, dist):
    sc, hi = open_hero()
    names = [n for n in hi if n not in SKIP and not (tag == 'tp' and n in TP_SKIP) and hi[n].get('node') != ('herobelt' if tag == 'fp' else 'belt')]
    for n in names: hi[n].hide_render = False
    log('open done'); lows = make_low(hi, names, total, tag)
    tm = target_mat('T_' + tag); tm2 = target_mat('T_' + tag + '_mag'); tm3 = target_mat('T_' + tag + '_bolt'); tms = [target_mat('T_' + tag + '_' + nd) for nd in NODES]
    for o in lows:
        o.data.materials.append(tm); o.data.materials.append(tm2); o.data.materials.append(tm3)
        for m_ in tms: o.data.materials.append(m_)
        if tag == 'fp' and o['node'] in NODES:
            for p in o.data.polygons: p.material_index = 3 + NODES.index(o['node'])
        elif tag == 'fp' and (o['mag'] or o['bolt']):
            for p in o.data.polygons: p.material_index = 1 if o['mag'] else 2
    body = join(lows, NAME + '_' + tag); log('joined')
    unwrap(body, margin, 66 if tag == 'fp' else 80); log('unwrapped')
    hi_objs = [hi_joined(hi, names)]
    P = bake_all(body, hi_objs, res, tag, extr, dist)
    gm = gltf_mat('M_' + NAME + '_' + tag, P)
    for i in range(len(body.data.materials)): body.data.materials[i] = gm
    objs = []
    if tag == 'fp':
        bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
        body.active_material_index = 1; bpy.ops.object.material_slot_select(); bpy.ops.mesh.separate(type='SELECTED')
        bpy.ops.object.mode_set(mode='OBJECT')
        mag = [o for o in bpy.context.selected_objects if o != body][0]; mag.name = 'mag'; mag.data.name = 'mag'
        parts = [body, mag]
        if any(p.material_index == 2 for p in body.data.polygons):      # bolt (bolt-action guns): its own node for cycling
            bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
            body.active_material_index = 2; bpy.ops.object.material_slot_select(); bpy.ops.mesh.separate(type='SELECTED')
            bpy.ops.object.mode_set(mode='OBJECT')
            bo = [o for o in bpy.context.selected_objects if o not in (body, mag)][0]; bo.name = 'bolt'; bo.data.name = 'bolt'; parts.append(bo)
        for k, nd in enumerate(NODES):
            if not any(p.material_index == 3 + k for p in body.data.polygons): continue
            bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
            body.active_material_index = 3 + k; bpy.ops.object.material_slot_select(); bpy.ops.mesh.separate(type='SELECTED')
            bpy.ops.object.mode_set(mode='OBJECT')
            bo = [o for o in bpy.context.selected_objects if o not in parts][0]; bo.name = nd; bo.data.name = nd; parts.append(bo)
        for o in parts:
            while len(o.data.materials) > 1: o.data.materials.pop(index=1)
            for p in o.data.polygons: p.material_index = 0
        body.name = 'body'; body.data.name = 'body'; objs += parts
        # lenses + dot: lightly decimated copies with simple materials
        lm = simple_mat('M_lens', (0.05, 0.07, 0.07), 0.04, 0.0, alpha=0.35)
        lens = []
        for n in [x for x in ('G_LensRear', 'G_LensFront') if x in hi]:
            me = eval_mesh(hi[n]); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
            me.materials.clear(); me.materials.append(lm); lens.append(o)
        if lens: lo = join(lens, 'lens'); objs.append(lo)
        if 'G_Dot' not in hi: hi['G_Dot'] = None
        me = eval_mesh(hi['G_Dot']) if hi['G_Dot'] else None
        if me is not None:
            me.materials.clear(); me.materials.append(simple_mat('M_dot', (1, 0.05, 0.03), 0.5, emit=(1, 0.05, 0.03)))
            do = bpy.data.objects.new('dot', me); bpy.context.scene.collection.objects.link(do); objs.append(do)
    else:
        body.name = 'body'; body.data.name = 'body'; objs.append(body)
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    log(tag, 'final tris', tri, [(o.name, len(o.data.polygons)) for o in objs])
    export(objs, f'{OUT}/{NAME}_{tag}_raw.glb')
    import subprocess   # smaller download: ORM re-encoded at half resolution (low-frequency data)
    q = ['--grade', '0.5', '--base', '2048:80', '--nrm', '2048:76', '--orm', '1024:76'] if tag == 'fp' else ['--grade', '0.5', '--base', '512:82', '--nrm', '512:78', '--orm', '256:80']
    subprocess.run([sys.executable, f'{HERE}/glb_repack.py', f'{OUT}/{NAME}_{tag}_raw.glb', f'{OUT}/{NAME}_{tag}.glb', '--fmt', 'webp', '--quant'] + q, check=True)
    return tri


if __name__ == '__main__':
    if WHICH in ('fp', 'all'): build('fp', int(opt('--fptris', 20000)), 2048, 0.004, 0.0025, 0.008)
    if WHICH in ('tp', 'all'): build('tp', 2600, 512, 0.008, 0.004, 0.012)
