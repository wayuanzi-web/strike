"""磐式 LMG materials: grey-black phosphate / anodise, field-grey polymer, olive polymer + canvas ammo pouch, brass, dark links."""
import os
import gmat as G
HERE = os.path.dirname(os.path.abspath(__file__))
G.WEAR_R, G.WEAR_L, G.WEAR_B = (f'{HERE}/tex/wear_{k}.png' for k in 'RLB')
G.WY0, G.WY1 = -0.02, 0.50
GREY = (0.044, 0.049, 0.046)


def build_all():
    M = {}
    M['park'] = G.anodized('G_Park', base=(0.027, 0.028, 0.030), rough=0.56, mill=0.4, use=0.75, lint=0.6, fp=0.4, wear=0.8, scr_tone=0.060, nick_k=0.6, metal=0.30,
                           soot=[((0.0220, 0.139, -0.004), 0.013, 0.016), ((0.0, 0.146, 0.0140), 0.016, 0.014), ((0.0230, 0.132, 0.0180), 0.010, 0.012)])
    M['steelP'] = G.phosphate('G_Phosphate', base=(0.034, 0.035, 0.035), rough=0.62, wear=0.7, oil=0.35, metal=0.40,
                              soot=[((0.0, 0.705, 0.0), 0.012, 0.012), ((0.0, 0.552, -0.0245), 0.010, 0.014)], haze_sph=[((0.0, 0.690, 0.0), 0.014, 0.020)],
                              band=(0.640, 0.668, 0.690, 0.710))
    M['steelBlk'] = G.oxide('G_Oxide')
    M['bolt'] = G.bolt('G_Bolt')
    M['poly'] = G.polymer('G_Poly', base=GREY, rough=0.62, tex='p10', stip=0.75, stip_scale=700.0, wear=0.8, fp=0.6, scuff=1.0, dustc=(0.12, 0.115, 0.10), wear_k=1.9, scuff_lift=0.022)
    M['olivepoly'] = G.polymer('G_OlivePoly', base=(0.036, 0.040, 0.021), rough=0.68, tex='p12', tex_scale=10.0, stip=0.0, wear=0.25, scuff=0.35, dustc=(0.075, 0.072, 0.050), wear_k=1.15, scuff_lift=0.004)
    M['canvas'] = fabric('G_Canvas', (0.046, 0.049, 0.027), 1500.0)
    M['webbing'] = fabric('G_Webbing', (0.021, 0.023, 0.014), 900.0)
    M['rubber'] = G.rubber('G_Rubber')
    M['anodOptic'] = G.anodized('G_AnodOptic', base=(0.021, 0.021, 0.023), rough=0.48, wear=0.6, rub=0.5, metal=0.2)
    M['steelP2'] = M['steelP']
    M['link'] = G.simple('G_Link', (0.040, 0.038, 0.036), 0.42, 0.85, noise=0.35)
    M['brass'] = G.simple('G_Brass', (0.58, 0.40, 0.17), 0.32, 1.0, noise=0.25)
    M['copper'] = G.simple('G_Copper', (0.60, 0.30, 0.17), 0.34, 1.0, noise=0.15)
    M['glassF'] = G.glass('G_GlassFront', film=480.0, tint=(0.94, 0.92, 0.98)); M['glass'] = M['glassF']
    M['dot'] = G.emissive('G_Dot', col=(1.0, 0.05, 0.02), strength=25.0)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    return M


def fabric(name, base, thread):
    """woven nylon: crossed thread bump, faded high spots, dust in the folds."""
    t = G.NT(name); bs = t.bs; P = t.sep(t.obj)
    w1 = t.math('SINE', t.mul(t.math('ADD', P[0], P[1]), thread * 2.0, False)); w2 = t.math('SINE', t.mul(P[2], thread * 2.0, False))
    wv = t.math('ADD', t.mul(t.math('MULTIPLY', w1, w2), 0.25, False), 0.5)
    fade = t.mul(t.math('MAXIMUM', t.curv(120.0, 700.0), t.mr(t.noise(28.0, 5.0, 0.6), 0.55, 0.8)), 0.38)
    dust = t.mul(t.math('MAXIMUM', t.curv(-120.0, -600.0), t.mr(t.noise(14.0, 5.0, 0.6), 0.5, 0.75)), 0.45)
    col = t.mix(wv, tuple(c * 0.78 for c in base), tuple(c * 1.22 for c in base)); col = t.mix(fade, col, tuple(c * 1.5 for c in base)); col = t.mix(dust, col, (0.13, 0.115, 0.085))
    t.l(t.vary(col), bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.93
    t.l(t.bump(wv, 0.35, 0.00012), bs.inputs['Normal'])
    try: bs.inputs['Sheen Weight'].default_value = 0.04
    except KeyError: pass
    return t.m
