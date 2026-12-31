"""Casing v2 - own design, drawn from simple shapes (no geometry from casing_template*.stl or any older casing).
Run: python -I casing_v2.py --style A|B|C --out <folder>      (needs numpy + shapely; calls Blender headless)
Local frame: top plate (glue side) +Z at TOP_Z, open end -Y, centred on X/Y. Prints top plate DOWN.
"""
import argparse, glob, json, math, os, subprocess, sys
import numpy as np
from shapely.geometry import Polygon, LineString, box

# ==================== DIMENSIONS (mm) ====================
# outside
OUT_W, OUT_L, TOP_Z, BACK_Z = 46.0, 51.0, 13.0, -13.0
TOP_CHAMFER = 0.6          # glue-face edge (elephant foot)
MOUTH_CORNER = 0.4         # tiny corner cut at the open end (keeps the arm tips >= 1.6 thick)
# cavity = same size as v1 (measured numbers, clearance already included)
CAV_W, CAV_D, CAV_ZC = 42.0, 24.6, -0.96
CAV_TOP_FLAT = 11.0        # flat width on the ceiling
CAV_SIDE_FLAT = 8.0        # flat height on the sides
CAV_CORNER_N = 1.68        # corner fullness (2 = ellipse, lower = flatter corner); sets the 5.2 plate at x +-17
CAV_END_Y = 23.5           # inner face of the end wall
TAPER_Y, TAPER_R = 2.0, 56.0   # bottle sides curve in from here, with this radius
END_ROUND = 5.6            # inner round at the closed end
# mouth / fit  <-- TUNE HERE
MOUTH_W, MOUTH_D = 40.4, 23.2  # mouth = plain ellipse, same size as v1 (user 2026-12-25: keep the mouth). Bigger = easier to pull out
MOUTH_STEP_Y = -18.3       # full cavity ends here ...
MOUTH_RAMP = 4.2           # ... and eases to the lip over this length ("R2" smooth step: starts 2 mm earlier than a plain 2.2 step)
# finger scoops (built in: use --scoop 0 in the holder tool)
SCOOP, SCOOP_R, SCOOP_Y0, SCOOP_END_R = 2.0, 7.0, -19.0, 1.5
ARM_X = 17.5               # back opening half width at the arms
# thumb hole
THUMB_Z, THUMB_CHAMFER = -0.4, 0.8
OPEN_END_Y = 22.2          # closed-end edge of the back opening
STYLES = {                 # corner, back edge size + type, waist (dip of the back edge) depth, opening half width in the waist
    "A": dict(name="Soft",  corner=("round", 9.0),   edge=(2.5, "round"),   dip=0.0, waist=17.5),
    "B": dict(name="Facet", corner=("chamfer", 8.0), edge=(2.0, "chamfer"), dip=2.5, waist=18.3),
    "C": dict(name="Wave",  corner=("round", 12.0),  edge=(1.5, "round"),   dip=3.5, waist=19.4),
}
DIP_Y0, DIP_Y1 = -18.0, 12.0
# =========================================================

ap = argparse.ArgumentParser(); ap.add_argument("--style", default="C", choices=list(STYLES)); ap.add_argument("--out", required=True)
a = ap.parse_args()
ST = STYLES[a.style]

def dip(y):                                   # 0..1 along the back edge
    if not DIP_Y0 < y < DIP_Y1: return 0.0
    t = (y - DIP_Y0) / (DIP_Y1 - DIP_Y0)
    return min(1.0, 4 * min(t, 1 - t)) if a.style == "B" else 0.5 - 0.5 * math.cos(2 * math.pi * t)
def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

