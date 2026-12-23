"""Shared shaders first written for the bullpup: moulded polymer with handling shine / soft edge rub / dust / soot, and worn brushed steel with carbon."""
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


def steel(name, base, dark, soot, rough=0.34, wear=0.9, metal=0.95):
    """bare / worn steel: brushed along Y, bright contact wear, oily carbon in patches"""
    t = G.NT(name); bs = t.bs; m = t.math; mul = t.mul
    br = t.noise(1.0, 3.0, 0.6, t.mapping((900.0, 24.0, 900.0))); e = mul(t.curv(200.0, 1600.0), wear); rub = t.mr(t.noise(22.0, 5.0, 0.65), 0.35, 0.62)
    col = t.mix(rub, dark, base); col = t.mix(t.mul(br, 0.35), col, tuple(c * 0.6 for c in base)); col = t.mix(mul(e, 0.9), col, (0.62, 0.61, 0.59))
    s = t.mul(t.spheres(soot), t.mr(t.noise(60.0, 5.0, 0.65), 0.28, 0.62)); grime = t.mul(t.mr(t.ao(0.004), 0.85, 0.35), 0.75); s = m('MAXIMUM', s, grime)
    col = t.mix(mul(s, 0.88), col, (0.010, 0.0088, 0.0078)); t.l(col, bs.inputs['Base Color'])
    t.l(t.mix(s, metal, 0.25, 'FLOAT'), bs.inputs['Metallic']); r = t.mix(br, rough - 0.08, rough + 0.14, 'FLOAT'); r = t.mix(e, r, 0.24, 'FLOAT'); t.l(t.mix(s, r, 0.68, 'FLOAT'), bs.inputs['Roughness'])
    t.l(t.bump(br, 0.25, 0.00004), bs.inputs['Normal']); return t.m
