# Gold band: separate part glued over base band (BaseBand) outer face (run inside Blender).
# Inner face hugs base outer face (CLR gap), lip caps base top edge, wall continues up to ZTOP.
# Outer face, bottom -> top: bottom rail, bead row (large + tiny), middle rail,
# frieze w/ center ornament (Images/CrownCenter_v3.svg) + acanthus running scroll, quarter-round top rail. Leaves glue on later.
# Stops short of pin loops. Print upside down (flat top on bed). Exports STL/gold_band.stl.
import bpy, bmesh, math
from mathutils import Vector

exec(open(r"G:\Blender\blender-mcp\Projects\Crown\Scripts\crown_lib.py", encoding="utf-8").read())
N_SEG = 480
LIP_IN = 0.4                     # lip stops short of base inner face (scalp side)
RAIL_R = 1.1                     # half-round rail radius
RAIL_Z = (1.6, 9.0)              # bottom / middle rail center z
BEAD_Z = 5.3
BEAD_R = (2.1, 0.8)              # large / tiny
BEAD_GAP = 0.4
BEAD_FLAT = 0.85                 # radial squash -> lower dome, less overhang
# frieze scroll (u = arc mm along outer face from front center, v = z; ornament coords y = v - VM)
FZ0, FZ1 = RAIL_Z[1] + RAIL_R, ZTOP - 2 * TOP_R
VM = (FZ0 + FZ1) / 2
P = 24.0                         # acanthus scroll repeat (big curl to big curl)
CURL_Y, CURL_R = -0.4, 3.0       # big curl eye height (y), outer radius
CENTER_STYLE = "ref"             # "ref": tapered-rod motif matching ref front view (bowl + inward volutes
                                 #   + flanking curls); "svg": user SVG raster relief (CENTER_SVG)
REF_DEPTH = 0.85                 # ref motif rod half-depth factor (vs half-width) -> round, ~1 mm proud
FRIEZE_SCROLL = False            # running vine/leaf scroll along frieze (off: covered by laurel leaves, user)
VINE_W = (0.6, 0.55)             # center vines half-width: left, right (left slightly wider; thinned for gap, user)
VINE_TH = 250.0                 # vine blends into volute curl here (deg, ccw from right; curl bottom) -> Y junction
VINE_R, VINE_A1 = 2.4, 30.0      # vine arc over curl: radius (~curl outer edge curvature), end angle (deg)
VINE_X = 0.55                # vine centerline |x| while rising through the center opening (L+R side by side)
CENTER_SVG = r"G:\Blender\blender-mcp\Projects\Crown\Images\CrownCenter_v3.svg"   # user-drawn center pattern
ORN_H = 8.6                      # center ornament outline height (fits frieze)
ORN_PULL = 0.53                  # pull SVG halves inward (each): center vines (raw |x| 0.98) ~0.5 apart after grow
ORN_PULL_X0 = 0.9                # |x| below this (bottom bar only) compressed instead of shifted (no fold-over)
BEAN_X = 4.6                     # 'bean': fill channel between bottom bar/outer arcs and lower curves, |x| <= this
BEAN_NEXT = -0.5                 # ...only under strokes whose bottom is below this (lower curves, hook tips stay)
BEAN_CAP = -1.5                  # bean top between the two vines (notch bottom)
ORN_OPEN = 0.35                  # round convex corners (morphological opening radius)
ORN_A_MAX = 1.0                  # cap rod height scale for wide strokes (bean ~1.5 proud)
ORN_PX = 0.06                    # height-map cell (mm)
ORN_GROW = 0.2                   # widen strokes per side (beefier; gaps ~0.6)
ORN_WALL = 0.5                   # straight side height, x local half-width -> rod w/ flat back, ~1.5x half-width proud
END_MARGIN = 8.0                 # scroll stops this far (arc) from gold band end
DEPTH = 0.65                     # ribbon half-depth factor (vs half-width)

umap()                           # sets PHI_G, u <-> phi lookup (uphi, surf)

def arc(cr, cz, rad, a0, a1, seg):
    return [(cr + rad * math.cos(math.radians(a0 + (a1 - a0) * i / seg)),
             cz + rad * math.sin(math.radians(a0 + (a1 - a0) * i / seg))) for i in range(seg + 1)]

