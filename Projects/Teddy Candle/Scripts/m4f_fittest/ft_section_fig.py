import json, os, sys, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
W = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
D = json.load(open(os.path.join(W, 'ft_sections.json')))
LAB = {'L000': 'L +0.00 mm', 'L005': 'L +0.05 mm', 'L010': 'L +0.10 mm'}
for plane in ('sagittal', 'transverse'):
    d = D[plane]
    fig = plt.figure(figsize=(18, 11), dpi=110)
    axm = fig.add_axes([0.03, 0.30, 0.40, 0.65])
    for lp in d['FT_Coupon_L000']: axm.add_patch(Polygon(lp, closed=True, fc=(0.74, 0.74, 0.76), ec='k', lw=0.6))
    for lp in d['FT_Tail']: axm.add_patch(Polygon(lp, closed=True, fc=(0.80, 0.62, 0.42), ec='#5a2d0c', lw=0.8))
    for lp in d['TeddyOrig_Ref']:
        a = np.array(lp); axm.plot(a[:, 0], a[:, 1], color='#00a000', lw=0.6, ls='--')
    axm.set_xlim(-14, 14); axm.set_ylim(-9, 13); axm.set_aspect('equal'); axm.grid(alpha=0.25)
    axm.set_title(f'{plane} section of the ACTUAL fit-test meshes (L +0.00 shown)\ngreen dashed = original teddy surface; tan = tail; grey = body coupon')
    axm.set_xlabel('mm across tail'); axm.set_ylabel('mm along insertion axis')
    T = np.vstack([np.array(lp) for lp in d['FT_Tail']])
    # seam zooms, both sides, 3 variants
    for row, side in enumerate((1, -1)):
        cand = T[(np.sign(T[:, 0]) == side) & (np.abs(T[:, 1]) < 1.5)]
        S = cand[np.argmax(np.abs(cand[:, 0]))] if len(cand) else np.array([side * 6, 0])
        for col, v in enumerate(('L000', 'L005', 'L010')):
            ax = fig.add_axes([0.46 + col * 0.18, 0.55 - row * 0.45, 0.16, 0.38])
            for lp in d[f'FT_Coupon_{v}']: ax.add_patch(Polygon(lp, closed=True, fc=(0.74, 0.74, 0.76), ec='#0050b0', lw=1.2))
            for lp in d['FT_Tail']: ax.add_patch(Polygon(lp, closed=True, fc=(0.80, 0.62, 0.42, 0.85), ec='#5a2d0c', lw=1.2))
            for lp in d['TeddyOrig_Ref']:
                a = np.array(lp); ax.plot(a[:, 0], a[:, 1], color='#00a000', lw=0.8, ls='--')
            ax.set_xlim(S[0] - 1.8 * side if side < 0 else S[0] - 1.8, S[0] + 1.0 if side > 0 else S[0] + 1.8)
            ax.set_xlim(*sorted([S[0] - 2.2 * side, S[0] + 0.9 * side]))
            ax.set_ylim(S[1] - 2.4, S[1] + 0.9); ax.set_aspect('equal'); ax.grid(alpha=0.3)
            ax.set_title(f'{LAB[v]} — seam {"right" if side > 0 else "left"} side', fontsize=10)
    fig.text(0.46, 0.06, 'blue = body coupon surface · brown = tail surface · green dashed = original exterior.\n'
             'Land (first 0.5 mm from seam) offset = variant value; cone 0.10, wall 0.15, floor 0.30 mm on every variant.\n'
             'Sign: + = socket larger than plug (gap). Tail is identical for all variants.', fontsize=10)
    fig.savefig(os.path.join(OUT, f'10_section_{plane}_actual_meshes.png')); plt.close(fig)
print('ok')
