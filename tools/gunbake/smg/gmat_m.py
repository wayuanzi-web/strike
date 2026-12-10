"""蜂式 SMG materials (gun/gmat.py functions): black anodised upper / stock frame / sight, grey-green polymer lower and
grip, black polymer magazine, nitride/phosphate barrel and muzzle device with port soot, steel tubes, rubber pad."""
import math, os
import gmat as G

HERE = os.path.dirname(os.path.abspath(__file__))
G.WEAR_R, G.WEAR_L, G.WEAR_B = (f'{HERE}/tex/wear_{k}.png' for k in 'RLB')
G.WY0, G.WY1 = -0.22, 0.38
GG = (0.058, 0.066, 0.054)           # grey-green polymer (linear)
TICKS = [('bar', 'z', 1, 0.0062 + 0.0100 * k + 0.0050, 0.0, 0.0006, 0.0018, 0.0) for k in range(0, 29) if k % 2 == 0]


def build_all():
    M = {}
    M['anod'] = G.anodized('G_AnodUpper', base=(0.024, 0.024, 0.028), rough=0.47, marks=TICKS, mill=1.0, use=0.6, lint=0.6, fp=0.7, wear=0.75, scr_tone=0.062, nick_k=0.5, fan_y=0.0730,
                           fan=True, soot=[((0.0150, 0.0920, 0.0010), 0.012, 0.012), ((0.0145, 0.0740, -0.0060), 0.004, 0.006), ((0.0, 0.300, 0.0), 0.004, 0.008)])
    M['anodOptic'] = G.anodized('G_AnodOptic', base=(0.019, 0.019, 0.021), rough=0.42, wear=0.6, rub=0.5, metal=0.2)
    M['lowerpoly'] = G.polymer('G_LowerGG', base=GG, rough=0.58, tex='p10', stip=0.9, stip_scale=650.0, wear=0.8, fp=0.6, scuff=0.8,
                               dustc=(0.15, 0.15, 0.12), wear_k=1.5, scuff_lift=0.015)
    M['steelP'] = G.phosphate('G_Phosphate', soot=[((0.0, 0.360, 0.0), 0.011, 0.006), ((0.0, 0.3495, 0.0), 0.0112, 0.0035)],
                              haze_sph=[((0.0, 0.3495, 0.0), 0.011, 0.008)], mstreak=True, port_y=0.3495, band=(0.300, 0.330, 0.334, 0.331),
                              mstreak_r=(0.0102, 0.0110), mstreak_n=3, mstreak_ph=math.radians(60), mstreak_bot=False)
    M['steelBlk'] = G.oxide('G_Oxide')
    M['bolt'] = G.bolt('G_Bolt')
    M['magpoly'] = G.polymer('G_MagPoly', base=(0.019, 0.019, 0.020), rough=0.60, tex='p12', tex_scale=10.0, stip=0.7, stip_scale=520.0, wear=1.0, scuff=1.0,
                             scuff_lift=0.03, pdust_k=0.10, dustc=(0.075, 0.070, 0.062))
    M['poly'] = G.polymer('G_Poly', base=(0.018, 0.018, 0.019), rough=0.55, tex='p10', stip=0.0, wear=0.6)
    M['rubber'] = G.rubber('G_Rubber')
    M['glassF'] = G.glass('G_GlassFront', film=520.0, tint=(0.90, 0.95, 0.99))
    M['glass'] = M['glassF']
    M['dot'] = G.emissive('G_Dot', strength=30.0)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    M['brass'] = G.simple('G_Brass', (0.70, 0.48, 0.20), 0.22, 1.0, noise=0.12)
    M['copper'] = G.simple('G_Copper', (0.80, 0.42, 0.26), 0.25, 1.0, noise=0.08)
    return M