prof = [(R0, 0.0)] + arc(R1 - 0.4, 0.4, 0.4, -90, 0, 3)
for z in RAIL_Z: prof += arc(R1, z, RAIL_R, -90, 90, 10)[1:-1]
prof += arc(R1, ZTOP - TOP_R, TOP_R, -90, 0, 8)[1:] + arc(R1 + TOP_R - 0.3, ZTOP - 0.3, 0.3, 0, 90, 3) + \
        arc(LIP_IN + 0.3, ZTOP - 0.3, 0.3, 90, 180, 3) + [(LIP_IN, ZL), (R0, ZL)]

c = coll("Crown")
wipe("GoldScroll")
bm = bmesh.new()
phis, arc_len = arc_phis(-PHI_G, PHI_G, N_SEG)
sweep(bm, [(oval(p), oval_n(p)) for p in phis], prof)
gold = mesh_obj("GoldBand", bm, c)

# ---- beads: odd count so both ends large ----
pitch = BEAD_R[0] + BEAD_R[1] + BEAD_GAP
pb = PHI_G - (BEAD_R[0] + 1.5) / oval_ds(PHI_G)
_, bead_arc = arc_phis(-pb, pb, 10)
n = int(bead_arc * (R1 + 60) / 60 / pitch) // 2 * 2 + 1     # ~outer-face arc (avg curvature r ~60)
bphis, _ = arc_phis(-pb, pb, n - 1)
bm = bmesh.new()
for i, p in enumerate(bphis):
    r = BEAD_R[i % 2]
    o, nn, t = oval(p) + oval_n(p) * (R1 + 0.2) + Vector((0, 0, BEAD_Z)), oval_n(p), oval_t(p)
    g = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
    for v in g["verts"]:
        x, y, z = v.co
        v.co = o + t * x + nn * (y * BEAD_FLAT) + Vector((0, 0, z))

# ---- frieze: SVG center ornament + acanthus running scroll (rinceau) per side ----
# Strokes = flattened ribbons w/ width profile; coords (x along band from center, y = v - VM).
def bez(p0, p1, p2, p3, k):
    return [tuple((1 - f) ** 3 * a + 3 * f * (1 - f) ** 2 * b + 3 * f * f * (1 - f) * cc + f ** 3 * d
                  for a, b, cc, d in zip(p0, p1, p2, p3)) for f in [i / k for i in range(k + 1)]]

def spiral(c, R, r_in, turns, a0, cw):
    """Inward spiral from angle a0 (deg); returns points + start tangent."""
    sg, a0 = (-1 if cw else 1), math.radians(a0)
    m = int(90 * turns)
    pts = [(c[0] + (R + (r_in - R) * f) * math.cos(a0 + sg * 2 * math.pi * turns * f),
            c[1] + (R + (r_in - R) * f) * math.sin(a0 + sg * 2 * math.pi * turns * f)) for f in [i / m for i in range(m + 1)]]
    return pts, (-sg * math.sin(a0), sg * math.cos(a0))

def scroll(p0, t0, c, R, r_in, turns, a0, cw, lead=1.5, lead_end=None):
    """Lead-in Bezier from p0 (tangent t0) into an inward spiral."""
    sp, ts = spiral(c, R, r_in, turns, a0, cw)
    le = lead if lead_end is None else lead_end
    con = bez(p0, (p0[0] + t0[0] * lead, p0[1] + t0[1] * lead), (sp[0][0] - ts[0] * le, sp[0][1] - ts[1] * le), sp[0], 24)
    return con + sp[1:], len(con)

def w_stroke(w0, wm, we, k):
    """Half-width profile: w0 at start, swell to wm at lead-in end (index k), taper to we at spiral eye."""
    def f(i, n):
        if i < k: return w0 + (wm - w0) * math.sin(0.5 * math.pi * i / k)
        return wm + (we - wm) * ((i - k) / max(n - 1 - k, 1)) ** 0.8
    return f

def w_leaf(wm):
    return lambda i, n: max(0.12, wm * math.sin(math.pi * i / (n - 1)) ** 0.7)

