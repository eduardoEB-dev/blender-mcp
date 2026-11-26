# Wings: each wing = 2 halves split at y = 0 (front half relief -> -Y, back half = Y-mirror). Flat inner faces = print bed
# side, both outer faces detailed. Halves aligned by separate square pegs in matching pockets, then glued.
# Relief heightfield, layers (low -> high): base plate, 3 feather rows on a shared fan (outer full, middle 1/2, inner 0.3),
# arm ridge (out -> back in -> up -> out, ends mid-wing); feathers clipped below the arm, free past its end. Each feather: domed, rachis ridge, lengthwise vane grooves.
# Root: side insertion — arm end follows ball surface (+gap), round peg (split between halves) into side socket. Right wing built, left = mirror X.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
exec(open(os.path.join(r"G:\Blender\blender-mcp\Projects\Staff\Scripts", "staff_lib.py")).read())

c = coll("Staff")
RES = 0.2                                   # heightfield grid (mm)
U0, U1, V0, V1 = 10.0, 125.0, -40.0, 70.0   # grid extents, u = x (outward), v = z rel CONN_Z
TIP_X = 3.5 * IN                            # wingspan 7" -> tip at x 88.9
WING_CLR_R = 23.4                           # body cut: clears connector band Ø45.85 when sliding down
TAB_OUT_X = 24.6                            # tab runs just past clearance cut, buried in root blob
HSCALE = 0.7                                # relief height per half
PEG, PEG_CLR, POCKET_D = 4.0, 0.15, 2.0     # square alignment pegs (printed separately)
DEBUG = globals().get("DEBUG", False)

uu, vv = np.meshgrid(np.arange(U0, U1 + RES / 2, RES), np.arange(V0, V1 + RES / 2, RES), indexing='xy')
H = np.zeros_like(uu)

def feather(bx, bz, ang, L, W, base, dome=1.3, barb=0.3, pitch=1.6, ramp=0.2):
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); n = np.array([-d[1], d[0]])
    du, dv = uu - bx, vv - bz
    s = du * d[0] + dv * d[1]; t = du * n[0] + dv * n[1]
    p = s / L
    w = W / 2 * np.sqrt(np.clip(p / ramp, 0, 1)) * np.sqrt(np.clip(1 - np.clip((p - 0.6) / 0.4, 0, 1) ** 2, 0, 1))
    m = (p >= 0) & (p <= 1) & (np.abs(t) < w)
    q = np.where(m, np.abs(t) / np.maximum(w, 1e-6), 1.0)
    h = base + dome * np.sqrt(np.clip(1 - q ** 2, 0, 1)) * (1 - 0.35 * p)        # dome, slightly lower at tip
    h += 0.35 * np.exp(-(t / 0.55) ** 2)                                          # rachis ridge
    g = 0.5 + 0.5 * np.cos(2 * np.pi * (np.abs(t) - 0.5) / pitch)                 # vane grooves along feather
    h -= barb * g ** 3 * np.clip((q - 0.15) / 0.15, 0, 1) * np.clip((0.97 - q) / 0.1, 0, 1)
    np.maximum(H, np.where(m, h, 0), out=H)

TIP_F0, TIP_R = 0.85, 1.2                        # arm tip: taper starts at 85% of length, nub radius
BULGE_A, BULGE_T, BULGE_W = 0.0, 0.3, 0.1        # radius bump: amount, center (path fraction), width (set after path)

