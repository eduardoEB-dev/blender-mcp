"""Front spigot recess heightfield (system python: numpy + shapely + scipy).

Arch recess like the jug (NewCupFront.png / NewCupSide.jpeg):
  - front: tall arch, open at the bottom; straight sides flaring toward the
    bed, rounded top (R12+ corners, no flat hood).
  - depth (like the v2 BLU recess): flat 4.25 inside an inner arch (top
    z 27, down to z 20 at the sides, spigot hole inside it); between the
    inner arch and the outline a sloped hood runs out to the wall.
  - R1.5 soft edge all round; every down-facing slope <= 45 deg (edge slope
    limited by edge direction + a top-down limiter; checked below).
Output npz in grip_build.build_cutter format (s = arc mm at R from the front
centre, ac = 0), plus <out>.json with the layout and checks.

usage: python recess_field.py <out.npz> [W_TOP=.. W_BED=.. ...]
"""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon
from scipy import ndimage
import grip_field as G

R = 41.0
CAV_R, FLOOR_Z, FLOOR_FILLET = 33.75, 4.0, 1.0
FOOT_CORNER_Z, FOOT_R = 2.0, 4.0        # body foot: R4 round + 45 deg to the bed

W_TOP = 29.8            # chord at the top of the straight sides (5 deg taper, like v2)
W_BED = 32.0            # chord where the side lines reach the bed (user: 32)
Z_TOP = 25.5            # arch top on the wall (user-picked, z ~25.4)
CORNER = 13.0           # top corner radius (unrolled, at the OD)
DEPTH = 4.25            # flat back face inside the inner arch (spigot hole)
IN_TOP, IN_SIDE = 21.0, (12.0, 15.5)   # inner arch: top z / (half arc, z) where it meets the sides
BEND = 1.5              # blur (mm) rounding the bend at the inner arch
EDGE_R = 1.5            # soft edge round
P_WALL, P_TOP = 3.0, 0.85               # wall slope (72 deg) / limit for ceilings
K_BACK = 0.6            # smooth-min width, wall -> back face
WALL_MIN = 3.0
CROSS = math.tan(math.radians(10.0))
RES, Z0, Z1, S_MAX = 0.1, -3.05, 46.0, 30.0   # rows off z = 0: none coplanar with the bed
SOCKET_Z = 10.5


