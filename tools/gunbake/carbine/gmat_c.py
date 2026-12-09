"""嵐式 carbine materials: the rifle kit's material functions (gun/gmat.py) with carbine positions and a two-tone scheme:
black type III anodised metal + FDE (flat dark earth) polymer furniture; magazine smoked window showing the brass stack."""
import math, os
import gmat as G

HERE = os.path.dirname(os.path.abspath(__file__))
G.WEAR_R, G.WEAR_L, G.WEAR_B = (f'{HERE}/tex/wear_{k}.png' for k in 'RLB')
MUZ = 0.458; PORTS = 0.4495
FDE = (0.255, 0.185, 0.100)
FDE_DUST = (0.34, 0.29, 0.21)
RAIL_TICKS = [('bar', 'z', 1, 0.0062 + 0.0100 * k + 0.0050, 0.0, 0.0006, 0.0018, 0.0) for k in range(0, 35) if k % 2 == 0]


def window(m, MYC=0.1335, MTZ=-0.0175):
    """overlay the smoked window (attribute 'win') on a polymer material: base colour shows staggered brass cases
    (horizontal bands at the 4.9 mm round pitch, copper at the front), glossy, coated."""
    t = G.NT.__new__(G.NT); t.m = m; t.t = m.node_tree; t.N = t.t.nodes; t.L = t.t.links
    t.bs = next(n for n in t.N if n.type == 'BSDF_PRINCIPLED'); t.tc = next(n for n in t.N if n.type == 'TEX_COORD'); t.obj = t.tc.outputs['Object']
    P = t.sep(t.obj)
    s = t.math('SUBTRACT', MTZ, P[2])
    off = t.mul(t.math('POWER', t.math('MAXIMUM', t.math('SUBTRACT', s, 0.05), 0.0), 2.0), 2.0833, False)
    yp = t.math('SUBTRACT', t.math('SUBTRACT', P[1], MYC), off)
    # window mask computed from object coordinates (robust to decimation): rounded-rect distance in (s, yp), side faces only
    S0, S1, Y0, Y1, R = 0.040, 0.116, -0.0225, 0.0170, 0.0035
    qx = t.math('SUBTRACT', t.math('ABSOLUTE', t.math('SUBTRACT', s, (S0 + S1) / 2)), (S1 - S0) / 2 - R)
    qy = t.math('SUBTRACT', t.math('ABSOLUTE', t.math('SUBTRACT', yp, (Y0 + Y1) / 2)), (Y1 - Y0) / 2 - R)
    out = t.math('SQRT', t.math('ADD', t.math('POWER', t.math('MAXIMUM', qx, 0.0), 2.0), t.math('POWER', t.math('MAXIMUM', qy, 0.0), 2.0)))
    d = t.math('SUBTRACT', t.math('ADD', out, t.math('MINIMUM', t.math('MAXIMUM', qx, qy), 0.0)), R)
    side = t.mr(t.math('ABSOLUTE', P[0]), 0.0110, 0.0113)
    w = t.mul(t.mr(d, -0.0003, -0.0007), side)
    # staggered double-stack seen from the side: rows 4.9 mm apart, every other row 1.8 mm further forward;
    # case (brass) to yp~0.008, bullet (copper) tapering to the tip; follower (black) below the last round
    rp = t.math('DIVIDE', s, 0.0049); row = t.math('FLOOR', rp); v = t.math('FRACT', rp)
    shift = t.mul(t.math('FLOORED_MODULO', row, 2.0), 0.0018, False)
    ys = t.math('SUBTRACT', yp, shift)
    tip = t.mr(ys, 0.0085, 0.0140, 1.0, 0.15)                                       # ogive narrows the band
    half = t.mul(tip, 0.44, False)
    band = t.math('MULTIPLY', t.math('SUBTRACT', half, t.math('ABSOLUTE', t.math('SUBTRACT', v, 0.5))), 16.0, True)
    band = t.mul(band, t.mr(ys, 0.0145, 0.0135))                                    # end of the round
    shade = t.math('POWER', t.math('SINE', t.mul(v, math.pi, False)), 0.7)            # cylindrical shading
    cu = t.mr(ys, 0.0078, 0.0092)
    rnd = t.mix(cu, (0.50, 0.33, 0.10), (0.46, 0.19, 0.09))
    rnd = t.mix(t.mul(shade, 0.85), t.mix(0.5, rnd, (0.0, 0.0, 0.0)), rnd)
    inner = t.mix(band, (0.004, 0.0035, 0.003), rnd)
    fol = t.mul(t.mr(s, 0.1035, 0.1045), t.mr(s, 0.1125, 0.1115))                    # follower under the last round
    inner = t.mix(t.mr(s, 0.1040, 0.1048), inner, (0.003, 0.003, 0.003))
    inner = t.mix(fol, inner, (0.020, 0.020, 0.021))
    smoke = t.mix(0.62, inner, (0.006, 0.0055, 0.005))                              # dark smoked polymer in front
    rim = t.mr(d, -0.0012, -0.0003)                                                 # thicker, darker plastic at the window edge
    smoke = t.mix(t.mul(rim, 0.7), smoke, (0.010, 0.008, 0.006))
    bl = t.bs.inputs['Base Color'].links[0].from_socket
    t.l(t.mix(w, bl, smoke), t.bs.inputs['Base Color'])
    rl = t.bs.inputs['Roughness'].links[0].from_socket
    t.l(t.mix(w, rl, 0.08, 'FLOAT'), t.bs.inputs['Roughness'])
    t.l(t.mul(w, 0.8), t.bs.inputs['Coat Weight']); t.bs.inputs['Coat Roughness'].default_value = 0.05
    return m


