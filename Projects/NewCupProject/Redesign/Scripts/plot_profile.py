"""Dimensioned half-profile drawing from Work/cup_v3_report.json (system python)."""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open(sys.argv[1]))
pts = d["profile"]
fig, ax = plt.subplots(figsize=(8, 11))
xs = [p[0] for p in pts] + [pts[0][0]]
zs = [p[1] for p in pts] + [pts[0][1]]
ax.fill(xs, zs, color="#cfd6dd", ec="#2b3440", lw=1.2)
ax.axvline(0, color="#888", ls="-.", lw=0.8)


def dim(x1, y1, x2, y2, txt, off=(0, 0)):
    ax.annotate("", (x1, y1), (x2, y2), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], txt, fontsize=9,
            ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1))


def note(xy, xytext, txt):
    ax.annotate(txt, xy, xytext, fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))


dim(0, -6, 41, -6, "R41.0 (Ø82.0)")
dim(0, -11, 39, -11, "R39.0 (Ø78.0 at bed)")
dim(48, 0, 48, 124.5, "124.5", (3, 0))
dim(0, 129, 33.75, 129, "R33.75 (Ø67.5 cavity)")
dim(0, 134, 39, 134, "R39.0 (Ø78.0 rebate)")
dim(22, 22.5, 22, 124.5, "102.0 cavity depth", (-6, 10))
dim(10, 0, 10, 22.5, "base 22.5", (5, 0))
dim(44, 118.5, 44, 124.5, "6.0", (2.5, 0))
note((40.0, 118.6), (43, 112), "cap rebate 2.0 in × 6.0 tall\nR0.8 rounds")
note((33.9, 124.2), (14, 116), "R1.0 rim edge")
note((40.6, 101.0), (43, 95), "colour V-groove 1.2 × 0.6\n@ z 101.0, R0.3 rounds")
note((40.6, 1.5), (43, 10), "foot: R4.0 round to 45°,\n45° chamfer → Ø78.0")
note((33.2, 23.0), (14, 30), "R1.0 floor fillet")
note((33.6, 109.5), (6, 104), "detents ×4 @45/135/225/315\n0.4 proud, z 105.5–113.5")
ax.plot([33.35], [109.5], "o", ms=3, color="#c33")
ax.set_aspect("equal")
ax.set_xlim(-3, 62)
ax.set_ylim(-15, 139)
ax.set_title("Cup_v3 body — half profile (mm)")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=130)