def leaf(base, ctrl, tip):
    return [tuple((1 - f) ** 2 * a + 2 * f * (1 - f) * b + f * f * c for a, b, c in zip(base, ctrl, tip))
            for f in [i / 30 for i in range(31)]]

def edt1(f):
    """1D squared distance transform (Felzenszwalb) of f (0 = feature, big = not)."""
    n = len(f); d = [0.0] * n; v = [0] * n; z = [0.0] * (n + 1); k = 0
    z[0], z[1] = -1e30, 1e30
    for q in range(1, n):
        while True:
            sq = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k])
            if sq <= z[k]: k -= 1
            else: break
        k += 1; v[k] = q; z[k] = sq; z[k + 1] = 1e30
    k = 0
    for q in range(n):
        while z[k + 1] < q: k += 1
        d[q] = (q - v[k]) ** 2 + f[v[k]]
    return d

def edt(mask, border_false=True):
    """Exact distance (px) from each True pixel to nearest False pixel; border_false: raster border counts as False."""
    import numpy as np
    f = np.pad(np.where(mask, 1e12, 0.0), 1, constant_values=0.0 if border_false else 1e12)
    g = np.array([edt1(list(col)) for col in f.T]).T
    g = np.array([edt1(list(row)) for row in g])
    return np.sqrt(g[1:-1, 1:-1])

