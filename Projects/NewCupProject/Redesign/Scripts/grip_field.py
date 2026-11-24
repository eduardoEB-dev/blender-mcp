"""Grip panel heightfield (system python: numpy + shapely + scipy).

Remodel of the user's BLU grip panels (measured 2026-10-27 from
New_Cup_Solid_Half_BLU.blend): tapered recessed panel 1.0 deep, 5 ribs,
pointy-top hex texture. Cup_v3 layout (rev 2026-10-28):
  - same arc angles as the original, cut edge z_bot..z_top on the new radius
  - 6 equal band floors (ribs re-spaced); hex like the BLU design: one
    continuous grid (2.63 cells) under all bands, filling each band floor
    right up to the crease under the rib above, partial cells at the top,
    bottom and sides (2026-10-28)
  - edge slope: sides 2.6 (front) .. 1.5 (back), top/bottom 2.0, R1 blends
    at the wall and floor; ribs rounded ~R0.5
  - every down-facing slope <= 45 deg (checked in __main__)
Angles: 0 = front (-Y, spigot), 90 = +X. Panel A is on +X; panel B = mirror X.

Output npz: s (arc mm, 0 = panel centre), z (mm), depth[z, s] (mm into wall,
negative outside the outline so the cutter crosses the body at `cross_deg`).

usage: python grip_field.py <params.json> <out.npz>   (also writes <out>.json)
"""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box
from scipy import ndimage

# measured on the old body (degrees, old z) -- outline shape only
OUT_TOP = 106.2
OUT_BOT = 22.1
TL, TR = 51.5, 146.5             # edge angles at old z = 106
L_TAPER, R_TAPER = 9.5, 5.75      # deg change from old z=106 to z=41

DEFAULTS = dict(
    R=41.0, z_bot=20.0, z_top=99.5,
    depth=1.0, ew_front=2.6, ew_back=1.5, ew_tb=2.0,
    r_bot=15.0, r_top=2.0, wall_blend=1.0, cross_deg=10.0,
    n_ribs=5, rib_depth=0.1, rib_flat=0.9, rib_low=1.0, rib_up=0.5, rib_sigma=0.2,
    blend_sigma=0.2,
    hex_w=2.63, rows=4, groove_w=0.7, groove_d=0.2, hex_margin=0.6, fade=0.5,
    floor_tol=0.02, ew_sigma=1.0,
    final_sigma=0.06, res=0.1, margin=2.0,
)
SQ3 = math.sqrt(3.0)


def edge_angles(z_old):
    t = (106.0 - z_old) / 65.0
    return TL + L_TAPER * t, TR - R_TAPER * t


def outline(p):
    """Panel cut-edge polygon in unrolled mm (s, z)."""
    R = p["R"]
    ac = 0.5 * (TL + TR)
    to_s = lambda a: math.radians(a - ac) * R
    lt, rt = edge_angles(OUT_TOP)
    lb, rb = edge_angles(OUT_BOT)
    zb, zt = p["z_bot"], p["z_top"]
    quad = Polygon([(to_s(lb), zb), (to_s(rb), zb), (to_s(rt), zt), (to_s(lt), zt)])
    rb_ = quad.buffer(-p["r_bot"]).buffer(p["r_bot"])
    rt_ = quad.buffer(-p["r_top"]).buffer(p["r_top"])
    zmid = 0.5 * (zb + zt)
    minx, miny, maxx, maxy = quad.bounds
    top = rt_.intersection(box(minx - 5, zmid, maxx + 5, maxy + 5))
    return rb_.union(top).buffer(0), ac


