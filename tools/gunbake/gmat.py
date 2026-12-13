"""Physically based materials for the hero rifle (Cycles). Object-space box-projected CC0 ambientCG maps
(Metal009, Plastic010/012B, Rubber004, Scratches005, SurfaceImperfections003, Fingerprints002) + procedural masks:
curvature edge wear (SDF Laplacian 'curv' attribute + Bevel node), handling rub, skin-oil smudges, fingerprints,
dust in recesses (AO + concave curvature), carbon fouling spheres, machined engravings (selector marks, magwell
arrows, rail index ticks), fly-cut mill marks. Parts live in rifle-local space, so object coordinates are metres."""
import math
import bpy

T2 = '/home/claude/hero/tex/gun'
MET_R = f'{T2}/Metal009/Metal009_2K-JPG_Roughness.jpg'
MET_N = f'{T2}/Metal009/Metal009_2K-JPG_NormalGL.jpg'
SCR = f'{T2}/Scratches005/Scratches005_2K-JPG_Opacity.jpg'
SMG = f'{T2}/SurfaceImperfections003/SurfaceImperfections003_2K-JPG_Opacity.jpg'
FPR = f'{T2}/Fingerprints002/Fingerprints002_2K-JPG_Opacity.jpg'
PL10N = f'{T2}/Plastic010/Plastic010_2K-JPG_NormalGL.jpg'
PL10R = f'{T2}/Plastic010/Plastic010_2K-JPG_Roughness.jpg'
PL12N = f'{T2}/Plastic012B/Plastic012B_2K-JPG_NormalGL.jpg'
PL12R = f'{T2}/Plastic012B/Plastic012B_2K-JPG_Roughness.jpg'
RUBN = f'{T2}/Rubber004/Rubber004_2K-JPG_NormalGL.jpg'
RUBR = f'{T2}/Rubber004/Rubber004_2K-JPG_Roughness.jpg'
MUZ = 0.565
WEAR_R = '/home/claude/hero/gun/tex/wear_R.png'; WEAR_L = '/home/claude/hero/gun/tex/wear_L.png'; WEAR_B = '/home/claude/hero/gun/tex/wear_B.png'
WY0, WY1, WZ0, WZ1, WX0, WX1 = -0.035, 0.485, -0.085, 0.090, -0.026, 0.026


def img(path, noncolor=True):
    im = bpy.data.images.load(path, check_existing=True)
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    return im