def center_ornament():
    """CENTER_SVG -> even-odd raster -> edge distance -> round-top height map -> slab wrapped onto frieze.
    Slab top = R1 - 0.1 + h (flush-under outside strokes), bottom R1 - 1 (buried in band wall)."""
    import numpy as np
    polys = svg_polys(CENTER_SVG)
    allp = np.array([p for pl in polys for p in pl])
    x0s, x1s = allp[:, 0].min(), allp[:, 0].max(); y0s, y1s = allp[:, 1].min(), allp[:, 1].max()
    s = ORN_H / (y1s - y0s); half_w = (x1s - x0s) / 2 * s - ORN_PULL
    # svg -> ornament mm (x centered, y up centered)
    E = np.concatenate([np.stack([np.array(pl), np.roll(np.array(pl), -1, 0)], 1) for pl in polys])   # (n, 2, 2)
    E = np.stack([(E[..., 0] - (x0s + x1s) / 2) * s, -(E[..., 1] - (y0s + y1s) / 2) * s], -1)
    ax = np.abs(E[..., 0])
    E[..., 0] = np.sign(E[..., 0]) * np.where(ax >= ORN_PULL_X0, ax - ORN_PULL, ax * (ORN_PULL_X0 - ORN_PULL) / ORN_PULL_X0)
    U0, V0 = -half_w - 0.4, -ORN_H / 2 - 0.25            # +0.25 fits grown strokes, stays clear of rails
    nx, ny = int((2 * half_w + 0.8) / ORN_PX) + 1, int((ORN_H + 0.5) / ORN_PX) + 1
    X = U0 + np.arange(nx) * ORN_PX; Y = V0 + np.arange(ny) * ORN_PX
    ex0, ey0, ex1, ey1 = E[:, 0, 0], E[:, 0, 1], E[:, 1, 0], E[:, 1, 1]
    inside = np.zeros((ny, nx), bool)
    for j in range(ny):                                   # scanline even-odd fill
        m = (ey0 <= Y[j]) != (ey1 <= Y[j])
        xs = ex0[m] + (Y[j] - ey0[m]) * (ex1[m] - ex0[m]) / (ey1[m] - ey0[m])
        idx = np.clip(np.ceil((xs - U0) / ORN_PX).astype(int), 0, nx)
        diff = np.zeros(nx + 1, int); np.add.at(diff, idx, 1)
        inside[j] = (np.cumsum(diff)[:nx] % 2) == 1
    # bean: per column fill the channel above the bottom stroke up to the lower curve (or cap between vines)
    for i in np.nonzero(np.abs(X) <= BEAN_X)[0]:
        js = np.nonzero(inside[:, i])[0]
        if not len(js) or Y[js[0]] > -2.5: continue
        runs = np.split(js, np.nonzero(np.diff(js) > 1)[0] + 1)
        nxt = Y[runs[1][0]] if len(runs) > 1 else 99.0
        if nxt < BEAN_NEXT: inside[runs[0][-1]:runs[1][0], i] = True
        elif abs(X[i]) < 0.9: inside[runs[0][-1]:int((BEAN_CAP - V0) / ORN_PX) + 1, i] = True
    def nb(m, op, diag):                                  # 4/8-neighbour reduce (dilate w/ max)
        p = np.pad(m, 1)
        return op.reduce([p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]] +
                         ([p[:-2, :-2], p[:-2, 2:], p[2:, :-2], p[2:, 2:]] if diag else []))
    def blur(v, msk, n):                                  # normalized 3x3 blur restricted to msk
        w = msk.astype(float)
        for _ in range(n):
            pv, pw = np.pad(v * w, 1), np.pad(w, 1)
            v = np.where(msk, sum(pv[i:i + ny, j:j + nx] for i in range(3) for j in range(3)) /
                         np.maximum(sum(pw[i:i + ny, j:j + nx] for i in range(3) for j in range(3)), 1e-9), v)
        return v
    inside = inside | (edt(~inside, False) * ORN_PX <= ORN_GROW)            # thicken strokes
    inside = edt(~(edt(inside) * ORN_PX > ORN_OPEN), False) * ORN_PX <= ORN_OPEN   # opening: round convex corners
    sd = edt(inside) - edt(~inside, False)                                  # soften outline
    for _ in range(3):
        p = np.pad(sd, 1, mode='edge'); sd = sum(p[i:i + ny, j:j + nx] for i in range(3) for j in range(3)) / 9
    inside = sd > 0
    d = edt(inside) * ORN_PX - 0.5 * ORN_PX
    a = d.copy()                                          # local half-width = max distance nearby (ridge value)
    for k in range(int(d.max() / ORN_PX) + 2):
        a = np.where(inside, np.maximum(a, nb(a, np.maximum, k % 2 == 1)), 0)
    a = np.maximum(blur(a, inside, 6), ORN_PX)
    dd = np.minimum(d, a)
    am = np.minimum(a, ORN_A_MAX)
    h = np.where(inside, ORN_WALL * am + am / a * np.sqrt(np.clip(a * a - (a - dd) ** 2, 0, None)), 0.0)
    h = blur(h, inside & (a > 0.8) & (d > 0.25), 8)       # round the medial crease of wide areas (bean)
    h = blur(h, inside & (d > 0.1), 4)                    # smooth raster ripple on rod slopes (walls stay crisp)
    # slab mesh: top grid + border walls + bottom (triangulated border loop)
    bm = bmesh.new()
    top = [[bm.verts.new(surf(U0 + i * ORN_PX, VM + V0 + j * ORN_PX, R1 - 0.1 + h[j, i])) for i in range(nx)]
           for j in range(ny)]
    for j in range(ny - 1):
        for i in range(nx - 1):
            bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
    rij = [(0, i) for i in range(nx)] + [(j, nx - 1) for j in range(1, ny)] + \
          [(ny - 1, i) for i in range(nx - 2, -1, -1)] + [(j, 0) for j in range(ny - 2, 0, -1)]
    ring = [top[j][i] for j, i in rij]
    bot = [bm.verts.new(surf(U0 + i * ORN_PX, VM + V0 + j * ORN_PX, R1 - 1.0)) for j, i in rij]
    for a in range(len(ring)):
        b_ = (a + 1) % len(ring)
        bm.faces.new((ring[b_], ring[a], bot[a], bot[b_]))
    bf = bm.faces.new(list(reversed(bot)))
    bmesh.ops.triangulate(bm, faces=[bf])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj("Center", bm, c), half_w

REF_VINE = {}    # center vine (right half): path + width fn; first running stem continues it
REF_CAPS = []    # (end point, half-width, depth factor): round end knobs / joint blends for ref motif strokes