def edge_depth(e, ew, p):
    """Depth vs inward distance e: crosses the wall at cross_deg, R blend to
    slope D/ew, straight, R blend to the floor D. Returns (depth, reach)."""
    D, Rf = p["depth"], p["wall_blend"]
    s0 = math.tan(math.radians(p["cross_deg"]))
    s = D / ew
    t1, t2 = (s - s0) * Rf, s * Rf
    d1 = t1 * (s + s0) / 2
    L = (D - d1 - s * t2 / 2) / s
    u = e - t1 - L
    d = np.where(e < 0, s0 * e,
        np.where(e < t1, s0 * e + (s - s0) * e**2 / (2 * t1),
        np.where(e < t1 + L, d1 + s * (e - t1),
        np.where(e < t1 + L + t2, d1 + s * L + s * u - s * u**2 / (2 * t2), D))))
    return np.maximum(d, -0.3), t1 + L + t2


def rib_profile(p, du=0.01):
    """Blurred 1-D rib raise; returns (u, raise, lower reach, upper reach)."""
    top = p["depth"] - p["rib_depth"]
    f, lo, up = p["rib_flat"], p["rib_low"], p["rib_up"]
    u = np.arange(-6, 6 + du / 2, du)
    r = np.interp(u, [-f - lo, -f, f, f + up], [0, top, top, 0], left=0, right=0)
    r = ndimage.gaussian_filter1d(r, p["rib_sigma"] / du)
    nz = u[r > p["floor_tol"]]
    return u, r, -nz[0], nz[-1]


def lattice(x, y, w):
    """Nearest pointy-top hex centre (axial q, r), distance to its edge, and the
    axial offset of the neighbour across the nearest edge."""
    size = w / SQ3
    qf = (SQ3 / 3 * x - y / 3) / size
    rf = (2 / 3 * y) / size
    cx, cz = qf, rf
    cy = -cx - cz
    rx, ry, rz = np.round(cx), np.round(cy), np.round(cz)
    dx, dy, dz = abs(rx - cx), abs(ry - cy), abs(rz - cz)
    fx = (dx > dy) & (dx > dz)
    fy = ~fx & (dy > dz)
    rx = np.where(fx, -ry - rz, rx)
    ry = np.where(fy, -rx - rz, ry)
    rz = np.where(~fx & ~fy, -rx - ry, rz)
    q, r = rx.astype(int), rz.astype(int)
    vx = x - w * (q + r / 2)
    vy = y - 1.5 * size * r
    proj = np.stack([vx, 0.5 * vx + SQ3 / 2 * vy, -0.5 * vx + SQ3 / 2 * vy])
    k = np.abs(proj).argmax(0)
    sg = np.sign(np.take_along_axis(proj, k[None], 0)[0]).astype(int)
    nbr = np.array([[1, 0], [0, 1], [-1, 1]])[k] * sg[..., None]
    return q, r, w / 2 - np.abs(proj).max(0), nbr


