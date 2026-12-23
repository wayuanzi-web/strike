"""虎賁 materials: blued-black stove-enamelled stamped steel, phosphate barrel group, laminated varnished wood, ribbed steel magazine."""
import os
import gmat as G
HERE = os.path.dirname(os.path.abspath(__file__))
G.WEAR_R, G.WEAR_L, G.WEAR_B = (f'{HERE}/tex/wear_{k}.png' for k in 'RLB')
G.WY0, G.WY1 = -0.02, 0.30


def wood(name, dark=(0.036, 0.0130, 0.0056), mid=(0.108, 0.0385, 0.0142), light=(0.205, 0.086, 0.032), raw=(0.36, 0.220, 0.120), lam=0.00185, wear=1.55, varnish=0.33):
    """varnished laminated birch, fully procedural in gun space (metres). Veneers are stacked across the gun (X), grain runs
    along Y: flat flanks show face grain, every curved surface shows contour lines of the glue joints. Wear: varnish rubbed
    through to pale raw wood on edges, dents that broke the finish, fine handling scratches, grime in the pores."""
    t = G.NT(name); bs = t.bs; P = t.sep(t.obj); m = t.math
    def vec(sx, sy, sz, warp=0.0):
        cb = t.n('ShaderNodeCombineXYZ')
        for i, (p, s) in enumerate(zip(P, (sx, sy, sz))): t.l(t.mul(p, s, False), cb.inputs[i])
        return cb.outputs[0]
    wob = m('ADD', t.mul(m('SUBTRACT', t.noise(1.0, 3.0, 0.5, vec(18, 7, 18)), 0.5), 0.0016, False), t.mul(m('SUBTRACT', t.noise(1.0, 2.0, 0.5, vec(70, 18, 70)), 0.5), 0.0003, False))
    # flat sides cut the veneers at a very shallow angle: the ply boundary runs out in long feathered flames along the grain, never a straight step
    tc = t.n('ShaderNodeTexCoord'); sn = t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Normal'], sn.inputs[0]); face = t.mr(m('ABSOLUTE', sn.outputs[0]), 0.90, 0.985)
    flame = m('ADD', t.mul(m('SUBTRACT', t.noise(1.0, 3.0, 0.55, vec(18, 7, 120)), 0.5), 0.0042, False), t.mul(m('SUBTRACT', t.noise(1.0, 2.0, 0.6, vec(18, 30, 900)), 0.5), 0.0013, False))
    wob = m('ADD', wob, t.mul(face, flame, False))
    li = m('DIVIDE', m('ADD', m('ADD', P[0], wob), 0.05), lam); fl = m('FLOOR', li); fr = m('FRACT', li)
    glue = t.mr(m('ABSOLUTE', m('SUBTRACT', fr, 0.5)), 0.40, 0.475)                                 # thin dark glue line between veneers
    wn = t.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); t.l(fl, wn.inputs['W']); vn = wn.outputs['Value']            # each veneer its own tone
    shift = t.mul(fl, 0.37, False)
    cb = t.n('ShaderNodeCombineXYZ'); t.l(t.mul(P[1], 9.0, False), cb.inputs[0]); t.l(m('ADD', t.mul(P[2], 95.0, False), shift), cb.inputs[1]); t.l(shift, cb.inputs[2])
    cath = t.noise(1.0, 3.0, 0.55, cb.outputs[0])                                                   # broad cathedral figure
    ring = m('ADD', t.mul(m('SINE', t.mul(cath, 46.0, False)), 0.5, False), 0.5)
    cb2 = t.n('ShaderNodeCombineXYZ'); t.l(t.mul(P[1], 55.0, False), cb2.inputs[0]); t.l(m('ADD', t.mul(P[2], 2600.0, False), shift), cb2.inputs[1]); t.l(t.mul(P[0], 2600.0, False), cb2.inputs[2])
    fib = t.noise(1.0, 3.0, 0.6, cb2.outputs[0])                                                    # fibres
    cb3 = t.n('ShaderNodeCombineXYZ'); t.l(t.mul(P[1], 260.0, False), cb3.inputs[0]); t.l(m('ADD', t.mul(P[2], 3400.0, False), shift), cb3.inputs[1]); t.l(t.mul(P[0], 3400.0, False), cb3.inputs[2])
    pore = t.mr(t.noise(1.0, 1.0, 0.5, cb3.outputs[0]), 0.62, 0.74)                                  # short dark pores
    tone = m('ADD', m('ADD', t.mul(ring, 0.30, False), t.mul(fib, 0.62, False)), t.mul(m('SUBTRACT', vn, 0.5), 0.34, False))
    tone = m('ADD', tone, t.mul(m('SUBTRACT', t.noise(9.0, 3.0, 0.5), 0.5), 0.45, False))
    col = t.mix(t.mr(tone, 0.10, 0.48), dark, mid); col = t.mix(t.mr(tone, 0.48, 0.95), col, light)
    col = t.mix(t.mul(pore, 0.55), col, dark); glue = t.mul(glue, m('SUBTRACT', 1.0, t.mul(face, 0.72)));
    col = t.mix(t.mul(glue, 0.85), col, tuple(c * 0.55 for c in dark))
    # wear
    edge = t.mul(t.mul(t.curv(180.0, 900.0), t.mr(t.noise(55.0, 6.0, 0.65), 0.40, 0.62)), 1.25 * wear)
    rub = t.mul(t.mr(t.noise(9.0, 4.0, 0.55), 0.60, 0.74), t.mul(t.mr(t.tex(G.SCR, (7.0, 3.0, 7.0), blend=0.3), 0.20, 0.7), 0.55 * wear))
    vor = t.n('ShaderNodeTexVoronoi', feature='F1', i_Scale=74.0, i_Randomness=1.0); t.l(t.obj, vor.inputs['Vector'])
    sel = t.n('ShaderNodeSeparateColor'); t.l(vor.outputs['Color'], sel.inputs[0])
    dsz = t.mr(sel.outputs[1], 0.0, 1.0, 0.07, 0.24); on = m('GREATER_THAN', sel.outputs[0], 0.12)
    dent = t.mul(m('SUBTRACT', 1.0, t.mr(m('DIVIDE', vor.outputs['Distance'], dsz), 0.35, 1.0)), on)
    drim = t.mul(dent, t.mr(t.noise(600.0, 3.0, 0.6), 0.45, 0.60))
    bare = m('MAXIMUM', edge, m('MAXIMUM', rub, t.mul(drim, 0.75))); chk = t.attr('stip'); bare = t.mul(bare, m('SUBTRACT', 1.0, t.mul(chk, 0.86)))
    rawc = t.mix(t.mr(fib, 0.3, 0.7), tuple(c * 0.62 for c in raw), raw); rawc = t.mix(t.mr(t.noise(20.0, 4.0, 0.6), 0.45, 0.7), rawc, tuple(c * 0.55 for c in raw))     # handled raw wood is grey-brown, not clean
    col = t.mix(t.mul(bare, 0.80), col, rawc)
    cav = t.ao(0.005); grime = t.mul(m('MAXIMUM', t.mr(cav, 0.75, 0.30), t.curv(-250.0, -1500.0)), 0.75); grime = m('MAXIMUM', grime, t.mul(chk, 0.38))
    col = t.mix(grime, col, (0.022, 0.013, 0.008))
    t.l(t.vary(col, 0.95, 1.05), bs.inputs['Base Color'])
    smg = t.tex(G.SMG, 4.0); r = m('ADD', varnish, t.mul(t.mr(smg, 0.2, 0.9), 0.16, False)); r = m('ADD', r, t.mul(t.mr(t.noise(6.0, 3.0, 0.5), 0.4, 0.7), 0.10, False))
    r = t.mix(bare, r, 0.72, 'FLOAT'); r = t.mix(grime, r, 0.85, 'FLOAT'); t.l(r, bs.inputs['Roughness'])
    h = m('SUBTRACT', m('SUBTRACT', t.mul(fib, 0.18, False), t.mul(pore, 0.30, False)), t.mul(glue, 0.35, False)); h = m('SUBTRACT', h, t.mul(dent, 6.5, False))
    t.l(t.bump(h, 0.55, 0.00016), bs.inputs['Normal']); bs.inputs['Specular IOR Level'].default_value = 0.5
    return t.m


