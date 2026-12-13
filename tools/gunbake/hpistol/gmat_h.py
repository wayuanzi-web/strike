"""雷式 heavy pistol materials: brushed/blasted stainless slide (light carbon only on the breech face and at the ejection
port's rear edge), black steel frame, black nitride ported barrel with directional port soot, G10 grip panels."""
import gmat as G


def build_all():
    M = {}
    M['stainless'] = G.anodized('G_Stainless', base=(0.30, 0.30, 0.29), rough=0.38, wear=0.2, rub=0.4, metal=1.0, use=0.5, fp=0.8, scr_tone=0.36, nick_k=0.3,
                                hue_noise=0.25, brush=0.7, soot=[((0.0130, 0.0890, 0.0060), 0.0030, 0.0060), ((0.0, 0.1740, 0.0040), 0.0040, 0.0060)])
    M['anod'] = G.anodized('G_Frame', base=(0.020, 0.020, 0.022), rough=0.44, wear=0.45, rub=0.6, metal=0.4, use=0.5, fp=0.7, scr_tone=0.07, nick_k=0.4,
                           calm=[((0.0, 0.0750, -0.0480), 0.012, 0.010)])
    M['steelP'] = G.phosphate('G_Barrel', base=(0.022, 0.022, 0.023), rough=0.42, metal=0.55,
                              soot=[((0.0, 0.0125, 0.0), 0.0090, 0.004)],
                              mstreak=True, port_y=0.136, band=(0.100, 0.118, 0.200, 0.190), mstreak_r=(0.0086, 0.0094), mstreak_n=3, mstreak_ph=0.0, mstreak_bot=False)
    M['g10'] = G.polymer('G_G10', base=(0.016, 0.018, 0.015), rough=0.64, tex='p12', tex_scale=14.0, stip=0.0, wear=1.0, fp=0.5, scuff=0.5, wear_k=1.8,
                         pdust_k=0.05, dustc=(0.06, 0.06, 0.055))
    M['steelBlk'] = G.oxide('G_Oxide')
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    return M
