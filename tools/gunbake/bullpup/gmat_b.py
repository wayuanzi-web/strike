"""玄武 bullpup materials: slate-grey upper shell and butt over a black lower shell / grip / guard (one moulded shader, split at the
shell joint), black fore-grip and magazine, rubber cheek / butt / eyecup, black optic, phosphate barrel group, worn bright bolt and
carbon-stained port hardware; cartridges are real geometry behind a smoked pane."""
import gmat as G
SLATE, BLACK = (0.0530, 0.0605, 0.0720), (0.0125, 0.0128, 0.0138)


def shell(name, split=True, base=SLATE, black=BLACK, shine=(), under=None, soot=(), rough=0.60):
    """glass-filled nylon: fine spark texture with uneven gloss, hand-polished areas, soft continuous rub on convex edges, scratches where it gets set down, grey dust in corners"""
    t = G.NT(name); bs = t.bs; P = t.sep(t.obj); m = t.math
    mul = lambda a, b: t.mul(a, b)
    def scale(col, k):
        x = t.n('ShaderNodeVectorMath', operation='SCALE'); t.l(col, x.inputs[0]); t.l(k, x.inputs['Scale']) if not isinstance(k, float) else setattr(x.inputs['Scale'], 'default_value', k); return x.outputs[0]
    if split:
        zb = t.mr(P[1], -0.0480, -0.0320, -0.0290, -0.0122); low = mul(m('LESS_THAN', P[2], zb), m('GREATER_THAN', P[1], -0.1860))
        low = m('MAXIMUM', low, m('GREATER_THAN', m('ADD', P[1], t.mul(P[2], 0.25, False)), 0.2480)); col = t.mix(low, base, black)
    else: low = None; col = t.mix(t.noise(2.0, 1.0, 0.5), base, tuple(c * 1.05 for c in base))
    col = scale(col, t.mr(t.noise(5.0, 4.0, 0.6), 0.25, 0.75, 0.84, 1.16)); col = scale(col, t.mr(t.noise(900.0, 2.0, 0.6), 0.3, 0.7, 0.88, 1.10))
    st = t.attr('stip')
    # height: spark-eroded grain everywhere, pebble field on the grip
    grain = t.noise(1700.0, 3.0, 0.62); vor = t.n('ShaderNodeTexVoronoi', feature='F1', i_Scale=900.0, i_Randomness=0.9); t.l(t.obj, vor.inputs['Vector']); peb = t.mr(vor.outputs['Distance'], 0.05, 0.55, 1.0, 0.0)
    # masks
    curv = t.mr(t.attr('curv'), 160.0, 1500.0); soft = mul(curv, t.mr(t.noise(9.0, 4.0, 0.6), 0.30, 0.70, 0.25, 0.95))      # continuous, only its strength drifts
    conc = t.mr(t.attr('curv'), -150.0, -1400.0); ao = t.mr(t.ao(0.007), 0.85, 0.35); dust = mul(m('MAXIMUM', conc, ao), t.mr(t.noise(30.0, 5.0, 0.65), 0.25, 0.65, 0.25, 0.85))
    scr = t.mr(t.tex(G.SCR, (6.0, 6.0, 3.0), blend=0.3), 0.22, 0.65); patch = t.mr(t.noise(7.0, 4.0, 0.6), 0.47, 0.66); scuff = mul(mul(scr, patch), 0.55)
    if under is not None: scuff = m('MAXIMUM', scuff, mul(mul(t.mr(P[2], under + 0.0060, under), t.mr(t.tex(G.SCR, (9.0, 5.0, 9.0), blend=0.3), 0.12, 0.45)), 0.95))
    hand = mul(t.spheres(shine), t.mr(t.noise(16.0, 4.0, 0.6), 0.25, 0.70, 0.45, 1.0)) if shine else None
    # colour
    lift = t.mix(0.5, scale(col, 2.1), (0.110, 0.113, 0.118)); col = t.mix(mul(soft, 0.42), col, lift); col = t.mix(mul(scuff, 0.85), col, lift); col = t.mix(mul(st, mul(peb, 0.11)), col, lift)
    if hand is not None: col = t.mix(mul(hand, 0.45), col, scale(col, 0.72))
    col = t.mix(mul(dust, 0.42), col, (0.105, 0.098, 0.086))
    r = t.mr(t.noise(12.0, 5.0, 0.65), 0.25, 0.75, rough - 0.09, rough + 0.10); r = m('ADD', r, t.mul(m('SUBTRACT', t.noise(420.0, 3.0, 0.6), 0.5), 0.16, False)); r = t.mix(t.mul(t.mr(t.tex(G.SMG, 6.0), 0.3, 0.9), 0.45), r, rough - 0.16, 'FLOAT')
    r = t.mix(soft, r, rough - 0.20, 'FLOAT'); r = t.mix(scuff, r, rough - 0.12, 'FLOAT')
    if hand is not None: r = t.mix(mul(hand, 0.9), r, 0.27, 'FLOAT')
    r = t.mix(dust, r, 0.88, 'FLOAT')
    if soot:
        s = mul(t.spheres(soot), t.mr(t.noise(70.0, 5.0, 0.65), 0.22, 0.60, 0.45, 1.0)); col = t.mix(mul(s, 0.80), col, (0.0075, 0.0068, 0.0062)); r = t.mix(s, r, 0.74, 'FLOAT')
    t.l(col, bs.inputs['Base Color']); t.l(r, bs.inputs['Roughness'])
    flat = m('SUBTRACT', 1.0, mul(hand, 0.55)) if hand is not None else 1.0
    b = t.n('ShaderNodeBump', i_Distance=0.00009); t.l(mul(flat, 0.55) if hand is not None else None, b.inputs['Strength']) if hand is not None else setattr(b.inputs['Strength'], 'default_value', 0.55); t.l(grain, b.inputs['Height']); t.l(t.nmap(t.tex(G.PL10N, 8.0), 0.55), b.inputs['Normal'])
    b2 = t.n('ShaderNodeBump', i_Distance=0.00034); t.l(mul(st, 0.85), b2.inputs['Strength']); t.l(peb, b2.inputs['Height']); t.l(b.outputs[0], b2.inputs['Normal'])
    b3 = t.n('ShaderNodeBump', i_Distance=0.00005, invert=True); b3.inputs['Strength'].default_value = 0.5; t.l(scuff, b3.inputs['Height']); t.l(b2.outputs[0], b3.inputs['Normal']); t.l(b3.outputs[0], bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value = 0.45
    return t.m


def steel(name, base, dark, soot, rough=0.34, wear=0.9):
    """bare / worn steel: brushed along Y, bright contact wear, oily carbon in patches"""
    t = G.NT(name); bs = t.bs; m = t.math; mul = t.mul
    br = t.noise(1.0, 3.0, 0.6, t.mapping((900.0, 24.0, 900.0))); e = mul(t.curv(200.0, 1600.0), wear); rub = t.mr(t.noise(22.0, 5.0, 0.65), 0.35, 0.62)
    col = t.mix(rub, dark, base); col = t.mix(t.mul(br, 0.35), col, tuple(c * 0.6 for c in base)); col = t.mix(mul(e, 0.9), col, (0.62, 0.61, 0.59))
    s = t.mul(t.spheres(soot), t.mr(t.noise(60.0, 5.0, 0.65), 0.28, 0.62)); grime = t.mul(t.mr(t.ao(0.004), 0.85, 0.35), 0.75); s = m('MAXIMUM', s, grime)
    col = t.mix(mul(s, 0.88), col, (0.010, 0.0088, 0.0078)); t.l(col, bs.inputs['Base Color'])
    t.l(t.mix(s, 0.95, 0.25, 'FLOAT'), bs.inputs['Metallic']); r = t.mix(br, rough - 0.08, rough + 0.14, 'FLOAT'); r = t.mix(e, r, 0.24, 'FLOAT'); t.l(t.mix(s, r, 0.68, 'FLOAT'), bs.inputs['Roughness'])
    t.l(t.bump(br, 0.25, 0.00004), bs.inputs['Normal']); return t.m


def smoked(name):
    m = G.glass(name, tint=(0.80, 0.74, 0.66)); return m


def build_all():
    M = {}
    M['slate'] = shell('G_Shell', shine=[((0.0, -0.0150, -0.0950), 0.018, 0.030), ((0.0, 0.0350, -0.0700), 0.010, 0.026), ((0.0, 0.0700, -0.1420), 0.012, 0.030), ((0.0, 0.1400, -0.0850), 0.010, 0.030), ((-0.0230, 0.0350, -0.0100), 0.010, 0.022), ((0.0, 0.1050, 0.0420), 0.010, 0.035)],
                       under=-0.1470, soot=[((0.0260, -0.1720, 0.0040), 0.010, 0.022), ((0.0250, -0.2000, 0.0090), 0.004, 0.030), ((0.0240, -0.1250, -0.0110), 0.006, 0.016)])
    M['poly'] = shell('G_BlackPoly', split=False, base=(0.0135, 0.0138, 0.0148), shine=[((0.0, 0.2080, -0.0850), 0.016, 0.026)], under=-0.1270, rough=0.56)
    M['magpoly'] = shell('G_MagPoly', split=False, base=(0.0165, 0.0168, 0.0178), shine=[((0.0, -0.1050, -0.1300), 0.012, 0.030)], under=-0.1960, rough=0.58)
    M['smokeglass'] = smoked('G_SmokeGlass')
    M['rubber'] = r = G.rubber('G_Rubber'); nt = r.node_tree; bs = nt.nodes['Principled BSDF']
    if bs.inputs['Base Color'].links:
        src = bs.inputs['Base Color'].links[0].from_socket; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = 0.34; hs.inputs['Saturation'].default_value = 0.5; nt.links.new(src, hs.inputs['Color']); nt.links.new(hs.outputs[0], bs.inputs['Base Color'])
    M['anod'] = G.anodized('G_AnodRail', base=(0.022, 0.022, 0.025), rough=0.45, wear=0.5, rub=0.6, mill=1.0, metal=0.3)
    M['anodOptic'] = G.anodized('G_AnodOptic', base=(0.019, 0.019, 0.021), rough=0.42, wear=0.6, rub=0.5, metal=0.2)
    M['steelP'] = G.phosphate('G_Phosphate', base=(0.042, 0.043, 0.045), rough=0.50, wear=1.0, oil=0.6, metal=0.60, soot=[((0.0, 0.4280, 0.0), 0.014, 0.012), ((0.0, 0.4000, 0.0), 0.012, 0.010), ((0.0, 0.2900, 0.0165), 0.006, 0.010)],
                              haze_sph=[((0.0, 0.4000, 0.0), 0.014, 0.018)], band=(0.372, 0.386, 0.412, 0.428))
    M['steelBlk'] = G.oxide('G_Oxide')
    M['boltst'] = steel('G_BoltSteel', (0.46, 0.455, 0.44), (0.17, 0.168, 0.165), [((0.0, -0.0900, 0.0), 0.010, 0.020), ((0.0140, -0.1330, -0.0060), 0.003, 0.010)], rough=0.30)
    M['portst'] = steel('G_PortSteel', (0.120, 0.120, 0.122), (0.040, 0.040, 0.042), [((0.0300, -0.1640, 0.0060), 0.007, 0.012), ((0.0250, -0.1000, -0.0080), 0.004, 0.012)], rough=0.40, wear=0.8)
    M['glassF'] = G.glass('G_GlassFront', film=520.0, tint=(0.90, 0.95, 0.99)); M['glass'] = G.glass('G_Glass')
    M['dot'] = G.emissive('G_Dot', col=(1.0, 0.45, 0.06), strength=30.0)
    M['brassS'] = G.simple('G_BrassS', (0.62, 0.40, 0.140), 0.34, 0.55, noise=0.3); M['copperS'] = G.simple('G_CopperS', (0.58, 0.245, 0.120), 0.34, 0.55, noise=0.2)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    return M
