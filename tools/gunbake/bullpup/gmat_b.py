"""玄武 bullpup materials: deep slate-blue moulded body, black fore-grip and magazine, rubber cheek/butt/eyecup, black optic, phosphate barrel group, blackened steel handle and port hardware, smoked magazine windows."""
import gmat as G
SLATE = (0.0330, 0.0415, 0.0545)


def smoke(name):                                                                                           # amber-brown smoked strip: cartridges read as soft brass bars behind it
    t = G.NT(name); bs = t.bs; P = t.sep(t.obj); m = t.math
    s = m('ADD', P[2], t.mul(P[1], 0.10, False)); q = m('ABSOLUTE', m('SUBTRACT', m('FRACT', m('DIVIDE', m('ADD', s, 1.0), 0.0088)), 0.5))
    bar = t.mr(q, 0.18, 0.40, 1.0, 0.0); col = t.mix(bar, (0.020, 0.013, 0.009), (0.105, 0.062, 0.027))
    col = t.mix(t.mr(t.noise(40.0, 4.0, 0.6), 0.45, 0.75, 0.0, 0.35), col, (0.05, 0.045, 0.04)); t.l(col, bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.16; bs.inputs['Specular IOR Level'].default_value = 0.6
    return t.m


def slate(name):                                                                                           # slate body; the fore-end cap and the magazine-well lip are a black glass-filled insert
    mat = G.polymer(name, base=SLATE, rough=0.56, tex='p10', tex_scale=9.0, stip=0.8, stip_scale=1050.0, wear=1.0, fp=0.6, scuff=0.62, dustc=(0.150, 0.150, 0.140), wear_k=2.1, scuff_lift=0.026, pdust_k=0.05)
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; t = G.NT.__new__(G.NT); t.__dict__.update(G.NT('_tmp').__dict__); t.m = mat; t.N, t.L, t.bs = nt.nodes, nt.links, bs
    tc = t.n('ShaderNodeTexCoord'); t.obj = tc.outputs['Object']; P = t.sep(t.obj); m = t.math
    cap = m('GREATER_THAN', m('ADD', P[1], t.mul(P[2], 0.25, False)), 0.2480); lip = m('LESS_THAN', P[2], m('ADD', -0.0545, t.mul(m('GREATER_THAN', P[1], -0.0600), -1.0, False)))
    lip = t.mul(lip, m('LESS_THAN', P[1], -0.0700)); lip = t.mul(lip, m('GREATER_THAN', P[1], -0.1860)); k = m('MAXIMUM', cap, lip)
    src = bs.inputs['Base Color'].links[0].from_socket; hs = t.n('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.35; hs.inputs['Value'].default_value = 0.42; t.l(src, hs.inputs['Color'])
    t.l(t.mix(k, src, hs.outputs[0]), bs.inputs['Base Color']); return mat


def build_all():
    M = {}
    M['slate'] = slate('G_Slate')
    M['poly'] = G.polymer('G_BlackPoly', base=(0.017, 0.017, 0.019), rough=0.55, tex='p12', tex_scale=10.0, stip=0.0, wear=0.8, scuff=0.8, scuff_lift=0.025)
    M['magpoly'] = G.polymer('G_MagPoly', base=(0.020, 0.021, 0.023), rough=0.58, tex='p12', tex_scale=10.0, stip=0.0, wear=1.0, scuff=1.0, scuff_lift=0.03, dustc=(0.080, 0.075, 0.066))
    M['smoke'] = smoke('G_Smoke')
    M['rubber'] = r = G.rubber('G_Rubber'); nt = r.node_tree; bs = nt.nodes['Principled BSDF']      # darker than the default pad: it sits next to slate, not black
    if bs.inputs['Base Color'].links:
        src = bs.inputs['Base Color'].links[0].from_socket; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = 0.34; hs.inputs['Saturation'].default_value = 0.5; nt.links.new(src, hs.inputs['Color']); nt.links.new(hs.outputs[0], bs.inputs['Base Color'])
    M['anod'] = G.anodized('G_AnodRail', base=(0.022, 0.022, 0.025), rough=0.45, wear=0.7, rub=0.6, mill=1.0, metal=0.3)
    M['anodOptic'] = G.anodized('G_AnodOptic', base=(0.019, 0.019, 0.021), rough=0.42, wear=0.6, rub=0.5, metal=0.2)
    M['steelP'] = G.phosphate('G_Phosphate', base=(0.032, 0.033, 0.035), rough=0.55, wear=0.9, oil=0.5, metal=0.45, soot=[((0.0, 0.4280, 0.0), 0.014, 0.012), ((0.0, 0.4000, 0.0), 0.012, 0.010), ((0.0, 0.2900, 0.0165), 0.006, 0.010)],
                              haze_sph=[((0.0, 0.4000, 0.0), 0.014, 0.018)], band=(0.372, 0.386, 0.412, 0.428))
    M['steelBlk'] = G.oxide('G_Oxide')
    M['carrier'] = G.phosphate('G_Carrier', base=(0.150, 0.150, 0.155), rough=0.40, wear=1.0, oil=0.7, metal=0.80)
    M['glassF'] = G.glass('G_GlassFront', film=520.0, tint=(0.90, 0.95, 0.99)); M['glass'] = G.glass('G_Glass')
    M['dot'] = G.emissive('G_Dot', col=(1.0, 0.45, 0.06), strength=30.0)
    M['brass'] = G.simple('G_Brass', (0.58, 0.40, 0.17), 0.32, 1.0, noise=0.25); M['copper'] = G.simple('G_Copper', (0.60, 0.30, 0.17), 0.34, 1.0, noise=0.15)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    return M
