"""朱雀 marksman rifle materials: near-black anodised receiver and handguard, deep red-brown moulded stock and lower shell, bright worn stainless barrel, phosphate brake with carbon, worn steel bolt and magazine, black polymer grip / cheek rest."""
import gmat as G
import shellmat as SH
RED = (0.1080, 0.0290, 0.0190)


def build_all():
    M = {}
    M['accent'] = SH.shell('G_Accent', split=False, base=RED, rough=0.55, under=-0.1060, shine=[((0.0, -0.1450, 0.0120), 0.020, 0.050), ((0.0, 0.3400, -0.0260), 0.030, 0.050), ((0.0, -0.0350, -0.0380), 0.010, 0.026)], soot=[((0.0, 0.2280, -0.0100), 0.004, 0.012)])
    M['poly'] = SH.shell('G_BlackPoly', split=False, base=(0.0140, 0.0142, 0.0152), rough=0.56, under=-0.1480, shine=[((0.0, 0.0060, -0.0900), 0.018, 0.030), ((0.0, -0.1450, 0.0370), 0.012, 0.050)])
    M['anod'] = G.anodized('G_AnodUpper', base=(0.0230, 0.0235, 0.0265), rough=0.46, mill=1.0, use=0.6, lint=0.6, fp=0.7, wear=0.80, scr_tone=0.070, nick_k=0.8, soot=[((0.0170, 0.1000, 0.0020), 0.016, 0.020), ((0.0170, 0.0520, 0.0060), 0.006, 0.016)])
    M['anodHG'] = G.anodized('G_AnodHG', base=(0.0205, 0.0205, 0.0225), rough=0.50, mill=0.6, use=0.4, lint=0.5, fp=0.5, wear=0.85, rub=0.9, metal=0.30, soot=[((0.0, 0.5250, 0.0), 0.012, 0.022)])
    M['anodOptic'] = G.anodized('G_AnodOptic', base=(0.0180, 0.0180, 0.0195), rough=0.40, wear=0.65, rub=0.5, metal=0.2)
    M['stainless'] = SH.steel('G_Stainless', (0.40, 0.395, 0.385), (0.23, 0.228, 0.224), [((0.0, 0.7480, 0.0), 0.012, 0.050), ((0.0, 0.1750, 0.0), 0.012, 0.020)], rough=0.36, wear=0.5)
    M['steelP'] = G.phosphate('G_Phosphate', base=(0.046, 0.046, 0.048), rough=0.50, wear=1.0, oil=0.5, metal=0.60, soot=[((0.0, 0.7700, 0.0), 0.012, 0.010), ((0.0, 0.7860, 0.0), 0.012, 0.010), ((0.0, 0.8010, 0.0), 0.012, 0.010)], haze_sph=[((0.0, 0.7850, 0.0), 0.022, 0.022)], band=(0.742, 0.756, 0.800, 0.814))
    M['steelBlk'] = G.oxide('G_Oxide')
    M['boltst'] = SH.steel('G_BoltSteel', (0.48, 0.475, 0.46), (0.19, 0.188, 0.184), [((0.0, 0.1620, 0.0), 0.012, 0.024), ((0.0120, 0.0700, -0.0060), 0.004, 0.012)], rough=0.30)
    M['portst'] = SH.steel('G_PortSteel', (0.120, 0.120, 0.122), (0.040, 0.040, 0.042), [((0.0230, 0.0600, 0.0040), 0.006, 0.012)], rough=0.40, wear=0.8)
    M['magsteel'] = SH.steel('G_MagSteel', (0.105, 0.106, 0.110), (0.045, 0.046, 0.049), [((0.0, 0.1200, -0.0300), 0.004, 0.018)], rough=0.42, wear=0.85)
    M['rubber'] = G.rubber('G_Rubber')
    M['glassF'] = G.glass('G_GlassFront', film=500.0, tint=(0.88, 0.94, 0.99)); M['glass'] = G.glass('G_Glass'); M['smokeglass'] = G.glass('G_ReflexGlass', film=540.0, tint=(0.80, 0.86, 0.90))
    M['dot'] = G.emissive('G_Dot', col=(1.0, 0.16, 0.05), strength=30.0)
    M['brass'] = G.simple('G_Brass', (0.58, 0.40, 0.17), 0.32, 1.0, noise=0.25); M['copper'] = G.simple('G_Copper', (0.60, 0.30, 0.17), 0.34, 1.0, noise=0.15)
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    return M