def build(p):
    poly, ac = outline(p)
    minx, miny, maxx, maxy = poly.bounds
    m, res = p["margin"], p["res"]
    s = np.arange(minx - m, maxx + m + 1e-9, res)
    z = np.arange(miny - m, maxy + m + 1e-9, res)
    S, Z = np.meshgrid(s, z)
    e = shapely.distance(poly.exterior, shapely.points(S.ravel(), Z.ravel())).reshape(S.shape)
    inside = shapely.contains_xy(poly, S.ravel(), Z.ravel()).reshape(S.shape)
    e = np.where(inside, e, -e)
    D = p["depth"]

    # edge slope width: side edges front..back, top/bottom edges ew_tb
    gz, gs = np.gradient(e, res)
    ws = gs**2 / (gs**2 + gz**2 + 1e-12)
    half = 0.5 * (maxx - minx)
    ew_side = p["ew_back"] + (p["ew_front"] - p["ew_back"]) * np.clip(-S / half, 0, 1)
    ew = ndimage.gaussian_filter(ws * ew_side + (1 - ws) * p["ew_tb"], p["ew_sigma"] / res)
    edge, _ = edge_depth(e, ew, p)
    _, reach_tb = edge_depth(np.array([10.0]), p["ew_tb"], p)

    # ribs re-spaced for equal band floors
    u, rp, a_lo, a_up = rib_profile(p)
    n = p["n_ribs"]
    f0, f1 = p["z_bot"] + reach_tb, p["z_top"] - reach_tb
    hb = (f1 - f0 - n * (a_lo + a_up)) / (n + 1)
    ribs = [f0 + i * hb + (i - 1) * (a_lo + a_up) + a_lo for i in range(1, n + 1)]
    bands = [(f0, ribs[0] - a_lo)] + [(ribs[i] + a_up, ribs[i + 1] - a_lo)
             for i in range(n - 1)] + [(ribs[-1] + a_up, f1)]
    rib = np.zeros_like(Z)
    for zc in ribs:
        rib = np.maximum(rib, np.interp(Z - zc, u, rp, left=0, right=0))
    base = np.minimum(edge, D - rib)
    base = ndimage.gaussian_filter(base, p["blend_sigma"] / res)   # round junctions

    # hex: one continuous grid under all bands (ribs cut through rows),
    # fills each band floor up to the crease, partial cells allowed
    floor = base >= D - p["floor_tol"]
    w, gw, gd = p["hex_w"], p["groove_w"], p["groove_d"]
    size = w / SQ3
    groove = np.zeros_like(base)
    cells_info = []
    for lo, hi in bands:
        lo, hi = float(lo), float(hi)
        y0 = f0                                   # same grid for every band
        cells_info.append(dict(band=(round(lo, 3), round(hi, 3)), floor_h=round(hi - lo, 3),
                               rows=round((hi - lo) / (1.5 * size) + 1, 2)))
        # groove = max over the 7 nearby cells of a V centred on that cell's
        # boundary (hex-norm distance -> continuous, slope <= gd/(gw/2))
        jz = (z > lo - 1) & (z < hi + 1)
        x, y = S[jz], Z[jz] - y0
        q, r, _, _ = lattice(x, y, w)
        g = np.zeros_like(x)
        for dq, dr in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (-1, 1), (1, -1)):
            cq, cr = q + dq, r + dr
            vx, vy = x - w * (cq + cr / 2), y - 1.5 * size * cr
            h = np.maximum.reduce([abs(vx), abs(0.5 * vx + SQ3 / 2 * vy),
                                   abs(-0.5 * vx + SQ3 / 2 * vy)])
            g = np.maximum(g, gd * np.clip(1 - np.abs(h - w / 2) / (gw / 2), 0, 1))
        groove[jz] = np.maximum(groove[jz], g)

    # fade the grooves in going DOWN from the crease (no down-facing step)
    dz = z[1] - z[0]
    above = np.zeros_like(base)
    run = np.zeros(len(s))
    for j in range(len(z) - 1, -1, -1):
        run = np.where(floor[j], run + dz, 0.0)
        above[j] = run
    mask = floor * np.clip(above / p["fade"], 0, 1)
    depth = base + groove * mask
    depth = ndimage.gaussian_filter(depth, p["final_sigma"] / res)
    layout = dict(ribs=[round(float(v), 3) for v in ribs],
                  rib_pitch=round(float(ribs[1] - ribs[0]), 3),
                  rib_reach=(round(float(a_lo), 3), round(float(a_up), 3)), bands=cells_info,
                  hex_w=w, row_pitch=round(1.5 * size, 3),
                  edge_reach_tb=round(float(reach_tb), 3))
    return s, z, depth, ac, poly, layout


if __name__ == "__main__":
    p = dict(DEFAULTS)
    p.update(json.load(open(sys.argv[1])))
    s, z, depth, ac, poly, layout = build(p)
    sl = (depth[:-1] - depth[1:]) / (z[1] - z[0])     # down-facing slope
    layout["max_down_slope_deg"] = round(math.degrees(math.atan(sl.max())), 2)
    np.savez_compressed(sys.argv[2], s=s, z=z, depth=depth, ac=ac, R=p["R"],
                        outline=np.array(poly.exterior.coords))
    json.dump(dict(params=p, layout=layout), open(sys.argv[2][:-4] + ".json", "w"), indent=1)
    print(f"grid {len(s)}x{len(z)} depth {depth.min():.2f}..{depth.max():.2f}")
    print(json.dumps(layout, indent=1))
