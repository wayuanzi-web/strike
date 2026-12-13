"""雷式 heavy pistol materials: satin stainless slide, black steel frame, black nitride ported barrel with port soot,
G10 grip panels (dark grey-green laminate, matte), oxide controls."""
import gmat as G


def build_all():
    M = {}
    M['stainless'] = G.anodized('G_Stainless', base=(0.42, 0.42, 0.41), rough=0.30, wear=0.25, rub=0.5, metal=1.0, use=0.6, fp=0.8, scr_tone=0.55, nick_k=0.3,
                                soot=[((0.0, 0.175, 0.006), 0.010, 0.010), ((0.0100, 0.070, 0.012), 0.006, 0.010)])
    M['anod'] = G.anodized('G_Frame', base=(0.020, 0.020, 0.022), rough=0.44, wear=0.45, rub=0.6, metal=0.4, use=0.5, fp=0.7, scr_tone=0.07, nick_k=0.4,
                           calm=[((0.0, 0.0750, -0.0480), 0.012, 0.010)])
    M['steelP'] = G.phosphate('G_Barrel', base=(0.022, 0.022, 0.023), rough=0.42, metal=0.55,
                              soot=[((0.0, 0.125, 0.009), 0.006, 0.006), ((0.0, 0.141, 0.009), 0.006, 0.006), ((0.0, 0.157, 0.009), 0.006, 0.006), ((0.0, 0.200, 0.0), 0.009, 0.006)])
    M['g10'] = G.polymer('G_G10', base=(0.016, 0.018, 0.015), rough=0.64, tex='p12', tex_scale=14.0, stip=0.0, wear=1.0, fp=0.5, scuff=0.5, wear_k=1.8, pdust_k=0.05, dustc=(0.06, 0.06, 0.055))
    M['steelBlk'] = G.oxide('G_Oxide')
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    return M