def ref_center():
    """Ref front-view motif (right half, mirrored): heavy U bowl whose tips rise + curl inward into volutes (round
    knob ends, 1.0 gap at top); from the center gap two vines sprout, arch over the volutes and come down the outside
    to the flanking curls, where the running leaf scroll continues. Left vine thicker than right (user)."""
    out = []
    sp, k = scroll((0.0, -3.5), (1, 0), (2.85, 0.3), 1.8, 1.0, 0.85, 0, False, 3.0, 2.4)   # bowl -> volute (ccw)
    out.append((sp, w_stroke(1.1, 1.0, 1.0, k), True, REF_DEPTH))     # no taper: stays bulky into the eye
    REF_CAPS.append((sp[-1], 1.0, REF_DEPTH))             # round end = stroke width (closes into a bump)
    # vine branches off the volute's top-inner arc (Y junction): start on volute centerline at VINE_TH deg,
    # heading the reverse of the curl direction, then peel up + over the volute and down the outside
    th = math.radians(VINE_TH); f = VINE_TH / (360 * 0.85); r = 1.8 + (1.0 - 1.8) * f
    p0 = (2.85 + r * math.cos(th), 0.3 + r * math.sin(th)); t0 = (math.sin(th), -math.cos(th))
    # over the curl: circular arc (radius VINE_R, top at 3.85) roughly parallel to the curl's outer edge
    acx, acy = VINE_X + VINE_R, 3.85 - VINE_R
    arc = [(acx + VINE_R * math.cos(math.radians(a)), acy + VINE_R * math.sin(math.radians(a)))
           for a in [180 - (180 - VINE_A1) * i / 30 for i in range(31)]]
    ae = math.radians(VINE_A1); te = (math.sin(ae), -math.cos(ae))         # arc end tangent (clockwise)
    vine = bez(p0, (p0[0] + t0[0] * 1.0, p0[1] + t0[1] * 1.0), (VINE_X, -0.3), (VINE_X, 0.8), 20)[:-1] + \
           bez((VINE_X, 0.8), (VINE_X, 1.0), (VINE_X, acy - 0.2), (VINE_X, acy), 8)[:-1] + arc[:-1] + \
           bez(arc[-1], (arc[-1][0] + te[0] * 2.5, arc[-1][1] + te[1] * 2.5), (7.4, -3.4), (9.0, -3.4), 30)
    # = up the center opening, arc over the curl, ease down the outside into the scroll
    def vine_w(base):
        def f(i, n):
            t = i / (n - 1)
            w = base * (0.65 + 0.35 * math.sin(0.5 * math.pi * min(1.0, t / 0.25)))
            return w + (0.8 - w) * max(0.0, (t - 0.7) / 0.3)             # ease into running scroll stem width
        return f
    REF_VINE.update(path=vine, w=vine_w)                  # joined w/ first running-scroll stem (one stroke)
    if FRIEZE_SCROLL:
        fc, fk = scroll((8.9, -3.4), (1, 0), (10.0, -2.0), 1.45, 0.38, 1.2, -90, False, 0.6, 0.6)  # flanking curl:
        out.append((fc, w_stroke(0.3, 0.65, 0.3, fk), True, DEPTH))   # peels off the stem thin -> no start knob
    else:                                                 # no scroll: vines end under the leaves (taper + cap)
        for sd, base in ((1, VINE_W[1]), (-1, VINE_W[0])):
            vw = vine_w(base)
            out.append(([(sd * x, y) for x, y in vine], lambda i, n, vw=vw: vw(i, n) * (1 - 0.5 * max(0.0, (i / (n - 1) - 0.85) / 0.15)), False, DEPTH))
        REF_VINE.clear()
    return out, 9.5                                       # strokes, vine end + 0.5 (running scroll continues there)

wipe("Center")
strokes = []    # (path, width fn, mirror to left side?, depth factor)
if CENTER_STYLE == "svg":
    center, ORN_HW = center_ornament()
else:
    center = None
    strokes, ORN_HW = ref_center()