def arm(path, r0, r1, base, dome, split=None, k_blend=0.0):
    """Raised round ridge along polyline path, radius r0 -> r1 (+ shoulder bulge, feather-tip taper).
    split: path fraction dividing 2 branches smooth-unioned (k_blend) -> gradual fillet on the inside of the bend."""
    pts = np.array(path); seg = np.cumsum(np.r_[0, np.linalg.norm(np.diff(pts, axis=0), axis=1)]); tot = seg[-1]
    def rad(bt):
        f = np.clip((bt - TIP_F0) / (1 - TIP_F0), 0, 1)                         # last stretch: feather-tip taper
        r = r0 + (r1 - r0) * np.minimum(bt, TIP_F0)
        r = TIP_R + (r - TIP_R) * np.sqrt(1 - f ** 1.5)                           # thins to rounded nub TIP_R
        return r + BULGE_A * np.exp(-((bt - BULGE_T) / BULGE_W) ** 2)             # shoulder bulge (staff side, ref)
    sd = [np.full_like(uu, 1e9), np.full_like(uu, 1e9)]; rr = [np.ones_like(uu), np.ones_like(uu)]   # per-branch SDF, radius
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ab = b - a; l2 = ab @ ab
        k = np.clip(((uu - a[0]) * ab[0] + (vv - a[1]) * ab[1]) / l2, 0, 1)
        dist = np.hypot(uu - (a[0] + k * ab[0]), vv - (a[1] + k * ab[1]))
        bt = (seg[i] + k * np.sqrt(l2)) / tot; r = rad(bt); d = dist - r
        j = 0 if split is None or seg[i] / tot < split else 1
        sel = d < sd[j]; sd[j] = np.where(sel, d, sd[j]); rr[j] = np.where(sel, r, rr[j])
    hh = np.zeros_like(uu)
    if split is None or k_blend <= 0: d = np.minimum(*sd)
    else:                                                                         # polynomial smooth-min
        hh = np.clip(k_blend - np.abs(sd[0] - sd[1]), 0, None) / k_blend
        ib = min(range(len(pts)), key=lambda i: abs(seg[i] / tot - split)); ub, vb = pts[ib]   # bend point
        wq = 1 / (1 + np.exp(-(uu - ub) / 1.2)) / (1 + np.exp(-(vb - 1.0 - vv) / 1.2))        # inside-corner only
        d = np.minimum(*sd) - hh * hh * k_blend / 4 * wq
    r = np.where(sd[0] < sd[1], rr[0], rr[1])
    q = 1 + d / r                                                                 # 0 at centerline, 1 at edge
    h = (base + dome) * np.sqrt(r / r0) * np.sqrt(np.clip(1 - q ** 2, 0, 1))      # round (half-tube per half)
    np.maximum(H, np.where(q < 1, h, 0), out=H)

def polygon(poly, h):
    """Flat plateau of height h inside polygon (even-odd)."""
    inside = np.zeros_like(uu, dtype=bool); n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        cr = ((y0 > vv) != (y1 > vv)) & (uu < (x1 - x0) * (vv - y0) / (y1 - y0 + 1e-12) + x0)
        inside ^= cr
    np.maximum(H, np.where(inside, h, 0), out=H)

def bez(p0, p1, p2, p3, n=40):
    return [tuple((1-t)**3 * a + 3*(1-t)**2*t * b + 3*(1-t)*t**2 * c_ + t**3 * d for a, b, c_, d in zip(p0, p1, p2, p3))
            for t in (i / n for i in range(n + 1))]

def lerp(a, b, f): return a + (b - a) * f