def build_all():
    M = {}
    M['park'] = G.anodized('G_Enamel', base=(0.0205, 0.0215, 0.0245), rough=0.43, mill=0.0, use=1.0, lint=0.5, fp=0.6, wear=0.62, scr_tone=0.085, nick_k=1.1, metal=0.35,
                           soot=[((0.0170, 0.1350, 0.0100), 0.014, 0.018), ((0.0, 0.2360, 0.0300), 0.010, 0.012)])
    M['steelP'] = G.phosphate('G_Phosphate', base=(0.030, 0.031, 0.033), rough=0.55, wear=0.9, oil=0.5, metal=0.45, soot=[((0.0, 0.6050, 0.0), 0.016, 0.014), ((0.0, 0.5800, 0.0100), 0.008, 0.008), ((0.0, 0.4380, 0.0262), 0.008, 0.012)],
                              haze_sph=[((0.0, 0.5800, 0.0), 0.014, 0.018)], band=(0.548, 0.572, 0.590, 0.612))
    M['steelBlk'] = G.oxide('G_Oxide')
    M['bolt'] = G.bolt('G_Bolt')
    M['carrier'] = G.phosphate('G_Carrier', base=(0.150, 0.150, 0.155), rough=0.40, wear=1.0, oil=0.7, metal=0.80)
    M['magsteel'] = G.anodized('G_MagSteel', base=(0.026, 0.027, 0.029), rough=0.46, mill=0.0, use=0.0, lint=0.6, fp=0.6, wear=0.75, rub=1.0, metal=0.40)
    M['paint'] = G.simple('G_Paint', (0.72, 0.70, 0.56), 0.55, 0.0, noise=0.1)
    M['wood'] = wood('G_Wood')
    M['brass'] = G.simple('G_Brass', (0.58, 0.40, 0.17), 0.32, 1.0, noise=0.25)
    M['copper'] = G.simple('G_Copper', (0.60, 0.30, 0.17), 0.34, 1.0, noise=0.15)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    M['steelP2'] = M['steelP']
    return M