# running units: stem from bottom of prev curl (or center ornament end) -> S -> over the top into next big curl (cw)
u0, y0 = ORN_HW - 0.5, CURL_Y - CURL_R
U_MAX = _cu[-1] - END_MARGIN if FRIEZE_SCROLL else -1e9   # scroll off: hidden under leaves (user)
while u0 + P + CURL_R <= U_MAX:
    cx = u0 + P
    pth, k = scroll((u0, y0), (1, 0), (cx, CURL_Y), CURL_R, 1.0, 0.95, 90, True, 0.4 * P, 0.35 * P)
    if REF_VINE and u0 == ORN_HW - 0.5:                   # first stem = continuation of center vine (no joint)
        vp, nv, sw = REF_VINE['path'], len(REF_VINE['path']), w_stroke(0.8, 1.35, 0.45, k)
        for sd, base in ((1, VINE_W[1]), (-1, VINE_W[0])):
            vw = REF_VINE['w'](base)
            strokes.append(([(sd * x, y) for x, y in vp + pth[1:]],
                            lambda i, n, vw=vw, sw=sw, nv=nv: vw(i, nv) if i < nv else sw(i - nv + 1, n - nv + 1),
                            False, DEPTH))
    else:
        strokes.append((pth, w_stroke(0.8, 1.35, 0.45, k), True, DEPTH))
    st = lambda f, pth=pth, k=k: pth[int(f * (k - 1))]
    # small spiral in lower bay, branching off stem going down-left, ccw from top
    sp, sk = scroll(st(0.6), (-0.5, -1), (u0 + 0.5 * P, -1.7), 1.5, 0.5, 0.9, 90, False, 1.2, 1.0)
    strokes.append((sp, w_stroke(0.6, 0.9, 0.35, sk), True, DEPTH))
    # leaf blades: upper off stem, lower sweeping under small spiral, one off next curl base pointing back
    b = st(0.3); strokes.append((leaf(b, (b[0] + 1.5, b[1] + 3.0), (u0 + 0.45 * P, 3.3)), w_leaf(1.3), True, DEPTH))
    b = st(0.22); strokes.append((leaf(b, (b[0] + 3.0, -3.6), (u0 + 0.62 * P, -3.6)), w_leaf(1.0), True, DEPTH))
    b = (cx - 1.2, CURL_Y - CURL_R + 0.6)
    strokes.append((leaf(b, (cx - 3.5, -2.0), (u0 + 0.74 * P, -3.4)), w_leaf(1.1), True, DEPTH))
    u0, y0 = cx, CURL_Y - CURL_R

for s in (1, -1):
    for pth, wf, mir, dep in strokes:
        if s < 0 and not mir: continue
        uv = [(s * x, VM + y) for x, y in pth]
        nu = len(uv)
        tube(bm, [surf(u, v, R1 - 0.05) for u, v in uv], lambda i, uv=uv: oval_n(uphi(uv[i][0])),
             lambda i, nu=nu, wf=wf, dep=dep: (wf(i, nu), 0.25 + dep * wf(i, nu)), k=14)
for (x, y), w, dep in REF_CAPS:                           # end knobs: ellipsoid matching rod cross-section
    for s in (1, -1):
        nrm = oval_n(uphi(s * x)); o = surf(s * x, VM + y, R1 - 0.05)
        tng = Vector((-nrm.y, nrm.x, 0)); up = Vector((0, 0, 1))
        g = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
        for vt in g["verts"]:
            a_, b_, c_ = vt.co
            vt.co = o + tng * (a_ * w) + up * (b_ * w) + nrm * (c_ * (0.25 + dep * w))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
union(gold, mesh_obj("Relief", bm, c), self_isect=True)
if center: union(gold, center)
bm = bmesh.new(); bm.from_mesh(gold.data)                 # patch tiny boolean holes (open-edge loops)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(gold.data); bm.free()

bm = bmesh.new(); bm.from_mesh(gold.data)
manifold = all(e.is_manifold for e in bm.edges); bm.free()
zs = [v.co.z for v in gold.data.vertices]
print(f"gold arc {arc_len:.1f}  beads {n}  z {min(zs):.1f}..{max(zs):.1f}  manifold {manifold}")

bpy.ops.object.select_all(action='DESELECT'); gold.select_set(True)
bpy.context.view_layer.objects.active = gold
bpy.ops.wm.stl_export(filepath=r"G:\Blender\blender-mcp\Projects\Crown\STL\gold_band.stl",
                      export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