# ---------- generic star loft: polygons -> rings with shared angles -> closed mesh ----------
def star_loft(sections, place, centre=(0.0, 0.0), n=240):
    """sections = [(polygon, position)], place(u, v, pos) -> xyz. Every polygon must be star-shaped round `centre`."""
    c = np.array(centre); ang = set(np.round(np.linspace(-math.pi, math.pi, n, endpoint=False), 6))
    for g, _ in sections[:1]:
        for p in np.array(g.exterior.coords)[:-1]: ang.add(round(math.atan2(*(p - c)[::-1]), 6))
    ang = sorted(ang); ang = [t for i, t in enumerate(ang) if i == 0 or t - ang[i - 1] > 2e-4]
    V, F = [], []; m = len(ang)
    for g, pos in sections:
        for t in ang:
            r = LineString([c, c + 200 * np.array([math.cos(t), math.sin(t)])]).intersection(g.exterior)
            q = max(((p.x, p.y) for p in getattr(r, "geoms", [r]) if p.geom_type == "Point"), key=lambda p: math.hypot(p[0] - c[0], p[1] - c[1]))
            V.append(place(q[0], q[1], pos))
    for k in range(len(sections) - 1):
        for i in range(m):
            j = (i + 1) % m; p, q, r, s = k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i; F += [[p, q, r], [p, r, s]]
    for k in (0, len(sections) - 1):
        V.append(place(c[0], c[1], sections[k][1])); o = len(V) - 1
        F += [[o, k * m + (i + 1) % m, k * m + i] if k == 0 else [o, k * m + i, k * m + (i + 1) % m] for i in range(m)]
    return dict(v=[list(map(float, p)) for p in V], f=F)

