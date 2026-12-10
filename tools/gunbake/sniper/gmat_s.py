"""鷲式 sniper materials (gun/gmat.py functions): ranger-green cerakoted aluminium chassis/stock, black nitride action,
barrel and brake (soot round the brake chambers and on the receiver behind the port), black anodised scope / rail /
mount / bipod, black polymer grip / magazine / spacers, rubber pad and bipod feet, coated glass."""
import math, os
import gmat as G

HERE = os.path.dirname(os.path.abspath(__file__))
G.WEAR_R, G.WEAR_L, G.WEAR_B = (f'{HERE}/tex/wear_{k}.png' for k in 'RLB')
G.WY0, G.WY1 = -0.34, 0.88
OD = (0.060, 0.068, 0.040)                                 # ranger green (linear)
RAIL_TICKS = [('bar', 'z', 1, 0.0062 + 0.0100 * k + 0.0050, 0.0, 0.0006, 0.0018, 0.0) for k in range(-3, 58) if k % 4 == 0]
MZ0 = 0.796


def build_all():
    M = {}
    M['odc'] = G.anodized('G_Cerakote', base=OD, rough=0.64, wear=0.55, rub=0.6, metal=0.05, use=0.5, lint=0.8, fp=0.5,
                          scr_tone=0.16, nick_k=0.6, hue_noise=0.3, calm=[((0.0, 0.0700, -0.0560), 0.012, 0.010)])
    M['anod'] = G.anodized('G_AnodBlack', base=(0.022, 0.022, 0.025), rough=0.46, marks=RAIL_TICKS, wear=0.7, use=0.4, scr_tone=0.06, nick_k=0.4)
    M['anodOptic'] = G.anodized('G_AnodScope', base=(0.017, 0.017, 0.019), rough=0.40, wear=0.55, rub=0.5, metal=0.2)
    M['nitride'] = G.phosphate('G_Nitride', base=(0.022, 0.022, 0.023), rough=0.42, wear=0.6, oil=0.5, metal=0.55,
                               soot=[((0.0, MZ0 + 0.025, 0.0), 0.0150, 0.006), ((0.0, MZ0 + 0.0465, 0.0), 0.0150, 0.006), ((0.0, MZ0 + 0.065, 0.0), 0.0150, 0.005),
                                     ((0.0, 0.878, 0.0), 0.012, 0.006), ((0.0180, 0.100, 0.006), 0.006, 0.010)],
                               haze_sph=[((0.0, 0.790, 0.0), 0.014, 0.012), ((0.0, 0.860, 0.0), 0.016, 0.010)], band=(0.700, 0.790, 0.800, 0.796))
    M['steelP'] = G.phosphate('G_Phosphate')
    M['steelBlk'] = G.oxide('G_Oxide')
    M['bolt'] = G.bolt('G_Bolt')
    M['grip'] = G.polymer('G_GripPoly', base=(0.017, 0.017, 0.018), rough=0.60, tex='p10', stip=1.0, stip_scale=700.0, wear=0.8, fp=0.5, scuff=0.8)
    M['poly'] = G.polymer('G_Poly', base=(0.018, 0.018, 0.019), rough=0.55, tex='p10', stip=0.8, stip_scale=600.0, wear=0.6)
    M['magpoly'] = G.polymer('G_MagPoly', base=(0.020, 0.020, 0.021), rough=0.60, tex='p12', tex_scale=10.0, stip=0.7, stip_scale=520.0, wear=1.0, scuff=1.0,
                             scuff_lift=0.03, pdust_k=0.10, dustc=(0.075, 0.070, 0.062))
    M['rubber'] = G.rubber('G_Rubber')
    M['glass'] = G.glass('G_Glass', film=320.0)
    M['glassF'] = G.glass('G_GlassFront', film=540.0, tint=(0.88, 0.95, 0.92))
    M['dot'] = G.emissive('G_Dot', strength=10.0)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    M['brass'] = G.simple('G_Brass', (0.70, 0.48, 0.20), 0.22, 1.0, noise=0.12)
    M['copper'] = G.simple('G_Copper', (0.80, 0.42, 0.26), 0.25, 1.0, noise=0.08)
    M['primer'] = G.simple('G_Primer', (0.62, 0.55, 0.42), 0.3, 1.0)
    M['follower'] = G.simple('G_Follower', (0.02, 0.02, 0.02), 0.5)
    return M
