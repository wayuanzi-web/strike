"""隼式 pistol materials (gun/gmat.py): black nitride slide, dark grey polymer frame (stippled), oxide controls, barrel
with muzzle soot, black polymer magazine baseplate."""
import gmat as G
FRAME = (0.030, 0.031, 0.034)


def build_all():
    M = {}
    M['slide'] = G.anodized('G_Slide', base=(0.020, 0.020, 0.022), rough=0.42, wear=0.35, rub=0.6, metal=0.40, use=0.5, fp=0.8, scr_tone=0.07, nick_k=0.5,
                            soot=[((0.0, 0.186, 0.0), 0.010, 0.008), ((0.0090, 0.075, 0.010), 0.006, 0.010)])
    M['framepoly'] = G.polymer('G_FramePoly', base=FRAME, rough=0.60, tex='p10', stip=1.0, stip_scale=760.0, wear=0.8, fp=0.7, scuff=0.9,
                               dustc=(0.11, 0.105, 0.095), wear_k=1.9, scuff_lift=0.015)
    M['magpoly'] = G.polymer('G_MagPoly', base=(0.018, 0.018, 0.019), rough=0.55, tex='p12', stip=0.0, wear=1.0, scuff=0.8)
    M['steelP'] = G.phosphate('G_Barrel', base=(0.030, 0.030, 0.030), rough=0.45, metal=0.5, soot=[((0.0, 0.186, 0.0), 0.007, 0.005)])
    M['steelBlk'] = G.oxide('G_Oxide')
    M['bore'] = G.simple('G_Bore', (0.004, 0.004, 0.004), 0.75)
    return M