# ---------- outer body ----------
def body():
    hw, hl = OUT_W / 2, OUT_L / 2; kind, r = ST["corner"]; m = MOUTH_CORNER
    pts = [(hw - m, -hl), (hw, -hl + m)]
    if kind == "round": pts += [(hw - r + r * math.cos(t), hl - r + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 25)]
    else: pts += [(hw, hl - r), (hw - r, hl)]
    C = np.array(pts); ext = np.vstack([C[0] * [-1, 1], C, C[-1] * [-1, 1]]); d = np.diff(ext, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    nr = np.c_[d[:, 1], -d[:, 0]]; cm = (nr[:-1] + nr[1:]) / (1 + (nr[:-1] * nr[1:]).sum(1))[:, None]   # outward mitre at the real corners
    P, mit = [C[0]], [cm[0]]                     # subdivide edges, mitre interpolated along each edge (no folds)
    for q, p, mq, mp in zip(C, C[1:], cm, cm[1:]):
        k = max(1, int(math.ceil(np.linalg.norm(p - q) / 0.75)))
        for i in range(1, k + 1): P.append(q + (p - q) * i / k); mit.append(mq + (mp - mq) * i / k)
    P, mit = np.array(P), np.array(mit); n = len(P)
    E, et = ST["edge"]; e = np.array([0.4 + (E - 0.4) * smooth((y + 20) / 8) for y in P[:, 1]])           # back edge treatment fades out at the arms
    zb = np.array([BACK_Z + ST["dip"] * dip(y) for y in P[:, 1]])
    lev = [(np.full(n, TOP_CHAMFER), np.full(n, TOP_Z)), (np.zeros(n), np.full(n, TOP_Z - TOP_CHAMFER)), (np.zeros(n), np.zeros(n))]
    for s in (np.linspace(0, 1, 9) if et == "round" else (0, 1)):
        phi = s * math.pi / 2
        lev.append((e * (1 - math.cos(phi)), zb + e * (1 - math.sin(phi))) if et == "round" else (e * s, zb + e * (1 - s)))
    V, F = [], []
    for ins, z in lev:
        Q = P - mit * ins[:, None]; V += [(x, y, h) for (x, y), h in zip(Q, z)] + [(-x, y, h) for (x, y), h in zip(Q, z)]
    R = lambda k, i: k * 2 * n + i
    L = lambda k, i: k * 2 * n + n + i
    for k in range(len(lev) - 1):
        for i in range(n - 1):
            F += [[R(k, i), R(k + 1, i), R(k + 1, i + 1)], [R(k, i), R(k + 1, i + 1), R(k, i + 1)],
                  [L(k, i), L(k + 1, i + 1), L(k + 1, i)], [L(k, i), L(k, i + 1), L(k + 1, i + 1)]]
        for i, w in ((0, 1), (n - 1, 0)):
            q = [L(k, i), L(k + 1, i), R(k + 1, i), R(k, i)]; q = q if w else q[::-1]; F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    k = len(lev) - 1
    for i in range(n - 1):
        F += [[R(0, i), R(0, i + 1), L(0, i + 1)], [R(0, i), L(0, i + 1), L(0, i)],
              [R(k, i), L(k, i + 1), R(k, i + 1)], [R(k, i), L(k, i), L(k, i + 1)]]
    return dict(v=[list(map(float, p)) for p in V], f=F)

# ---------- cavity ----------
def cav_section():
    tf, sf = CAV_TOP_FLAT / 2, CAV_SIDE_FLAT / 2; aw, bh = CAV_W / 2 - tf, CAV_D / 2 - sf; q = []
    for t in np.linspace(0, math.pi / 2, 41): q.append((tf + aw * math.cos(t) ** (2 / CAV_CORNER_N), sf + bh * math.sin(t) ** (2 / CAV_CORNER_N)))
    return Polygon(q + [(-x, z) for x, z in q[::-1]] + [(-x, -z) for x, z in q] + [(x, -z) for x, z in q[::-1]])
def ray_r(g, t):
    r = LineString([(0, 0), (200 * math.cos(t), 200 * math.sin(t))]).intersection(g.exterior); return math.hypot(r.x, r.y)
def mouth_blend(base, k):
    """k 0 = full cavity section, 1 = mouth ellipse; straight blend of the two radii at every angle."""
    if k <= 0: return base
    A, B = MOUTH_W / 2, MOUTH_D / 2; P = []
    for t in np.linspace(0, 2 * math.pi, 720, endpoint=False) + 1e-4:
        e = 1 / math.hypot(math.cos(t) / A, math.sin(t) / B); q = ray_r(base, t) * (1 - k) + e * k; P.append((q * math.cos(t), q * math.sin(t)))
    return Polygon(P)
def cavity(inset=0.0, mouth=True):
    """inset > 0 = bottle stand-in body. Sections (x, z) along Y."""
    base = cav_section(); S = []
    ys = [-32.0] + list(np.linspace(MOUTH_STEP_Y - MOUTH_RAMP, MOUTH_STEP_Y, 17)) + [-14, -10, -6, -2, 2, 5, 8, 11, 14, 15, 16, 17] \
        + [CAV_END_Y - END_ROUND * (1 - math.sin(t)) for t in np.linspace(0, math.pi / 2, 15)]
    # stations >= 3 mm apart for |y| < 14: bisc.py drops facets that fit inside a pin hole (r1.35), cavity facets must not
    if not mouth: ys = [y for y in ys if y >= MOUTH_STEP_Y - 1e-9]
    for y in ys:
        g = base
        if y > TAPER_Y:
            w = CAV_W / 2 - (TAPER_R - math.sqrt(TAPER_R ** 2 - (y - TAPER_Y) ** 2)); g = g.intersection(box(-w, -50, w, 50))
            r = min(3.0, 1.5 * (CAV_W / 2 - w)); g = g.buffer(-r, 24).buffer(r, 24) if r > 0.05 else g
        k = y - (CAV_END_Y - END_ROUND); d = END_ROUND - math.sqrt(max(0, END_ROUND ** 2 - k * k)) if k > 0 else 0.0
        if mouth:
            t = min(1, max(0, (MOUTH_STEP_Y - y) / MOUTH_RAMP)); g = mouth_blend(g, 0.5 - 0.5 * math.cos(math.pi * t))
        S.append((g.buffer(-(d + inset), 24), y - (inset if y > 0 else 0)))
    return star_loft(S, lambda x, z, y: (x, y, z + CAV_ZC))

# ---------- back opening (x, y), cut straight through the back ----------
def opening():
    w, e = ARM_X, OPEN_END_Y
    if a.style == "A": g = box(-w, -40, w, e).buffer(-10, 32).buffer(10, 32).union(box(-w, -40, w, 0))
    else:
        r = [(w, -40)]; cap = lambda y: max(0.0, 1 - max(0.0, (y - 8) / (e - 8)) ** 4) ** 0.4
        ys = np.arange(DIP_Y0, DIP_Y1 + 1e-6, 0.5) if a.style == "B" else np.r_[np.arange(DIP_Y0, 8, 0.5), 8 + (e - 8) * np.sin(np.linspace(0, math.pi / 2 - 0.01, 48))]
        for y in ys: r.append(((w + (ST["waist"] - w) * dip(y)) * (cap(y) if a.style == "C" else 1), y))
        if a.style == "B": r += [(w, 14.0), (11.5, e)]
        g = Polygon(r + [(-x, y) for x, y in r[::-1]]).buffer(0)
    return star_loft([(g, -30.0), (g, CAV_ZC - 4.0)], lambda x, y, z: (x, y, z))

# ---------- thumb hole (x, z): every shape closes toward -Z (print up) at 45-60 deg, so only a short bridge ----------
def thumb_poly():
    if a.style == "A": p = [(8.5 * math.cos(t), 8.5 * math.sin(t)) for t in np.linspace(0, math.pi, 41)] + [(-8.5, -4), (-3, -9.5), (3, -9.5), (8.5, -4)]
    elif a.style == "B": p = [(9.5, 0), (4.75, 8.2), (-4.75, 8.2), (-9.5, 0), (-4.75, -8.2), (4.75, -8.2)]
    else: p = [(8 * math.cos(t), 0.8 + 8 * math.sin(t)) for t in np.linspace(-math.pi / 4, 5 * math.pi / 4, 61)] + [(-1.5, -9.0), (1.5, -9.0)]
    return Polygon(p)
def thumb():
    g = thumb_poly(); h = OUT_L / 2; js = 2 if a.style == "B" else 1; c = THUMB_CHAMFER
    return star_loft([(g, 17.0), (g, h - c), (g.buffer(c + 1.0, 24, join_style=js), h + 1.0)], lambda x, z, y: (x, y, z + THUMB_Z))

# ---------- finger scoop: r7 groove along the inner back edge of an arm, flared 1.5 round end ----------
def scoop(s):
    cx, end, seg = ARM_X + SCOOP - SCOOP_R, -OUT_L / 2, 96; R, er = SCOOP_R, SCOOP_END_R
    prof = [(SCOOP_Y0 + R * math.cos(t), R * math.sin(t)) for t in np.linspace(0.05, math.pi / 2, 20)]
    prof += [(end + er - er * math.sin(t), R + er - er * math.cos(t)) for t in np.linspace(0, math.pi / 2, 13)[1:]] + [(end - 5, R + er)]
    V = [(s * cx, SCOOP_Y0 + R, BACK_Z)]; F = []
    for y, r in prof: V += [(s * cx + r * math.cos(2 * math.pi * j / seg), y, BACK_Z + r * math.sin(2 * math.pi * j / seg)) for j in range(seg)]
    V.append((s * cx, end - 5, BACK_Z)); I = lambda k, j: 1 + k * seg + j % seg
    for j in range(seg):
        F += [[0, I(0, j), I(0, j + 1)], [len(V) - 1, I(len(prof) - 1, j + 1), I(len(prof) - 1, j)]]
        for k in range(len(prof) - 1): F += [[I(k, j), I(k + 1, j), I(k + 1, j + 1)], [I(k, j), I(k + 1, j + 1), I(k, j + 1)]]
    return dict(v=[list(map(float, p)) for p in V], f=F)

os.makedirs(a.out, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__))
job = dict(style=a.style, style_name=ST["name"], out=os.path.abspath(a.out), body=body(),
           cutters=dict(cavity=cavity(), opening=opening(), thumb=thumb(), scoopL=scoop(-1), scoopR=scoop(1)),
           bottle=cavity(0.0, mouth=False), bottle03=cavity(0.3, mouth=False), top_z=TOP_Z, bbox=[OUT_W, OUT_L, TOP_Z - BACK_Z],
           thumb_center=[0.0, CAV_END_Y + 1.0, THUMB_Z])
jp = os.path.join(a.out, f"casing_v2_{a.style}_job.json"); json.dump(job, open(jp, "w"))
bl = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"))[-1]
r = subprocess.run([bl, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(HERE, "casing_v2_blender.py"), "--", jp], capture_output=True, text=True)
print("\n".join(l for l in r.stdout.splitlines() if l.startswith("@@") or "Error" in l)); os.remove(jp)
if r.returncode: sys.exit(r.stdout[-2500:] + r.stderr[-2500:])
