"""犀式 shotgun materials: parkerised steel, dark olive-brown polymer, red/green shell hulls, brass heads."""
import gmat as G
POLY = (0.030, 0.026, 0.017)


def build_all():
    M = {}
    M['park'] = G.phosphate('G_Park', base=(0.034, 0.035, 0.033), rough=0.70, wear=0.55, oil=0.18, metal=0.30,
                            soot=[((0.0, 0.650, 0.0), 0.011, 0.010), ((0.0130, 0.094, 0.004), 0.008, 0.012)])
    M['anod'] = G.anodized('G_Saddle', base=(0.022, 0.022, 0.024), rough=0.48, wear=0.6, rub=0.6, metal=0.25)
    M['poly'] = G.polymer('G_Poly', base=POLY, rough=0.60, tex='p10', stip=0.55, stip_scale=900.0, wear=0.8, fp=0.6, scuff=0.8,
                          dustc=(0.11, 0.10, 0.08), wear_k=1.8, scuff_lift=0.015)
    M['rubber'] = G.rubber('G_Rubber')
    M['bolt'] = G.bolt('G_Bolt')
    M['steelBlk'] = G.oxide('G_Oxide')
    M['steelP'] = M['park']
    M['hull'] = G.polymer('G_Hull', base=(0.150, 0.024, 0.020), rough=0.46, tex='p12', tex_scale=14.0, stip=0.0, wear=0.5, scuff=0.6, pdust_k=0.10, dustc=(0.12, 0.09, 0.08))
    M['hullG'] = G.polymer('G_HullG', base=(0.017, 0.056, 0.026), rough=0.46, tex='p12', tex_scale=14.0, stip=0.0, wear=0.5, scuff=0.6, pdust_k=0.10, dustc=(0.10, 0.10, 0.08))
    M['brass'] = G.simple('G_Brass', (0.56, 0.39, 0.17), 0.34, 1.0, noise=0.28)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    return M