class NT:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.t = self.m.node_tree; self.N = self.t.nodes; self.L = self.t.links
        self.bs = self.N['Principled BSDF']; self.tc = self.N.new('ShaderNodeTexCoord')
        self.obj = self.tc.outputs['Object']

    def n(self, kind, **kw):
        x = self.N.new(kind)
        for k, v in kw.items():
            if k.startswith('i_'): x.inputs[k[2:].replace('_', ' ')].default_value = v
            else: setattr(x, k, v)
        return x

    def l(self, a, b): self.L.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        m = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: self.l(v, m.inputs[i])
        return m.outputs[0]

    def mul(self, a, b, clamp=True): return self.math('MULTIPLY', a, b, clamp)

    def mix(self, fac, a, b, dtype='RGBA'):
        m = self.n('ShaderNodeMix', data_type=dtype)
        ia, ib = (6, 7) if dtype == 'RGBA' else (2, 3)
        if isinstance(fac, (int, float)): m.inputs[0].default_value = fac
        else: self.l(fac, m.inputs[0])
        for idx, v in ((ia, a), (ib, b)):
            if isinstance(v, (tuple, list)): m.inputs[idx].default_value = tuple(v) + ((1.0,) if len(v) == 3 else ())
            elif isinstance(v, (int, float)): m.inputs[idx].default_value = v
            else: self.l(v, m.inputs[idx])
        return m.outputs[2] if dtype == 'RGBA' else m.outputs[0]

    def mr(self, v, a, b, c=0.0, d=1.0):
        m = self.n('ShaderNodeMapRange', clamp=True)
        self.l(v, m.inputs['Value']); m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b
        m.inputs['To Min'].default_value = c; m.inputs['To Max'].default_value = d
        return m.outputs[0]

    def noise(self, scale, detail=4.0, rough=0.55, vec=None):
        x = self.n('ShaderNodeTexNoise', i_Scale=scale, i_Detail=detail, i_Roughness=rough)
        self.l(vec or self.obj, x.inputs['Vector'])
        return x.outputs['Fac']

    def mapping(self, scale, loc=(0, 0, 0), rot=(0, 0, 0)):
        mp = self.n('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
        mp.inputs['Location'].default_value = loc; mp.inputs['Rotation'].default_value = rot
        self.l(self.obj, mp.inputs['Vector'])
        return mp.outputs[0]

    def tex(self, path, scale, noncolor=True, blend=0.3, rot=(0, 0, 0), loc=(0, 0, 0)):
        t = self.n('ShaderNodeTexImage', projection='BOX', projection_blend=blend)
        t.image = img(path, noncolor); self.l(self.mapping(scale, loc, rot), t.inputs['Vector'])
        return t.outputs['Color']

    def edge(self, radius, lo, hi):
        bv = self.n('ShaderNodeBevel', samples=4); bv.inputs['Radius'].default_value = radius
        geo = self.n('ShaderNodeNewGeometry')
        dp = self.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        self.l(bv.outputs[0], dp.inputs[0]); self.l(geo.outputs['Normal'], dp.inputs[1])
        return self.mr(self.math('SUBTRACT', 1.0, dp.outputs['Value']), lo, hi)

    def ao(self, dist):
        a = self.n('ShaderNodeAmbientOcclusion', only_local=True, samples=6); a.inputs['Distance'].default_value = dist
        return a.outputs['AO']

    def attr(self, name):
        a = self.n('ShaderNodeAttribute', attribute_name=name, attribute_type='GEOMETRY'); return a.outputs['Fac']

    def atlas(self, path, u_axis, v_axis, u0, u1, v0, v1):
        """sample a non-tiling rifle-local atlas: u = coord[u_axis] in [u0,u1], v = coord[v_axis] in [v0,v1]. returns Color."""
        P = self.sep(self.obj)
        u = self.mr(P[u_axis], u0, u1); v = self.mr(P[v_axis], v0, v1)
        cb = self.n('ShaderNodeCombineXYZ'); self.l(u, cb.inputs[0]); self.l(v, cb.inputs[1])
        tx = self.n('ShaderNodeTexImage', extension='CLIP', interpolation='Cubic'); tx.image = img(path, True)
        self.l(cb.outputs[0], tx.inputs['Vector'])
        sc = self.n('ShaderNodeSeparateColor'); self.l(tx.outputs['Color'], sc.inputs[0])
        return sc.outputs

    def vary(self, col, lo=0.93, hi=1.07):
        vm = self.n('ShaderNodeVectorMath', operation='SCALE'); self.l(col, vm.inputs[0]); self.l(self.objrand(lo, hi), vm.inputs['Scale'])
        return vm.outputs[0]

    def objrand(self, lo, hi):
        oi = self.n('ShaderNodeObjectInfo'); return self.mr(oi.outputs['Random'], 0.0, 1.0, lo, hi)

    def curv(self, lo, hi):
        return self.mr(self.attr('curv'), lo, hi)

    def sep(self, v):
        s = self.n('ShaderNodeSeparateXYZ'); self.l(v, s.inputs[0]); return s.outputs

    def spheres(self, sph):
        """soft mask: union of (centre, radius, falloff) spheres in object space."""
        out = None
        for c, r, f in sph:
            vm = self.n('ShaderNodeVectorMath', operation='DISTANCE'); self.l(self.obj, vm.inputs[0]); vm.inputs[1].default_value = c
            m = self.mr(vm.outputs['Value'], r + f, r)
            out = m if out is None else self.math('MAXIMUM', out, m)
        return out

    def bump(self, h, strength, dist, normal=None, invert=False):
        b = self.n('ShaderNodeBump', i_Strength=strength, i_Distance=dist, invert=invert)
        self.l(h, b.inputs['Height'])
        if normal is not None: self.l(normal, b.inputs['Normal'])
        return b.outputs[0]

    def nmap(self, col, strength):
        nm = self.n('ShaderNodeNormalMap', i_Strength=strength); self.l(col, nm.inputs['Color'])
        return nm.outputs[0]


def engrave(t, marks):
    """marks: ('dot', ax, side, u, v, r) | ('bar', ax, side, u, v, half_len, half_w, ang_deg).
    ax 'x': faces with normal +-X, (u,v) = (y,z); ax 'z': faces with normal +Z, (u,v) = (y,x)."""
    P = t.sep(t.obj); Nn = t.sep(t.tc.outputs['Normal'])
    AA = 0.00012; out = None
    for mk in marks:
        kind, ax, side = mk[0], mk[1], mk[2]
        if ax == 'x': U, V, NN = P[1], P[2], Nn[0]
        else: U, V, NN = P[1], P[0], Nn[2]
        sm = t.mr(NN, 0.75, 0.9) if side > 0 else t.mr(NN, -0.75, -0.9)
        du = t.math('SUBTRACT', U, mk[3]); dv = t.math('SUBTRACT', V, mk[4])
        if kind == 'dot':
            d = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', du, du), t.math('MULTIPLY', dv, dv)))
            m = t.mr(d, mk[5], mk[5] - AA)
        else:
            a = math.radians(mk[7]); ca, sa = math.cos(a), math.sin(a)
            uu = t.math('ADD', t.math('MULTIPLY', du, ca), t.math('MULTIPLY', dv, sa))
            vv = t.math('SUBTRACT', t.math('MULTIPLY', dv, ca), t.math('MULTIPLY', du, sa))
            m = t.mul(t.mr(t.math('ABSOLUTE', uu), mk[5], mk[5] - AA), t.mr(t.math('ABSOLUTE', vv), mk[6], mk[6] - AA))
        m = t.mul(m, sm)
        out = m if out is None else t.math('MAXIMUM', out, m)
    return out


# ---------------------------------------------------------------------------------------------- metals
def anodized(name, base=(0.026, 0.026, 0.029), rough=0.40, wear=1.0, rub=1.0, marks=None, soot=None, fp=0.0, mill=0.0,
             metal=0.25, hue_noise=0.0, use=0.0, lint=0.0, calm=None, fan=False, scr_tone=0.115, nick_k=1.0, fan_y=0.0790, brush=0.0):
    """type III black hard-anodised aluminium. use>0 adds service-rifle use wear on the side flats: gear-rub scratch
    fields running along the receiver, sparse deeper bright nicks, low-frequency tone/roughness drift; lint>0 adds
    fibrous lint/dust in recesses."""
    t = NT(name); bs = t.bs
    mr_ = t.tex(MET_R, 7.0)
    scr = t.tex(SCR, (9.0, 2.5, 9.0), blend=0.2)                         # fine scratches, stretched along the bore
    smg = t.tex(SMG, 4.0, blend=0.3)                                     # skin-oil smears
    e_sharp = t.math('MAXIMUM', t.curv(1400.0, 3600.0), t.mul(t.curv(700.0, 1700.0), 0.75))   # tight edges + 0.7-1.2 mm perimeter radii
    e_halo = t.curv(250.0, 1000.0)
    brk = t.mr(t.noise(140.0, 6.0, 0.65), 0.28, 0.52)
    brk2 = t.mr(t.noise(30.0, 5.0, 0.62), 0.36, 0.64)
    expo = t.mr(t.ao(0.006), 0.50, 0.92)                                # recessed edges see less handling
    w = t.mul(t.mul(t.mul(e_sharp, brk), expo), 1.45 * wear)             # bare aluminium on the edges
    h = t.mul(t.mul(t.mul(e_halo, brk2), expo), 1.10 * wear)            # burnished halo round edges
    if calm:       # protected / low-contact areas (inside the trigger guard): finer, much less edge wear
        cm = t.math('SUBTRACT', 1.0, t.mul(t.spheres(calm), 0.85))
        w = t.mul(t.mul(w, cm), t.mr(t.noise(400.0, 3.0, 0.6), 0.45, 0.7)); h = t.mul(h, cm)
    rb = t.mul(t.mr(t.noise(5.5, 3.0, 0.5), 0.52, 0.70), 0.75 * rub)    # holster / handling rub patches
    cav = t.ao(0.004)
    dust = t.mul(t.math('MAXIMUM', t.mr(cav, 0.80, 0.30), t.curv(-250.0, -1500.0)), 0.85 + 0.25 * lint)
    gs = gn = lowf = nick = None
    if use > 0:
        Nn = t.sep(t.tc.outputs['Normal'])
        sidef = t.mr(t.math('ABSOLUTE', Nn[0]), 0.55, 0.85)                       # side flats (normal +-X)
        # non-tiling procedural stroke atlases (gen_wear.py): R = scratches, G = nicks
        WR = t.atlas(WEAR_R, 1, 2, WY0, WY1, WZ0, WZ1); WL = t.atlas(WEAR_L, 1, 2, WY0, WY1, WZ0, WZ1)
        WB = t.atlas(WEAR_B, 1, 0, WY0, WY1, WX0, WX1)
        fR = t.mr(Nn[0], 0.55, 0.85); fL = t.mr(Nn[0], -0.55, -0.85); fB = t.mr(Nn[2], -0.55, -0.85)
        add3 = lambda a, b, c: t.math('ADD', t.math('ADD', a, b), c)
        sraw = add3(t.mul(WR[0], fR), t.mul(WL[0], fL), t.mul(WB[0], fB))
        field = t.mr(t.noise(5.0, 2.0, 0.5), 0.30, 0.70, 0.65, 1.0)
        gs = t.mul(t.mul(sraw, field), 1.15 * use)
        nick = t.mul(add3(t.mul(WR[1], fR), t.mul(WL[1], fL), t.mul(WB[1], fB)), use)
        lowf = t.noise(1.6, 2.0, 0.5)                                            # broad tone / gloss drift
    col = base
    if lowf is not None:
        col = t.mix(t.mr(lowf, 0.35, 0.65), (base[0] * 0.88, base[1] * 0.88, base[2] * 0.9), (base[0] * 1.18, base[1] * 1.16, base[2] * 1.12))
    if hue_noise:
        col = t.mix(t.mul(t.noise(2.0, 2.0, 0.5), hue_noise), col, (base[0] * 1.25, base[1] * 1.22, base[2] * 1.15))
    col = t.mix(rb, col, (0.060, 0.059, 0.061))
    if gs is not None:
        col = t.mix(gs, col, (scr_tone, scr_tone * 0.985, scr_tone))
        col = t.mix(t.mul(nick, nick_k), col, (0.55, 0.55, 0.56))
    col = t.mix(h, col, (0.105, 0.104, 0.106))
    col = t.mix(w, col, (0.50, 0.50, 0.51))
    col = t.mix(dust, col, (0.115, 0.104, 0.090))
    if lint > 0:   # fibrous lint caught in corners: stretched noise only where it is occluded
        fib = t.mr(t.noise(900.0, 2.0, 0.4, vec=t.mapping((1.0, 0.15, 1.0))), 0.55, 0.70)
        lm = t.mul(t.mul(t.mr(cav, 0.70, 0.35), fib), lint)
        col = t.mix(lm, col, (0.16, 0.15, 0.135))
    em = engrave(t, marks) if marks else None
    if em is not None: col = t.mix(em, col, (0.060, 0.060, 0.063))
    sootm = None
    if soot:   # matte grey-brown carbon film: on black anodise it reads by being duller and slightly warmer
        sootm = t.mul(t.mul(t.spheres(soot), t.mr(t.noise(55.0, 6.0, 0.62), 0.18, 0.52)), 1.95)
        if fan:    # blow-back fan from the port's rear edge: darkest at the edge, fading rearward/upward in streaks
            P = t.sep(t.obj)
            along = t.math('SUBTRACT', fan_y, P[1])
            zrel = t.math('SUBTRACT', t.math('SUBTRACT', P[2], -0.0045), t.mul(along, 0.22, False))
            width = t.math('ADD', 0.0045, t.mul(along, 0.30, False))
            mv = t.mr(t.math('DIVIDE', t.math('ABSOLUTE', zrel), width), 1.0, 0.25)
            mal = t.mul(t.mr(along, -0.004, 0.002), t.mr(along, 0.0, 0.048, 1.0, 0.0))
            mal = t.math('POWER', mal, 1.6)
            streak = t.mr(t.noise(1.0, 3.0, 0.5, vec=t.mapping((260.0, 18.0, 260.0))), 0.30, 0.70, 0.25, 1.0)
            fm = t.mul(t.mul(t.mul(mal, mv), streak), t.mr(P[0], 0.009, 0.012))
            sootm = t.math('MAXIMUM', sootm, t.mul(fm, 1.95))
        col = t.mix(t.mul(sootm, 0.92), col, (0.045, 0.039, 0.032))
    t.l(t.vary(col), bs.inputs['Base Color'])
    met = t.mix(w, metal, 1.0, 'FLOAT')
    if nick is not None: met = t.mix(nick, met, 1.0, 'FLOAT')
    t.l(met, bs.inputs['Metallic'])
    r = t.mr(mr_, 0.0, 1.0, rough - 0.07, rough + 0.07)
    if brush > 0:   # stainless: brushed lengthwise (fine lines along Y), polished flats vs bead-blasted radii
        bl = t.noise(1.0, 3.0, 0.6, vec=t.mapping((1400.0, 6.0, 1400.0)))
        r = t.math('ADD', r, t.mul(t.math('SUBTRACT', bl, 0.5), 0.22 * brush, False))
        rnd = t.math('MAXIMUM', t.curv(180.0, 700.0), t.curv(-180.0, -700.0))
        r = t.mix(rnd, t.math('SUBTRACT', r, 0.08 * brush), rough + 0.18 * brush, 'FLOAT')
    if lowf is not None: r = t.math('ADD', r, t.mr(lowf, 0.3, 0.7, -0.06, 0.06))
    r = t.mix(t.mul(t.mr(scr, 0.25, 0.8), 0.6), r, rough - 0.12, 'FLOAT')
    if gs is not None:
        r = t.mix(gs, r, rough - 0.22, 'FLOAT'); r = t.mix(nick, r, 0.20, 'FLOAT')
    r = t.mix(t.mul(t.mr(smg, 0.30, 0.75), 0.45), r, rough - 0.12, 'FLOAT')
    if fp > 0:
        fpm = t.mul(t.tex(FPR, 16.0), t.mr(t.noise(9.0, 2.0, 0.5), 0.55, 0.68))
        r = t.mix(t.mul(fpm, fp), r, rough - 0.20, 'FLOAT')
    r = t.mix(rb, r, rough - 0.17, 'FLOAT')
    r = t.mix(h, r, rough - 0.12, 'FLOAT')
    r = t.mix(w, r, 0.24, 'FLOAT')
    r = t.mix(dust, r, 0.85, 'FLOAT')
    if em is not None: r = t.mix(em, r, rough + 0.15, 'FLOAT')
    if sootm is not None: r = t.mix(sootm, r, 0.88, 'FLOAT')
    t.l(t.math('ADD', r, t.objrand(-0.035, 0.035)), bs.inputs['Roughness'])
    nrm = t.nmap(t.tex(MET_N, 7.0), 0.15)
    nrm = t.bump(scr, 0.04, 0.0001, nrm)
    if gs is not None:
        nrm = t.bump(gs, 0.25, 0.00004, nrm, invert=True); nrm = t.bump(nick, 0.6, 0.00008, nrm, invert=True)
    if mill > 0:       # fly-cut arcs under the anodise
        wv = t.n('ShaderNodeTexWave', wave_type='RINGS', rings_direction='SPHERICAL', i_Scale=60.0, i_Distortion=0.8, i_Detail=1.0)
        t.l(t.mapping((1.0, 0.4, 1.0), (0.0, -0.10, 0.30)), wv.inputs['Vector'])
        nrm = t.bump(t.mr(wv.outputs['Fac'], 0.2, 0.8), 0.02 * mill, 0.0002, nrm)
    if em is not None: nrm = t.bump(em, 1.0, 0.00015, nrm, invert=True)
    t.l(nrm, bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value = 0.55
    bs.inputs['Coat Weight'].default_value = 0.08; bs.inputs['Coat Roughness'].default_value = 0.25
    return t.m


def phosphate(name, base=(0.040, 0.041, 0.039), rough=0.62, wear=1.0, oil=0.5, soot=None, metal=0.35, haze_sph=None, mstreak=False, port_y=0.5375, band=(0.462, 0.497, 0.5045, 0.4995), mstreak_r=(0.0098, 0.0106), mstreak_n=6, mstreak_ph=math.pi / 6, mstreak_bot=True):
    """manganese-phosphate (parkerised) steel: matte crystalline grey, bright steel on worn edges, oil sheen."""
    t = NT(name); bs = t.bs
    grain = t.noise(2500.0, 2.0, 0.5)
    mr_ = t.tex(MET_R, 10.0)
    e = t.mul(t.mul(t.math('MAXIMUM', t.edge(0.0006, 0.015, 0.07), t.curv(1200.0, 3000.0)), t.mr(t.noise(180.0, 5.0, 0.6), 0.32, 0.58)), 1.5 * wear)
    oilm = t.mul(t.mr(t.noise(7.0, 4.0, 0.55), 0.48, 0.66), oil)
    cav = t.ao(0.003); dust = t.mul(t.math('MAXIMUM', t.mr(cav, 0.8, 0.3), t.curv(-300.0, -1600.0)), 0.7)
    col = t.mix(t.mr(grain, 0.3, 0.7, 0.0, 0.25), base, (base[0] * 1.35, base[1] * 1.35, base[2] * 1.3))
    col = t.mix(e, col, (0.55, 0.55, 0.56))
    col = t.mix(dust, col, (0.10, 0.09, 0.078))
    sootm = haze = None
    if soot:
        sootm = t.mul(t.mul(t.spheres(soot), t.mr(t.noise(80.0, 5.0, 0.6), 0.12, 0.50)), 1.3)
        if mstreak:    # radial streaks fanning from each of the five muzzle ports along the outer skin
            P = t.sep(t.obj)
            th = t.math('ARCTAN2', P[0], P[2])
            dth = t.math('ABSOLUTE', t.math('SUBTRACT', t.math('FLOORED_MODULO', t.math('ADD', th, mstreak_ph), 2 * math.pi / mstreak_n), math.pi / mstreak_n))
            rho = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', P[0], P[0]), t.math('MULTIPLY', P[2], P[2])))
            ysp = t.math('ABSOLUTE', t.math('SUBTRACT', P[1], port_y))
            ang = t.mr(t.math('DIVIDE', dth, t.math('ADD', 0.10, t.mul(ysp, 9.0, False))), 1.0, 0.2)
            yw = t.mr(ysp, 0.026, 0.012)
            cb = t.n('ShaderNodeCombineXYZ'); t.l(t.mul(th, 34.0, False), cb.inputs[0]); t.l(t.mul(P[1], 45.0, False), cb.inputs[1])
            nz = t.n('ShaderNodeTexNoise', i_Scale=1.0, i_Detail=3.0, i_Roughness=0.5); t.l(cb.outputs[0], nz.inputs['Vector'])
            st = t.mr(nz.outputs['Fac'], 0.32, 0.68, 0.2, 1.0)
            ms = t.mul(t.mul(t.mul(ang, yw), st), t.mr(rho, mstreak_r[0], mstreak_r[1]))
            if mstreak_bot: ms = t.mul(ms, t.mr(P[2], -0.0085, -0.0045))
            sootm = t.math('MAXIMUM', sootm, t.mul(ms, 1.2))
        col = t.mix(t.mul(sootm, 0.95), col, (0.005, 0.0045, 0.004))
    if haze_sph:     # grey-brown powder/carbon haze blown out of the muzzle ports + back along the barrel
        P = t.sep(t.obj)
        rad = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', P[0], P[0]), t.math('MULTIPLY', P[2], P[2])))
        band = t.mul(t.mul(t.mr(P[1], band[0], band[1]), t.mr(P[1], band[2], band[3])), t.mr(rad, 0.0125, 0.0100))
        haze = t.mul(t.math('MAXIMUM', t.spheres(haze_sph), t.mul(band, 0.8)), t.mr(t.noise(45.0, 6.0, 0.65), 0.22, 0.58))
        col = t.mix(t.mul(haze, 0.75), col, (0.062, 0.057, 0.051))
    t.l(t.vary(col), bs.inputs['Base Color'])
    t.l(t.mix(e, metal, 1.0, 'FLOAT'), bs.inputs['Metallic'])
    r = t.mr(mr_, 0.0, 1.0, rough - 0.08, rough + 0.08)
    r = t.math('ADD', r, t.objrand(-0.04, 0.04))
    r = t.mix(t.mr(grain, 0.2, 0.8), t.math('SUBTRACT', r, 0.04), t.math('ADD', r, 0.04), 'FLOAT')
    r = t.mix(oilm, r, rough - 0.32, 'FLOAT')
    r = t.mix(e, r, 0.28, 'FLOAT')
    r = t.mix(dust, r, 0.85, 'FLOAT')
    if sootm is not None: r = t.mix(sootm, r, 0.85, 'FLOAT')
    if haze is not None: r = t.mix(haze, r, 0.9, 'FLOAT')
    t.l(r, bs.inputs['Roughness'])
    t.l(t.bump(grain, 0.06, 0.00005), bs.inputs['Normal'])
    t.l(t.mul(oilm, 0.6), bs.inputs['Coat Weight']); bs.inputs['Coat Roughness'].default_value = 0.06
    return t.m


def oxide(name, base=(0.022, 0.022, 0.023), rough=0.36, wear=1.0, metal=0.7):
    t = NT(name); bs = t.bs
    mr_ = t.tex(MET_R, 12.0); scr = t.tex(SCR, 12.0)
    e = t.mul(t.mul(t.math('MAXIMUM', t.edge(0.0004, 0.015, 0.07), t.curv(1400.0, 3200.0)), t.mr(t.noise(220.0, 5.0, 0.6), 0.30, 0.55)), 1.6 * wear)
    cav = t.ao(0.002); dust = t.mul(t.mr(cav, 0.8, 0.3), 0.6)
    col = t.mix(e, base, (0.52, 0.52, 0.53)); col = t.mix(dust, col, (0.09, 0.08, 0.07))
    t.l(col, bs.inputs['Base Color'])
    t.l(t.mix(e, metal, 1.0, 'FLOAT'), bs.inputs['Metallic'])
    r = t.mr(mr_, 0, 1, rough - 0.08, rough + 0.08); r = t.mix(t.mr(scr, 0.3, 0.8), r, rough - 0.12, 'FLOAT')
    r = t.mix(e, r, 0.25, 'FLOAT'); r = t.mix(dust, r, 0.8, 'FLOAT')
    t.l(r, bs.inputs['Roughness'])
    t.l(t.bump(scr, 0.05, 0.00008), bs.inputs['Normal'])
    return t.m


def bolt(name):
    """phosphate / nitride bolt carrier group: lubricated (glossy oil film patches, coat), carbon on the bolt nose."""
    t = NT(name); bs = t.bs
    grain = t.noise(2200.0, 2.0, 0.5)
    lube = t.mr(t.noise(18.0, 4.0, 0.6), 0.38, 0.58)
    carbon = t.mul(t.spheres([((0.0, 0.131, 0.0), 0.011, 0.016), ((0.012, 0.0900, 0.0), 0.005, 0.012), ((0.012, 0.118, 0.0), 0.004, 0.010)]), t.mr(t.noise(90.0, 5.0, 0.6), 0.12, 0.5))
    e = t.mul(t.mul(t.math('MAXIMUM', t.edge(0.0006, 0.015, 0.07), t.curv(1200.0, 3000.0)), t.mr(t.noise(160.0, 5.0, 0.6), 0.3, 0.55)), 1.4)
    col = t.mix(t.mr(grain, 0.3, 0.7, 0, 0.3), (0.030, 0.030, 0.031), (0.045, 0.045, 0.046))
    col = t.mix(e, col, (0.50, 0.50, 0.50))
    col = t.mix(t.mul(carbon, 0.9), col, (0.008, 0.007, 0.006))
    t.l(col, bs.inputs['Base Color'])
    t.l(t.mix(e, 0.6, 1.0, 'FLOAT'), bs.inputs['Metallic'])
    r = t.mix(lube, 0.48, 0.12, 'FLOAT'); r = t.mix(e, r, 0.25, 'FLOAT'); r = t.mix(carbon, r, 0.7, 'FLOAT')
    t.l(r, bs.inputs['Roughness'])
    t.l(t.mul(lube, 0.9), bs.inputs['Coat Weight']); bs.inputs['Coat Roughness'].default_value = 0.03
    t.l(t.bump(grain, 0.05, 0.00005), bs.inputs['Normal'])
    return t.m


def simple(name, col, rough=0.5, metal=0.0, noise=0.0, coat=0.0):
    t = NT(name); bs = t.bs
    if noise:
        c = t.mix(t.noise(400.0, 4.0, 0.6), tuple(x * (1 - noise) for x in col), tuple(min(1, x * (1 + noise)) for x in col))
        t.l(c, bs.inputs['Base Color'])
        t.l(t.mr(t.noise(120.0, 4.0, 0.6), 0, 1, rough - 0.08, rough + 0.08), bs.inputs['Roughness'])
    else:
        bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Coat Weight'].default_value = coat
    return t.m


# ---------------------------------------------------------------------------------------------- polymers
def polymer(name, base=(0.016, 0.016, 0.017), rough=0.55, tex='p10', tex_scale=9.0, stip=1.0, stip_scale=650.0,
            wear=0.6, dustc=(0.11, 0.10, 0.088), gloss_mould=0.0, fp=0.0, scuff=0.0, scuff_sph=None, scuff_lift=0.022, pdust_k=0.22, wear_k=2.4):
    t = NT(name); bs = t.bs
    pn = t.tex(PL10N if tex == 'p10' else PL12N, tex_scale)
    pr = t.tex(PL10R if tex == 'p10' else PL12R, tex_scale)
    sm = t.attr('stip')
    vor = t.n('ShaderNodeTexVoronoi', feature='F1', i_Scale=stip_scale, i_Randomness=0.85); t.l(t.obj, vor.inputs['Vector'])
    pit = t.mr(vor.outputs['Distance'], 0.0, 0.55)                       # 0 pit centre .. 1 ridge
    vor2 = t.n('ShaderNodeTexVoronoi', feature='F1', i_Scale=stip_scale * 2.3, i_Randomness=1.0); t.l(t.obj, vor2.inputs['Vector'])
    pit2 = t.mr(vor2.outputs['Distance'], 0.0, 0.6)
    e = t.mul(t.mul(t.curv(500.0, 1600.0), t.mr(t.noise(70.0, 5.0, 0.6), 0.35, 0.6)), wear)
    cav = t.ao(0.005); dust = t.mul(t.math('MAXIMUM', t.mr(cav, 0.80, 0.30), t.curv(-400.0, -2000.0)), 0.45)
    colvar = t.mix(t.mul(t.noise(3.0, 3.0, 0.5), 0.6), base, tuple(x * 1.25 for x in base))
    col = t.mix(e, colvar, tuple(x * wear_k + 0.01 for x in base))
    pdust = t.mul(t.mul(t.math('SUBTRACT', 1.0, pit), sm), pdust_k)
    col = t.mix(pdust, col, dustc)
    col = t.mix(dust, col, dustc)
    sc = None
    if scuff > 0:   # handling scuffs: fine scratches in broad patches, lighter and smoother (abraded skin of the moulding)
        sc = t.mul(t.mul(t.mr(t.tex(SCR, (7.0, 7.0, 3.0), blend=0.3), 0.25, 0.7), t.mr(t.noise(6.0, 3.0, 0.55), 0.48, 0.66)), scuff)
        sc = t.math('MAXIMUM', sc, t.mul(t.mr(t.tex(SMG, 5.0), 0.35, 0.8), t.mul(t.mr(t.noise(4.0, 2.0, 0.5), 0.55, 0.7), scuff * 0.6)))
        # stipple high points polished by hands / gear: ridge tops inside broad rub patches
        rid = t.mul(t.mul(t.mr(pit, 0.55, 0.85), sm), t.mul(t.mr(t.noise(5.0, 3.0, 0.5), 0.40, 0.60), 1.2 * scuff))
        sc = t.math('MAXIMUM', sc, rid)
        if scuff_sph:
            sc = t.math('MAXIMUM', sc, t.mul(t.mul(t.spheres(scuff_sph), t.mr(t.tex(SCR, 11.0), 0.15, 0.55)), scuff))
        sc = t.math('MAXIMUM', sc, t.mul(t.mul(e, 1.4), scuff))
        col = t.mix(sc, col, tuple(min(1.0, x * (2.6 if wear_k > 2 else wear_k * 1.05) + scuff_lift) for x in base))
    t.l(col, bs.inputs['Base Color'])
    r = t.mr(pr, 0.0, 1.0, rough - 0.10, rough + 0.10)
    if gloss_mould: r = t.mix(t.mul(t.mr(t.noise(4.0, 3.0, 0.5), 0.5, 0.7), gloss_mould), r, rough - 0.2, 'FLOAT')
    if fp > 0:
        fpm = t.mul(t.tex(FPR, 14.0), t.mr(t.noise(8.0, 2.0, 0.5), 0.55, 0.7))
        r = t.mix(t.mul(fpm, fp), r, rough - 0.2, 'FLOAT')
    r = t.mix(sm, r, t.mix(pit, rough + 0.22, rough + 0.02, 'FLOAT'), 'FLOAT')
    r = t.mix(e, r, rough - 0.22, 'FLOAT')
    r = t.mix(dust, r, 0.85, 'FLOAT')
    if sc is not None: r = t.mix(sc, r, rough - 0.24, 'FLOAT')
    t.l(t.math('ADD', r, t.objrand(-0.03, 0.03)), bs.inputs['Roughness'])
    nrm = t.nmap(pn, 0.6)
    hgt = t.math('ADD', pit, t.mul(pit2, 0.35))
    sb = t.n('ShaderNodeBump', i_Distance=0.00035); t.l(t.mul(sm, stip), sb.inputs['Strength']); t.l(hgt, sb.inputs['Height']); t.l(nrm, sb.inputs['Normal'])
    t.l(sb.outputs[0], bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value = 0.42
    return t.m


def rubber(name):
    t = NT(name); bs = t.bs
    rn = t.tex(RUBN, 12.0); rr = t.tex(RUBR, 12.0)
    cav = t.ao(0.004); dust = t.mul(t.mr(cav, 0.85, 0.35), 0.8)
    t.l(t.mix(dust, (0.020, 0.020, 0.021), (0.10, 0.092, 0.08)), bs.inputs['Base Color'])
    t.l(t.mr(rr, 0, 1, 0.72, 0.92), bs.inputs['Roughness'])
    t.l(t.nmap(rn, 0.8), bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value = 0.35
    bs.inputs['Sheen Weight'].default_value = 0.15
    return t.m


def glass(name, film=0.0, tint=(0.96, 0.98, 0.97)):
    t = NT(name); bs = t.bs
    bs.inputs['Base Color'].default_value = (*tint, 1)
    bs.inputs['Transmission Weight'].default_value = 1.0; bs.inputs['Roughness'].default_value = 0.005
    bs.inputs['IOR'].default_value = 1.52
    if film:
        bs.inputs['Thin Film Thickness'].default_value = film; bs.inputs['Thin Film IOR'].default_value = 1.38
    return t.m


def emissive(name, col=(1.0, 0.04, 0.02), strength=80.0):
    t = NT(name); bs = t.bs
    bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Emission Color'].default_value = (*col, 1)
    bs.inputs['Emission Strength'].default_value = strength
    return t.m


# ---------------------------------------------------------------------------------------------- marks
LOWER_MARKS = [('dot', 'x', -1, 0.0560, -0.0200, 0.0011),                   # SAFE dot (lever forward)
               ('bar', 'x', -1, 0.0400, -0.0405, 0.0022, 0.00045, 90.0)]    # FIRE dash (lever down)
for _a in (-120, -90, -60, -30, 30, 60):
    _r = 0.0090
    LOWER_MARKS.append(('bar', 'x', -1, 0.0400 + math.cos(math.radians(_a)) * _r, -0.0285 + math.sin(math.radians(_a)) * _r, 0.0006, 0.00022, _a))
LOWER_MARKS += [('dot', 'x', 1, 0.0470, -0.0195, 0.0009), ('bar', 'x', 1, 0.0400, -0.0400, 0.0018, 0.0004, 90.0)]
for _sx, _y in ((1, 0.1400), (-1, 0.1450)):                                  # magwell arrows (mag direction)
    LOWER_MARKS += [('bar', 'x', _sx, _y, -0.0500, 0.0060, 0.00035, 90.0),
                    ('bar', 'x', _sx, _y - 0.0012, -0.0451, 0.0017, 0.00035, 55.0), ('bar', 'x', _sx, _y + 0.0012, -0.0451, 0.0017, 0.00035, 125.0)]
RAIL_MARKS = [('bar', 'z', 1, 0.0062 + 0.0100 * _k + 0.0050, 0.0, 0.0006, 0.0018, 0.0) for _k in range(0, 17) if _k % 2 == 0]
HG_MARKS = [('bar', 'z', 1, 0.0062 + 0.0100 * _k + 0.0050, 0.0, 0.0006, 0.0018, 0.0) for _k in range(18, 46) if _k % 4 == 0]


def build_all():
    M = {}
    M['anod'] = anodized('G_AnodUpper', base=(0.024, 0.024, 0.028), rough=0.47, marks=RAIL_MARKS, mill=1.0, use=1.0, lint=0.6,
                         fan=True, soot=[((0.0150, 0.1050, -0.0010), 0.010, 0.012), ((0.0145, 0.0800, -0.0085), 0.004, 0.007), ((0.0160, 0.1335, 0.0), 0.005, 0.010), ((0.0215, 0.0680, -0.002), 0.005, 0.012),
                               ((0.0200, 0.0700, -0.0040), 0.004, 0.006), ((0.0225, 0.0660, -0.0010), 0.003, 0.006), ((0.0240, 0.0615, 0.0010), 0.002, 0.006)], fp=0.6)
    M['anodL'] = anodized('G_AnodLower', base=(0.034, 0.032, 0.033), rough=0.50, marks=LOWER_MARKS, mill=1.0, fp=0.8, hue_noise=0.4, use=1.0, lint=1.0,
                          calm=[((0.0, 0.0700, -0.0560), 0.012, 0.010), ((0.0, 0.0560, -0.0590), 0.008, 0.008)])
    M['anodHG'] = anodized('G_AnodHG', base=(0.025, 0.025, 0.027), rough=0.48, wear=1.1, rub=1.3, marks=HG_MARKS, fp=0.9, use=0.7, lint=0.5,
                           soot=[((0.0, 0.470, 0.0), 0.004, 0.010)])
    M['anodOptic'] = anodized('G_AnodOptic', base=(0.020, 0.020, 0.022), rough=0.30, wear=0.6, rub=0.5, metal=0.2)
    M['steelP'] = phosphate('G_Phosphate', soot=[((0.0, MUZ + 0.002, 0.0), 0.011, 0.008), ((0.0, 0.5375, 0.0), 0.0105, 0.0040),
                                                 ((0.0, 0.5250, 0.0), 0.0100, 0.0030), ((0.0, 0.5500, 0.0), 0.0100, 0.0030)],
                            haze_sph=[((0.0, 0.5375, 0.0), 0.010, 0.012), ((0.0, MUZ, 0.0), 0.010, 0.010)], mstreak=True)
    M['steelBlk'] = oxide('G_Oxide')
    M['steelBore'] = phosphate('G_BoreSteel', base=(0.010, 0.010, 0.010), rough=0.50, wear=0.2, oil=0.5, metal=0.45,
                               soot=[((0.0, 0.503, 0.0), 0.004, 0.010)])
    M['bolt'] = bolt('G_Bolt')
    M['stainless'] = simple('G_Stainless', (0.50, 0.49, 0.47), 0.32, 1.0, noise=0.1)
    M['grip'] = polymer('G_GripPoly', base=(0.017, 0.017, 0.018), rough=0.58, tex='p10', stip=1.0, stip_scale=700.0, wear=0.9, fp=0.5, scuff=1.0)
    M['stockpoly'] = polymer('G_StockPoly', base=(0.020, 0.020, 0.021), rough=0.55, tex='p12', tex_scale=7.0, stip=0.9, stip_scale=420.0, wear=0.9, gloss_mould=0.5, scuff=0.5)
    M['magpoly'] = polymer('G_MagPoly', base=(0.024, 0.024, 0.024), rough=0.62, tex='p12', tex_scale=10.0, stip=0.7, stip_scale=520.0, wear=1.2, scuff=1.5, scuff_lift=0.034, pdust_k=0.10, dustc=(0.075, 0.070, 0.062),
                         scuff_sph=[((0.0, 0.1335, -0.0175), 0.026, 0.008), ((0.0, 0.1560, -0.1900), 0.030, 0.012)])
    M['poly'] = polymer('G_Poly', base=(0.018, 0.018, 0.019), rough=0.5, tex='p10', stip=0.0, wear=0.5)
    M['rubber'] = rubber('G_Rubber')
    M['glass'] = glass('G_Glass', film=280.0)
    M['glassF'] = glass('G_GlassFront', film=520.0, tint=(0.93, 0.95, 0.98))
    M['dot'] = emissive('G_Dot')
    M['bore'] = simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    M['brass'] = simple('G_Brass', (0.70, 0.48, 0.20), 0.22, 1.0, noise=0.12)
    M['copper'] = simple('G_Copper', (0.80, 0.42, 0.26), 0.25, 1.0, noise=0.08)
    M['primer'] = simple('G_Primer', (0.62, 0.55, 0.42), 0.3, 1.0)
    M['follower'] = simple('G_Follower', (0.02, 0.02, 0.02), 0.5)
    return M
