# Diagram: what to measure on CornerCoupon_v1 (front view, top-right corner). Gap exaggerated.
import sys, math
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

out = sys.argv[1]
A, B = 175.5, 126.2          # light half W/H
RL, RC = 58.0, 68.0          # light R (illustrative), coupon R
G = 7.0                      # exaggerated gap (coupon shifted up)

def outline(off, R, dy=0.0, n=60):
    """top-right corner path, outline offset 'off' outward, from left end of top to bottom of side."""
    cx, cy = A - R, B - R
    r = R + off
    pts = [(A - 175, B + off)]
    for k in range(n + 1):
        t = math.pi / 2 * k / n
        pts.append((cx + r * math.sin(t), cy + r * math.cos(t)))
    pts.append((A + off, B - 125))
    return np.array(pts) + [0, dy]

def band(o_in, o_out, R, dy=0.0):
    a = outline(o_out, R, dy); b = outline(o_in, R, dy)[::-1]
    return np.vstack([a, b])

fig, ax = plt.subplots(figsize=(10, 7.5), dpi=150)
ax.set_facecolor('#3a7bd5')
# light: housing+bezel (black) and diffuser (white)
lt = outline(0, RL); body = np.vstack([lt, [(A - 175, B - 125)]])
ax.add_patch(Polygon(body, closed=True, fc='#151515', ec='none'))
dif = outline(-15.9, RL); ax.add_patch(Polygon(np.vstack([dif, [(A - 175, B - 125)]]), closed=True, fc='#f2f2f2', ec='none'))
# coupon: side leg flush (inner at x=A), shifted up by G
cp = band(-15.9, 2.5, RC, G)
cp[:, 1] = np.minimum(cp[:, 1], 1e9)
ax.add_patch(Polygon(cp, closed=True, fc='#c8c8c8', ec='#707070', lw=1.2, alpha=0.93))
# light outline (dashed) shown through coupon
ax.plot(lt[:, 0], lt[:, 1], '--', color='orange', lw=2, label='light top edge (under coupon)')

# gap arrow at end of top leg
x = A - 172
yb = B - 15.9                 # diffuser top edge
ax.annotate('', xy=(x + 10, yb), xytext=(x + 10, yb + G), arrowprops=dict(arrowstyle='<->', color='red', lw=2.5))
ax.annotate('', xy=(x + 10, yb + G / 2), xytext=(x + 40, yb - 25), arrowprops=dict(arrowstyle='->', color='red', lw=2))
ax.text(x + 42, yb - 30, 'MEASURE THIS (mm): black bezel strip\nshowing between coupon plate and diffuser,\nat the END of the top leg',
        color='white', fontsize=12, fontweight='bold', va='top',
        bbox=dict(fc='#b00000', ec='none', pad=6))
# side flush note
ax.annotate('1st: press side leg TIGHT against\nlight side (no black strip here)', xy=(A + 1, B - 105), xytext=(A - 105, B - 110),
            color='white', fontsize=12, fontweight='bold',
            arrowprops=dict(arrowstyle='->', color='white', lw=2),
            bbox=dict(fc='#1a7f37', ec='none', pad=6))
ax.text(A - 160, B - 110, 'diffuser', color='#555', fontsize=11)
ax.text(A - 120, B - 2 + G, 'coupon', color='#333', fontsize=11, fontweight='bold')
ax.set_title('CornerCoupon_v1 — front view, top-right corner (gap exaggerated)\nNew R = 68 − gap', fontsize=13)
ax.set_xlim(A - 185, A + 25); ax.set_ylim(B - 130, B + 30)
ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
ax.legend(loc='lower left', fontsize=10)
plt.tight_layout(); plt.savefig(out)
print('saved', out)