def fillet_polyline(pts, n_arc=24):
    """pts: [(x, y, radius)] -> rounded polyline [(x, y)] (true arcs)."""
    out = [pts[0][:2]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = (np.array(pts[k][:2], float) for k in (i - 1, i, i + 1))
        rad = pts[i][2]
        if rad <= 0:
            out.append(tuple(p1))
            continue
        a = (p0 - p1) / np.linalg.norm(p0 - p1)
        b = (p2 - p1) / np.linalg.norm(p2 - p1)
        ang = math.acos(np.clip(a @ b, -1, 1))
        t = rad / math.tan(ang / 2)
        bis = (a + b) / np.linalg.norm(a + b)
        c = p1 + bis * (rad / math.sin(ang / 2))
        ta, tb = p1 + a * t, p1 + b * t
        a0 = math.atan2(*(ta - c)[::-1])
        a1 = math.atan2(*(tb - c)[::-1])
        da = (a1 - a0 + math.pi) % math.tau - math.pi
        for k in range(n_arc + 1):
            aa = a0 + da * k / n_arc
            out.append((c[0] + rad * math.cos(aa), c[1] + rad * math.sin(aa)))
    out.append(pts[-1][:2])
    return np.array(out)


def table(poly_pts, x):
    """Rounded polyline (monotonic in x) sampled at x."""
    p = fillet_polyline(poly_pts)
    order = np.argsort(p[:, 0])
    return np.interp(x, p[order, 0], p[order, 1])


def arc(chord):
    return R * math.asin(chord / 2 / R)


def outline():
    """Arch polygon (unrolled): flared straight sides, rounded top corners.
    W_TOP is the chord where the side meets the corner round."""
    ub, ut = arc(W_BED), arc(W_TOP)
    zt = Z_TOP - CORNER
    for _ in range(30):                       # tangent height of the corner on the side
        lam = math.atan((ub - ut) / zt)
        zt = Z_TOP - CORNER + CORNER * math.sin(lam)
    u_top = ub - Z_TOP * math.tan(lam)         # side line meets z = Z_TOP
    pts = [(ub + 12 * math.tan(lam), -12.0, 0), (u_top, Z_TOP, CORNER),
           (-u_top, Z_TOP, CORNER), (-ub - 12 * math.tan(lam), -12.0, 0)]
    q = Polygon(fillet_polyline(pts, n_arc=64))
    t = CORNER * math.tan((math.pi / 2 + lam) / 2)
    info = dict(w_top=W_TOP, w_bed=W_BED, flare_deg=round(math.degrees(lam), 2),
                straight_top_z=round(zt, 2), top_z=Z_TOP, corner_r=CORNER,
                flat_top=round(max(0.0, 2 * (u_top - t)), 2))
    return q, info


def inner_arch():
    """Circular arch through (0, IN_TOP) and (+-IN_SIDE), open downward."""
    sx, sz = IN_SIDE
    c = (sx * sx + sz * sz - IN_TOP**2) / (2 * (sz - IN_TOP))
    rc = IN_TOP - c
    ss = np.linspace(-rc, rc, 241)
    top = np.c_[ss, c + np.sqrt(np.maximum(rc * rc - ss * ss, 0))]
    return Polygon(np.r_[top, [(rc, -20.0), (-rc, -20.0)]])


def back_depth(S, Z, e):
    """Back face: DEPTH inside the inner arch, hood ramp from there out to
    the outline (t = share of the way from the inner arch to the outline,
    e = inward distance to the outline)."""
    di = shapely.distance(inner_arch(), shapely.points(S.ravel(), Z.ravel())).reshape(S.shape)
    t = np.clip(di / np.maximum(di + np.maximum(e, 0), 1e-6), 0, 1)
    back = ndimage.gaussian_filter(DEPTH * (1 - t), BEND / RES)
    return back, dict(depth=DEPTH, inner_top=IN_TOP, inner_side=IN_SIDE)


def cavity_dist(r, z):
    """2-D distance (r, z) from points outside the can cavity to the cavity."""
    cr, cz = CAV_R - FLOOR_FILLET, FLOOR_Z + FLOOR_FILLET
    d_side = np.where(z >= cz, r - CAV_R, np.inf)
    d_floor = np.where(r <= cr, FLOOR_Z - z, np.inf)
    d_corner = np.hypot(r - cr, z - cz) - FLOOR_FILLET
    d_corner = np.where((r > cr) & (z < cz), d_corner, np.inf)
    d = np.minimum(np.minimum(d_side, d_floor), d_corner)
    inside = (z >= FLOOR_Z) & (r <= CAV_R) & ~((r > cr) & (z < cz) & (d_corner > 0))
    return np.where(inside, -1.0, d)


def edge_tables(e):
    """Edge depth vs inward distance e for edge directions beta 0..90 deg
    (0 = ceiling, 90 = side). Slope p keeps down-facing slopes <= 45 deg:
    p^2 cos(2 beta) <= 1 -> p = P_TOP / sqrt(cos 2 beta), capped at P_WALL."""
    tabs = []
    for b in range(91):
        c2 = math.cos(2 * math.radians(b))
        p = P_WALL if c2 <= (P_TOP / P_WALL) ** 2 else min(P_WALL, P_TOP / math.sqrt(c2))
        tabs.append(table([(-8.0, -8.0 * CROSS, 0), (0.0, 0.0, EDGE_R), (20.0 / p, 20.0, 0)], e))
    return np.array(tabs)


def limit_down(depth, margin=0.97, iters=30):
    """Cap downward depth growth at the 45 deg bound |h_z| <= sqrt(1 + h_s^2),
    sweeping each column top-down; only removes cut."""
    d = depth.copy()
    for _ in range(iters):
        hs = np.gradient(d, RES, axis=1)
        lim = margin * np.sqrt(1 + hs**2) * RES
        prev = d.copy()
        for k in range(d.shape[0] - 2, -1, -1):
            d[k] = np.minimum(d[k], d[k + 1] + lim[k])
        if np.abs(prev - d).max() < 1e-4:
            break
    return d


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def body_inset(z):
    """R - body surface radius on the outer profile (foot)."""
    return table([(-10, 2.0 + 10, 0), (0.0, 2.0, 0), (FOOT_CORNER_Z, 0.0, FOOT_R), (80.0, 0.0, 0)], z)


def build():
    q, info = outline()
    s = np.arange(-S_MAX, S_MAX + 1e-9, RES)
    z = np.arange(Z0, Z1 + 1e-9, RES)
    S, Z = np.meshgrid(s, z)
    e = shapely.distance(q.exterior, shapely.points(S.ravel(), Z.ravel())).reshape(S.shape)
    inside = shapely.contains_xy(q, S.ravel(), Z.ravel()).reshape(S.shape)
    e = np.where(inside, e, -e)
    ez, es = np.gradient(ndimage.gaussian_filter(e, 2.0), RES)
    beta = np.clip(np.degrees(np.arctan2(np.abs(es), -ez)), 0, 90)

    de = 0.01
    eg = np.arange(-8.0, 12.0 + de / 2, de)
    T = edge_tables(eg)
    fb = np.clip(beta, 0, 89.999)
    b0 = fb.astype(int)
    fr = fb - b0
    ie = np.clip((e - eg[0]) / de, 0, len(eg) - 1.001)
    i0 = ie.astype(int)
    fe = ie - i0

    def look(b):
        return T[b, i0] * (1 - fe) + T[b, i0 + 1] * fe
    edge = look(b0) * (1 - fr) + look(b0 + 1) * fr

    back, coef = back_depth(S, Z, e)
    depth = smin(edge, back, K_BACK)
    depth = np.maximum(depth, -0.3)
    for sigma in (2.0, 1.0):
        depth = limit_down(depth)
        depth = np.maximum(ndimage.gaussian_filter(depth, sigma), -0.3)
    depth = limit_down(depth)

    # ---- checks ----
    hz, hs = np.gradient(depth, RES)
    rr = R - depth
    hs_true = hs * R / rr
    cut = depth > body_inset(Z) + 0.02
    down = np.degrees(np.arctan2(-hz, np.sqrt(1 + hs_true**2)))
    down = np.where(cut & (hz < 0) & (Z > 0), down, -90)
    j = np.unravel_index(np.argmax(down), down.shape)
    wall = np.where(cut, cavity_dist(rr, Z), np.inf)
    jw = np.unravel_index(np.argmin(wall), wall.shape)
    p = dict(G.DEFAULTS, R=R)
    pa, ac = G.outline(p)
    pa = shapely.affinity.translate(pa, xoff=math.radians(ac) * R)
    cutpts = shapely.points(np.abs(S[cut]), Z[cut])
    c = len(s) // 2
    info.update(
        back_depth_pts=coef,
        max_down_slope_deg=round(float(down[j]), 2), at=(round(float(s[j[1]]), 2), round(float(z[j[0]]), 2)),
        min_wall_to_cavity=round(float(wall[jw]), 3), wall_at=(round(float(s[jw[1]]), 2), round(float(z[jw[0]]), 2)),
        min_gap_to_panels=round(float(shapely.distance(pa, cutpts).min()), 2),
        depth_at_socket_centre=round(float(depth[np.argmin(abs(z - SOCKET_Z)), c]), 3),
        centre_profile=[(round(float(zz), 1), round(float(dd), 3)) for zz, dd in zip(z[::10], depth[::10, c])],
        outline=[(round(x, 2), round(y, 2)) for x, y in q.exterior.coords],
    )
    return s, z, depth, info


if __name__ == "__main__":
    for kv in sys.argv[2:]:
        k, v = kv.split("=")
        globals()[k] = float(v)
    s, z, depth, info = build()
    out = sys.argv[1]
    np.savez_compressed(out, s=s, z=z, depth=depth, ac=0.0, R=R)
    json.dump(info, open(out[:-4] + ".json", "w"), indent=1)
    print(json.dumps({k: v for k, v in info.items() if k not in ("outline", "centre_profile")}, indent=1))