def catmull(pts, n=12):
    pts = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = (np.array(q) for q in pts[i - 1:i + 3])
        for k_ in range(n):
            t = k_ / n
            out.append(tuple(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    return out + [tuple(pts[-2])]

def along(poly, f):                              # point at fraction f along polyline
    pts = np.array(poly, float); seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); cum = np.r_[0, np.cumsum(seg)]
    d = f * cum[-1]; i = min(np.searchsorted(cum, d, side='right') - 1, len(seg) - 1)
    return pts[i] + (pts[i + 1] - pts[i]) * (d - cum[i]) / seg[i]

def layer(tips, roots, W0, W1, **kw):
    """Feathers from root line to given tips (ref traced), widths W0 (top) -> W1 (bottom)."""
    for i, tip in enumerate(tips):
        f = i / (len(tips) - 1); b = along(roots, f); d = np.array(tip) - b
        feather(b[0], b[1], math.degrees(math.atan2(d[1], d[0])), float(np.linalg.norm(d)), lerp(W0, W1, f), **kw)

# --- arm (red in ref): out from ball -> subtly back in toward staff while rising -> up -> curls outward -> straight out.
# Ends ~mid-wing; long outer feathers run past it to the wingtip.
path = catmull([(14.0, 8.5), (21.0, 9), (31, 12), (33.5, 17), (31.0, 24), (28.6, 30), (29.0, 35.3), (32.5, 39), (40, 40.0), (50, 40.4), (61, 40.4), (66.5, 41.2), (70, 42.6)])   # end turns up slightly
# horizontal run: arm top surface = top ball center height (z ~742.1)
P = np.array(path)
_cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; _cum /= _cum[-1]
def _t_at(z, umax=40):                           # path fraction where upright part passes height z
    i = min((i for i in range(len(P)) if P[i][0] < umax), key=lambda i: abs(P[i][1] - z)); return _cum[i]
t0_, t1_ = _t_at(24.0), _t_at(39.0)              # bulge: from selected spot (z +24) to where arm turns horizontal
BULGE_A, BULGE_T, BULGE_W = 2.0, (t0_ + t1_) / 2, (t1_ - t0_) / 2.2
def path_at(t):                                  # point, tangent angle (deg), inward normal at fraction t
    i = min(int(t * (len(P) - 1)), len(P) - 2); d = P[i + 1] - P[i]; d = d / np.linalg.norm(d)
    return P[i], math.degrees(math.atan2(d[1], d[0])), np.array([d[1], -d[0]])

# 3 feather rows, shared fan directions root -> outer outline (ref): outer = full, middle 1/2, inner 0.3
OUTLINE = [(88.0, 52.0), (86.0, 38.0), (80.0, 22.0), (72.0, 8.0), (63.0, -4.0), (53.0, -14.0), (42.0, -21.0),
           (33.0, -25.0), (26.0, -25.0)]
ROOTS = [(60, 38.5), (48, 37), (39, 34), (36.5, 28), (36, 21), (37, 15), (31, 7)]   # hug arm inner edge; top ones emerge from under arm end
def row(n, frac, W0, W1, **kw):
    for i in range(n):
        f = i / (n - 1); b = along(ROOTS, f); tip = along(OUTLINE, f); d = (tip - b) * frac
        feather(b[0], b[1], math.degrees(math.atan2(d[1], d[0])), float(np.linalg.norm(d)), lerp(W0, W1, f), **kw)

K_ARM_ONLY = 1.0108                               # stretch from feathers-on run (keeps arm-only identical)
FEATHERS = globals().get("FEATHERS", False)      # feathers on hold (redo separately); arm-only wings for now
if FEATHERS:
    polygon(path + [(62, 36), (40, 15), (30, -10), (24, -10)], 1.8)                   # base plate under arm (no gaps)
    row(15, 1.0, 12.5, 9.0, base=2.0, dome=1.3)                                       # outer primaries (long, past arm end)
    row(14, 0.5, 10.0, 7.5, base=3.0, dome=1.2)                                       # middle
    row(13, 0.3, 8.0, 6.5, base=4.0, dome=1.0, barb=0.22, pitch=1.4)                  # inner coverts (under arm)
# --- feathers from traced SVG (user, Left_Wing.svg): exact outlines + spines, 3 layered rows ---
# Fit to 7" span + our arm: u' = 22 + (u - 22) * S_U, v' = 5 + (v - 5) * S_V (SVG arm top 54.2 -> ours 42.1),
# then undo outward stretch (built X = WING_CLR_R + (u - WING_CLR_R) * K).
SVG_FEATHERS = globals().get("SVG_FEATHERS", True)
exec(open(os.path.join(r"G:\Blender\blender-mcp\Projects\Staff\Scripts", "svg_wing.py"), encoding="utf-8").read())
S_U, S_V = (TIP_X - 22.0) / (119.4 - 22.0), (42.1 - 5.0) / (54.2 - 5.0)
SVG_DROP = {"row3": 4.6}                         # row 3 shifted down: top feather (row3_a) edge just under arm centerline; rows 1-2 already under arm
SVG_STRETCH = {"row1": 1.63, "row2": 1.64, "row3": 1.33}   # inner: user pick (37.2 -> 39.9) + 10% of middle-row length (~3.6) more coverage; middle: top tip reaches arm end (|x| 71); outer = arm length (~79) ~ 2x middle
SVG_RAISE = {"row1_b": 1.4, "row1_c": 2.5, "row1_d": 4.0, "row2_a": 1.5, "row3_b": -2.5}   # row1 closed up under row1_a; row2_a under arm; row3_b down next to row3_c
SVG_CURL = {**{f"row2_{c}": (0.6, 3.5) for c in "abcd"},   # middle row first 4: tips sweep up under feather above / arm
            "row3_a": (0.7, 5.0), "row3_b": (0.65, 8.0), "row3_c": (0.75, 2.5)}   # outer top 3: tips sweep up (user outline)
SVG_POINT = {f"row2_{c}" for c in "abcd"} | {"row1_d", "row3_a", "row3_c"}   # tips come to a point at top (user sketch)
SVG_POINT_K = {"row3_c": 0.5, "row3_a": 0.6}      # point strength (default 0.9); row3_c softer: rounded w/ slight nub; row3_a stays full
SVG_LOWER = {"row3_a": 1.8, "row3_b": 0.8}       # lower-side width scale: top feather wider down to row3_b, row3_b narrower (user)
SVG_STRETCH_F = {"row3_b": 1.05, "row3_c": 1.12}   # per-feather extra length so tips reach the envelope curve
ENV_FIDS = {"row3_a", "row3_b", "row3_c"}          # outer top 3: ends trimmed along envelope (design coords u_max(v))
ENV_V = [5.0, 13.0, 25.0, 40.0, 58.0, 75.0]
ENV_U = [90.0, 93.0, 99.5, 105.0, 107.5, 107.8]
ENV_K = 1.5                                         # trim softness (mm): rounds corners where ends meet the curve
SVG_WIDTH = {"row3_a": 1.32}                       # overall width scale about spine (applied with SVG_LOWER); top feather +10% then +20%
SVG_SKIP = {"row3_h", "row2_e", "row2_f", "row2_g", "row3_d", "row3_e", "row3_f", "row3_g"}   # row3_h removed; row2 e-g -> HANG; row3 d-g -> ROW3_LOW
HANG = [((23.6, 10.0), (24.3, -5.7), 7.5, 3.3, 'chip'),   # hanging middle feathers (built coords root, tip, width, base, tip style)
        ((29.0, 11.5), (30.8, -5.1), 7.5, 3.5, 'staff'),  # ~30% shorter (user); 'staff' = point toward staff
        ((33.7, 15.0), (36.0, -4.2), 7.5, 3.8, 'staff')]  # over row2_d; 'chip' = flat slanted bottom (ref)
ROW3_LOW = [   # outer row 4-8 (ref): gradual fan downward under row3_c; built coords root, tip, width, base (each just under the one above)
            ((36.0, 8.0), (81.55, 1.6), 11.5, 1.95),   # new, -8 deg L 46
            ((36.0, 5.0), (67.82, -10.52), 11.5, 1.85),   # was -14 deg -> -26, L kept
            ((32.0, 2.0), (50.96, -18.33), 10.5, 1.75),   # was -38 deg -> -47, L kept
            ((27.5, 0.0), (35.5, -19.6), 8.5, 1.65),   # unchanged (user: good)
            ((23.5, 0.0), (24.9, -19.6), 7.0, 1.55),   # unchanged (user: good)
            ]
GAP_FILL = [((32.0, 13.5), (47.49, 0.51), 7.5, 2.85)]  # fills gap below row2_d / right of hanging #3 (root hidden); angled -40 deg (user)
def _fit(p, drop=0.0):
    return [(WING_CLR_R + (22.0 + (u - 22.0) * S_U - WING_CLR_R) / K_ARM_ONLY, 5.0 + (v - 5.0) * S_V - drop) for u, v in p]

def seg_dist(poly, closed, box):
    """min distance from grid points in box (slices) to polyline."""
    P_ = np.array(poly); su, sv = uu[box], vv[box]; best = np.full(su.shape, 1e9)
    segs = list(zip(P_, np.roll(P_, -1, axis=0))) if closed else list(zip(P_[:-1], P_[1:]))
    for a_, b_ in segs:
        ab = b_ - a_; l2 = max(ab @ ab, 1e-12)
        k_ = np.clip(((su - a_[0]) * ab[0] + (sv - a_[1]) * ab[1]) / l2, 0, 1)
        np.minimum(best, np.hypot(su - (a_[0] + k_ * ab[0]), sv - (a_[1] + k_ * ab[1])), out=best)
    return best

def svg_feather(outline, spine, base, dome=0.55, groove=0.12, pitch=2.2, tip_boost=0.0, taper=0.0, edge_r=0.8):
    O = np.array(outline); j0, j1 = [int((x - V0) / RES) for x in (O[:, 1].min() - 1, O[:, 1].max() + 1)]
    i0, i1 = [int((x - U0) / RES) for x in (O[:, 0].min() - 1, O[:, 0].max() + 1)]
    box = (slice(max(j0, 0), j1), slice(max(i0, 0), i1)); su, sv = uu[box], vv[box]
    inside = np.zeros(su.shape, dtype=bool)
    for (x0, y0), (x1, y1) in zip(O, np.roll(O, -1, axis=0)):
        inside ^= ((y0 > sv) != (y1 > sv)) & (su < (x1 - x0) * (sv - y0) / (y1 - y0 + 1e-12) + x0)
    de = seg_dist(outline, True, box); dmax = max(float(de[inside].max()) if inside.any() else 1, 0.5)
    ds = seg_dist(spine, False, box) if spine else np.full(su.shape, 1e9)
    q = np.clip(de / dmax, 0, 1)
    if tip_boost and spine:                                                       # raise tip region so it reads over feather above
        S_ = np.array(spine); s0_ = S_[0]; dd_ = S_[-1] - s0_; Ls_ = np.linalg.norm(dd_); dd_ = dd_ / Ls_
        fr = np.clip((((su - s0_[0]) * dd_[0] + (sv - s0_[1]) * dd_[1]) / Ls_ - 0.6) / 0.4, 0, 1)
        base = base + tip_boost * fr
    h = base * np.sqrt(np.clip(de / edge_r, 0, 1)) + dome * np.sqrt(q)           # near-flat face; rounding only in narrow edge band (seam)
    h += 0.35 * np.exp(-(ds / 0.55) ** 2)                                         # spine (quill) ridge
    g = 0.5 + 0.5 * np.cos(2 * np.pi * (ds - 0.5) / pitch)                        # vane grooves along spine
    h -= groove * g ** 3 * np.clip((ds - 0.8) / 0.6, 0, 1) * np.clip(de / 0.8, 0, 1)
    if spine and taper:                                                           # thick at root, thinner toward tip
        S_ = np.array(spine); s0_ = S_[0]; dd_ = S_[-1] - s0_; Ls_ = np.linalg.norm(dd_); dd_ = dd_ / Ls_
        pa = np.clip(((su - s0_[0]) * dd_[0] + (sv - s0_[1]) * dd_[1]) / Ls_, 0, 1)
        h = h * (1 - taper * pa)
    sub = H[box]; np.maximum(sub, np.where(inside, h, 0), out=sub)

if SVG_FEATHERS:
    _hp = [p for p in path if 34.0 < p[0] < 64.0]                             # thin backing strip under arm (fills pinholes)
    polygon(_hp + [(u, v - 8.0) for u, v in _hp[::-1]], 1.6)
    SVG = load()
    for row, base in (("row3", 2.0), ("row2", 3.0), ("row1", 4.0)):            # back -> front
        ids = sorted(k for k in SVG if k.startswith(row + "_") and not k.endswith("_spine") and k not in SVG_SKIP)
        for n_, fid in enumerate(reversed(ids)):                                # upper feather (a) overlaps next
            sp = SVG.get(fid + "_spine")
            dr = SVG_DROP.get(row, 0.0) - SVG_RAISE.get(fid, 0.0)
            ol, sl = _fit(SVG[fid][0], dr), (_fit(sp[0], dr) if sp else None)
            fs = SVG_STRETCH.get(row, 1.0) * SVG_STRETCH_F.get(fid, 1.0)
            if sl and fs != 1.0:                                                # lengthen along own spine from its base (width kept)
                s0 = np.array(sl[0]); dd = np.array(sl[-1]) - s0; dd /= np.linalg.norm(dd); nn = np.array((-dd[1], dd[0]))
                def _st(p): r_ = np.array(p) - s0; return tuple(s0 + dd * max(r_ @ dd, 0) * fs + dd * min(r_ @ dd, 0) + nn * (r_ @ nn))
                ol, sl = [_st(p) for p in ol], [_st(p) for p in sl]
            if fid in SVG_LOWER and sl:                                          # scale lower side width (upper edge kept)
                s0 = np.array(sl[0]); dd = np.array(sl[-1]) - s0; dd /= np.linalg.norm(dd); nn = np.array((-dd[1], dd[0]))
                if nn[1] < 0: nn = -nn
                def _lw(p, k=SVG_LOWER[fid]):
                    r_ = np.array(p) - s0; a_, b_ = r_ @ dd, r_ @ nn
                    return tuple(s0 + dd * a_ + nn * (b_ * k if b_ < 0 else b_) * SVG_WIDTH.get(fid, 1.0))
                ol = [_lw(p) for p in ol]
            if fid in SVG_POINT and sl:                                          # pointed tip at top: lower edge narrows up toward upper edge
                s0 = np.array(sl[0]); dd = np.array(sl[-1]) - s0; Ls = np.linalg.norm(dd); dd /= Ls; nn = np.array((-dd[1], dd[0]))
                if nn[1] < 0: nn = -nn                                         # nn points up
                def _pt(p):
                    r_ = np.array(p) - s0; a_, b_ = r_ @ dd, r_ @ nn; t2 = np.clip((a_ / Ls - 0.5) / 0.5, 0, 1)
                    t2 = t2 * t2 * (3 - 2 * t2)                                  # smoothstep: no kink where it starts
                    if b_ < 0: b_ *= (1 - SVG_POINT_K.get(fid, 0.9) * t2)        # only lower side curves up; top edge untouched
                    return tuple(s0 + dd * a_ + nn * b_)
                ol = [_pt(p) for p in ol]
            if fid in SVG_CURL and sl:                                           # tip sweeps up, tucks under feather above
                f0, amp = SVG_CURL[fid]; s0 = np.array(sl[0]); dd = np.array(sl[-1]) - s0; Ls = np.linalg.norm(dd); dd /= Ls
                def _cu(p):
                    s_ = (np.array(p) - s0) @ dd / Ls; t_ = max(s_ - f0, 0) / (1 - f0)
                    return (p[0], p[1] + amp * t_ * t_)
                ol, sl = [_cu(p) for p in ol], [_cu(p) for p in sl]
            if fid in ENV_FIDS:                                                  # ends trimmed along one smooth curve (ref): tips slant up, line up
                def _smin(x, y, k=ENV_K): return -k * np.logaddexp(-x / k, -y / k)   # soft min -> rounded corners at the cut
                ol = [(float(_smin(u, np.interp(v, ENV_V, ENV_U))), v) for u, v in ol]
                sl = [(float(_smin(u, np.interp(v, ENV_V, ENV_U) - 1.0)), v) for u, v in sl]
            if DEBUG and fid in ("row3_a", "row3_b", "row3_c"): print('TIP', fid, [tuple(round(x, 1) for x in p) for p in sorted(ol, key=lambda p: -p[0])[:3]], 'spine end', tuple(round(x, 1) for x in sl[-1]))
            svg_feather(ol, sl, base + 0.12 * n_, tip_boost=0.8 if fid in SVG_POINT and row != "row3" else 0.0)
    # middle row bottom: 3 hanging feathers (user sketch) replace row2_e/f/g; #3 lies over row2_d
    def _hang(root, tip, W, bow=1.2, n=40, point=False, keep='up'):
        R_, T_ = np.array(root, float), np.array(tip, float); d_ = T_ - R_; L_ = np.linalg.norm(d_); d_ /= L_
        nn_ = np.array((-d_[1], d_[0])) * (1 if d_[1] < 0 else -1)              # side toward +u (outward)
        sp_ = [R_ + d_ * L_ * t + nn_ * bow * 4 * t * (1 - t) for t in np.linspace(0, 1, n)]
        hw = [W / 2 * min(1, t / 0.08) ** 0.5 * (1 - max(0, (t - 0.65) / 0.35) ** 2) ** 0.5 for t in np.linspace(0, 1, n)]
        sd = [(sp_[min(i + 1, n - 1)] - sp_[max(i - 1, 0)]) for i in range(n)]
        nrm = [np.array((-s[1], s[0])) / np.linalg.norm(s) for s in sd]
        lo = [1.0] * n
        if point:                                                               # lower edge curves up to a point (top edge kept)
            for i, t in enumerate(np.linspace(0, 1, n)):
                s_ = min(max((t - 0.5) / 0.5, 0), 1); lo[i] = 1 - 0.9 * s_ * s_ * (3 - 2 * s_)
        ax = 1 if keep == 'up' else 0; sg = 1 if keep == 'up' else -1          # side kept straight: up (+v) or staff (-u)
        up = 1 if nrm[n // 2][ax] * sg > 0 else -1
        ol_ = [tuple(sp_[i] + nrm[i] * hw[i] * (1 if up > 0 else lo[i])) for i in range(n)] + [tuple(sp_[i] - nrm[i] * hw[i] * (lo[i] if up > 0 else 1)) for i in range(n - 1, -1, -1)]
        return ol_, [tuple(p) for p in sp_]
    def _d(p): return (WING_CLR_R + (p[0] - WING_CLR_R) / K_ARM_ONLY, p[1])   # built -> design coords
    for k_, (r_, t_, wd, bs, sty) in enumerate(HANG):
        if sty == 'staff': ol, sl = _hang(_d(r_), _d(t_), wd, point=True, keep='staff')
        else:                                                                   # chipped: cut along line rising away from staff
            ol, sl = _hang(_d(r_), _d(t_), wd)
            tu, tv = _d(t_); cut = lambda u: tv + 1.2 + 0.4 * (u - tu)
            ol = [(u, max(v, cut(u))) for u, v in ol]; sl = [(u, max(v, cut(u) + 0.8)) for u, v in sl]
        svg_feather(ol, sl, bs)
    for r_, t_, wd, bs in ROW3_LOW:
        ol, sl = _hang(_d(r_), _d(t_), wd, bow=0.8)
        svg_feather(ol, sl, bs)
    for r_, t_, wd, bs in GAP_FILL:                                             # gap filler: under row2_d + hanging feathers, over row 3
        ol, sl = _hang(_d(r_), _d(t_), wd, bow=-0.6, point=True)
        svg_feather(ol, sl, bs, tip_boost=0.3)
# global thinning: thick near wing root, ~55% at outer ends (keeps layer order: one monotonic factor everywhere)
_dr = np.hypot(uu - 28.0, vv - 10.0)
H *= 1 - 0.45 * np.clip((_dr - 12.0) / 70.0, 0, 1)
# feathers never over/above the arm along its length; past the arm end they may fan up
inside = np.zeros_like(uu, dtype=bool)
e = path[-1]
_rise = [(e[0] + d, e[1] + 0.12 * d * d) for d in np.linspace(0, 40, 41)]     # gradual rise past arm end (tangent to arm)
poly = path + _rise[1:] + [(200, 200), (200, -60), (path[0][0], -60)]
for i in range(len(poly)):
    (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
    inside ^= ((y0 > vv) != (y1 > vv)) & (uu < (x1 - x0) * (vv - y0) / (y1 - y0 + 1e-12) + x0)
H = np.where(inside, H, 0)
arm(path, 5.0, 2.6, 4.6, 2.6, split=t1_, k_blend=5.0)                          # arm ridge; smooth-union at bend = gradual inside curve
PEGS = [tuple(path_at(t)[0]) for t in (0.16, 0.4, 0.6, 0.77)]                    # (u, v) peg centers (on arm)

# ---------------- heightfield -> solid ----------------
H = np.where(H > 0, H * HSCALE, 0)
mask = H > 0.05
k = (TIP_X - WING_CLR_R) / (uu[mask].max() - WING_CLR_R) if FEATHERS else K_ARM_ONLY   # stretch so tip lands at 3.5"
if DEBUG: print('k', k)
X = WING_CLR_R + (uu - WING_CLR_R) * k
def xmap(u): return WING_CLR_R + (u - WING_CLR_R) * k

cells = mask[:-1, :-1] & mask[1:, :-1] & mask[:-1, 1:] & mask[1:, 1:]
used = np.zeros_like(mask)
used[:-1, :-1] |= cells; used[1:, :-1] |= cells; used[:-1, 1:] |= cells; used[1:, 1:] |= cells
bm = bmesh.new(); verts = {}
for j, i in zip(*np.nonzero(used)):              # top = relief (y = -H), bottom past split plane (cut flat later)
    verts[(0, j, i)] = bm.verts.new((X[j, i], -H[j, i], vv[j, i] + CONN_Z))
    verts[(1, j, i)] = bm.verts.new((X[j, i], 0.4, vv[j, i] + CONN_Z))
for j, i in zip(*np.nonzero(cells)):
    a, b, cc, dd = (j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)
    bm.faces.new([verts[(0,) + q] for q in (a, b, cc, dd)])
    bm.faces.new([verts[(1,) + q] for q in (dd, cc, b, a)])
cp = np.pad(cells, 1)
for j, i in zip(*np.nonzero(cells)):             # boundary walls
    for (dj, di), (k0, k1) in [((-1, 0), ((j, i), (j, i + 1))), ((0, 1), ((j, i + 1), (j + 1, i + 1))),
                                ((1, 0), ((j + 1, i + 1), (j + 1, i))), ((0, -1), ((j + 1, i), (j, i)))]:
        if not cp[j + dj + 1, i + di + 1]:
            bm.faces.new([verts[(0,) + k1], verts[(0,) + k0], verts[(1,) + k0], verts[(1,) + k1]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
half = link("_wing_half", bm, c)
rm = half.modifiers.new("vox", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.18; rm.adaptivity = 0
bpy.context.view_layer.objects.active = half; bpy.ops.object.modifier_apply(modifier=rm.name)
half.data.transform(Matrix.Translation((0.0071, 0.0113, 0.0091)))   # off voxel grid -> no coplanar faces w/ cutters
if DEBUG: print('remesh', check(half))

def cut_with(o, bm_, op='DIFFERENCE'):
    t = link("_tmp", bm_, c); boolean(o, t, op); wipe("_tmp")
    if DEBUG: print(op, check(o))

# side-insert interface: body cut to connector surface + ARM_GAP (arm end hugs ball), round peg into side socket
env = link("_env", revolve([(r + ARM_GAP if r > 0 else 0.0, z) for r, z in conn_outer_prof()] + [(0, CONN_BOT)], seg=192, z0=CONN_Z), c)
boolean(half, env, 'DIFFERENCE'); wipe("_env")
pbm = revolve([(0, 0), (ARM_PEG_R - 0.5, 0), (ARM_PEG_R, 0.5), (ARM_PEG_R, 26 - ARM_PEG_X0), (0, 26 - ARM_PEG_X0)], seg=64)
bmesh.ops.transform(pbm, matrix=Matrix.Translation((ARM_PEG_X0, 0, CONN_Z + ARM_Z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(math.pi / 64, 4, 'Z'), verts=pbm.verts)   # half-step: no verts on y 0
cut_with(half, pbm, 'UNION')                     # peg runs from socket bottom out into the arm (split by flatten cut)
if DEBUG: print('interface', check(half))
MIR_Y, MIR_X = Matrix.Scale(-1, 4, (0, 1, 0)), Matrix.Scale(-1, 4, (1, 0, 0))
back_me = half.data.copy(); back_me.transform(MIR_Y); back_me.flip_normals()
back = bpy.data.objects.new("_back", back_me); c.objects.link(back)
front = half
for o, sgn in ((front, 1), (back, -1)):          # flatten inner face at y 0, then peg pockets
    cut_with(o, prism([(0, 0), (200, 0), (200, 50 * sgn), (0, 50 * sgn)][::sgn], CONN_Z - 100, CONN_Z + 100))
    for u, v in PEGS:
        x, s_ = xmap(u) + 0.0049, PEG / 2 + PEG_CLR + 0.0031
        cut_with(o, prism([(x - s_, -POCKET_D * sgn), (x + s_, -POCKET_D * sgn), (x + s_, sgn), (x - s_, sgn)][::sgn],
                          CONN_Z + v - s_, CONN_Z + v + s_))

def finish(o, name):
    bm_ = bmesh.new(); bm_.from_mesh(o.data)                  # close tiny boolean holes at thin feather tips
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=0.002)
    bmesh.ops.holes_fill(bm_, edges=[e for e in bm_.edges if e.is_boundary], sides=64)
    bv = list({v for e in bm_.edges if e.is_boundary for v in e.verts})            # collinear sliver holes: weld
    if bv: bmesh.ops.remove_doubles(bm_, verts=bv, dist=0.1)
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces); bm_.to_mesh(o.data); bm_.free()
    wipe(name); o.name = o.data.name = name; o.color = GOLD; return o
out = [finish(front, "Wing_R_Front"), finish(back, "Wing_R_Back")]
for o, name in [(out[0], "Wing_L_Front"), (out[1], "Wing_L_Back")]:
    me = o.data.copy(); me.transform(MIR_X); me.flip_normals()
    wipe(name); n_ = bpy.data.objects.new(name, me); me.name = name; c.objects.link(n_); n_.color = GOLD; out.append(n_)

# alignment pegs (printed separately), shown in place
s_ = PEG / 2 - 0.05
for side in (1, -1):
    for i, (u, v) in enumerate(PEGS):
        x = side * xmap(u)
        bmp = prism([(x - s_, -POCKET_D + 0.2), (x + s_, -POCKET_D + 0.2), (x + s_, POCKET_D - 0.2), (x - s_, POCKET_D - 0.2)],
                    CONN_Z + v - s_, CONN_Z + v + s_)
        link(f"WingPeg_{'R' if side > 0 else 'L'}{i + 1}", bmp, c, (0.9, 0.3, 0.3, 1))
for o in out: print(check(o))
print("min half thickness at pegs:", [round(float(H[int(round((v - V0) / RES)), int(round((u - U0) / RES))]), 2) for u, v in PEGS])