def build_all():
    M = {}
    M['anod'] = G.anodized('G_AnodUpper', base=(0.024, 0.024, 0.028), rough=0.47, marks=RAIL_TICKS, mill=1.0, use=0.6, lint=0.6, fp=0.7, wear=0.75, scr_tone=0.062, nick_k=0.5,
                           fan=True, soot=[((0.0150, 0.1050, -0.0010), 0.013, 0.014), ((0.0145, 0.0800, -0.0085), 0.004, 0.007), ((0.0160, 0.1335, 0.0), 0.005, 0.010),
                                           ((0.0, 0.352, 0.0), 0.004, 0.008)])
    M['anodL'] = G.anodized('G_AnodLower', base=(0.032, 0.031, 0.033), rough=0.50, marks=G.LOWER_MARKS, mill=1.0, fp=0.8, hue_noise=0.4, use=0.6, lint=1.0, wear=0.75, scr_tone=0.066, nick_k=0.5,
                            calm=[((0.0, 0.0700, -0.0560), 0.012, 0.010), ((0.0, 0.0560, -0.0590), 0.008, 0.008)])
    M['anodCover'] = G.anodized('G_AnodCover', base=(0.024, 0.024, 0.028), rough=0.47, wear=0.35, rub=0.3, metal=0.2)
    M['anodOptic'] = G.anodized('G_AnodOptic', base=(0.019, 0.019, 0.021), rough=0.42, wear=0.7, rub=0.6, metal=0.2)
    M['steelP'] = G.phosphate('G_Phosphate', soot=[((0.0, MUZ + 0.002, 0.0), 0.011, 0.007), ((0.0, PORTS, 0.0), 0.0112, 0.0035),
                                                   ((0.0, 0.3880, 0.0158), 0.0060, 0.006)],
                              haze_sph=[((0.0, PORTS, 0.0), 0.011, 0.010), ((0.0, MUZ, 0.0), 0.011, 0.008), ((0.0, 0.3700, 0.0158), 0.009, 0.010)],
                              mstreak=True, port_y=PORTS, band=(0.384, 0.412, 0.4165, 0.4125), mstreak_r=(0.0106, 0.0114), mstreak_n=4, mstreak_ph=0.0, mstreak_bot=False)
    M['steelBlk'] = G.oxide('G_Oxide')
    M['bolt'] = G.bolt('G_Bolt')
    M['stainless'] = G.simple('G_Stainless', (0.50, 0.49, 0.47), 0.32, 1.0, noise=0.1)
    M['grip'] = G.polymer('G_GripFDE', base=FDE, rough=0.60, tex='p10', stip=1.0, stip_scale=700.0, wear=0.8, fp=0.5, scuff=0.9,
                          dustc=FDE_DUST, wear_k=1.25, scuff_lift=0.02)
    M['afg'] = G.polymer('G_AFGFDE', base=FDE, rough=0.60, tex='p10', stip=0.9, stip_scale=700.0, wear=0.9, scuff=1.0, dustc=FDE_DUST, wear_k=1.25, scuff_lift=0.02)
    M['stockpoly'] = G.polymer('G_StockFDE', base=(0.245, 0.178, 0.098), rough=0.56, tex='p12', tex_scale=7.0, stip=0.9, stip_scale=420.0, wear=0.9,
                               gloss_mould=0.4, scuff=0.6, dustc=FDE_DUST, wear_k=1.2, scuff_lift=0.02)
    M['magpoly'] = window(G.polymer('G_MagFDE', base=(0.235, 0.172, 0.098), rough=0.62, tex='p12', tex_scale=10.0, stip=0.7, stip_scale=520.0, wear=1.1,
                                    scuff=1.2, scuff_lift=0.02, pdust_k=0.10, dustc=FDE_DUST, wear_k=1.2,
                                    scuff_sph=[((0.0, 0.1335, -0.0175), 0.026, 0.008), ((0.0, 0.1560, -0.1900), 0.030, 0.012)]))
    M['poly'] = G.polymer('G_Poly', base=(0.018, 0.018, 0.019), rough=0.55, tex='p10', stip=0.0, wear=0.6)
    M['rubber'] = G.rubber('G_Rubber')
    M['glass'] = G.glass('G_Glass', film=300.0)
    M['glassF'] = G.glass('G_GlassFront', film=560.0, tint=(0.90, 0.95, 0.99))
    M['dot'] = G.emissive('G_Dot', strength=18.0)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    M['brass'] = G.simple('G_Brass', (0.70, 0.48, 0.20), 0.22, 1.0, noise=0.12)
    M['copper'] = G.simple('G_Copper', (0.80, 0.42, 0.26), 0.25, 1.0, noise=0.08)
    M['primer'] = G.simple('G_Primer', (0.62, 0.55, 0.42), 0.3, 1.0)
    M['follower'] = G.simple('G_Follower', (0.02, 0.02, 0.02), 0.5)
    return M
