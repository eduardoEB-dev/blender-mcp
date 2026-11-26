# Remix step 6: belly bulge (front z ~33-56) deleted by user (both sides) -> refill "rounded down, not extruded":
#  1) per x column: Hermite curve top edge -> bottom edge, end tangents = continuation of surrounding surface (BFS rings),
#     scaled TAN (<1 = less outward bulge than old belly)
#  2) holefill topology (rings + biharmonic, converged) -> each patch vertex snapped onto its column curve (yz-plane nearest),
#     faded to plain biharmonic near hole side ends (|x| > SIDE).  Works on edit mesh if open.
import bmesh, time
import numpy as np
from mathutils import Vector
exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\holefill.py", encoding="utf-8").read())
TAN = globals().get("TAN", 0.7)
DEPTH = 6                           # BFS rings used for tangent direction
SIDE, SIDE_FADE = 25.0, 3.0
INSET = 15.0                        # radial projection center: this far behind column chord midpoint
COL_SMOOTH = 12                     # [1 2 1] passes over column data (0.5 mm spacing)
RELAX = 12                          # final smooth_vert passes on patch
SEAM_RINGS, SEAM_IT = 5, 15         # seam band width (edge rings each side) / smoothing passes
APPLY = globals().get("APPLY", True)
_cg0 = _cg


def _cg(H, b, x0):                                                  # big patch: default 4000 it didn't converge (patch sagged in)
    return _cg0(H, b, x0, iters=80000, tol=1e-6)


def herm(p0, m0, p1, m1, t):
    h00, h10, h01, h11 = 2*t**3 - 3*t**2 + 1, t**3 - 2*t**2 + t, -2*t**3 + 3*t**2, t**3 - t**2
    return p0 * h00 + m0 * h10 + p1 * h01 + m1 * h11


o = bpy.data.objects["Remix"]; edit = o.mode == 'EDIT'
bm = bmesh.from_edit_mesh(o.data) if edit else (lambda b: (b.from_mesh(o.data), b)[1])(bmesh.new())
wire = [e for e in bm.edges if not e.link_faces]                    # leftovers of face delete
bmesh.ops.delete(bm, geom=wire, context='EDGES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context='VERTS')
L = max(boundary_loops(bm), key=len); lset = set(L)
zmid = sum(v.co.z for v in L) / len(L)


def tangent(v):                                                     # outward continuation of surrounding surface at boundary vert
    seen = {v}; front = {v}
    last = front
    for _ in range(DEPTH):
        front = {e.other_vert(u) for u in front for e in u.link_edges} - seen - lset; seen |= front
        if not front: break
        last = front
    if last == {v}: return None
    c = sum((u.co for u in last), Vector()) / len(last)
    return (v.co - c).normalized()


cols = {}                                                           # x -> (T, dT, B, dB)
for xi in np.arange(-SIDE - 2, SIDE + 2.01, 0.5):
    near = [v for v in L if abs(v.co.x - xi) < 0.6]
    top = [v for v in near if v.co.z > zmid]; bot = [v for v in near if v.co.z < zmid]
    if not top or not bot: continue
    t = max(top, key=lambda v: v.co.z); b = min(bot, key=lambda v: v.co.z)
    dt, db = tangent(t), tangent(b)
    if dt and db: cols[round(float(xi), 2)] = (t.co.copy(), dt, b.co.copy(), db)


_k = sorted(cols); _A = np.array([[c for vec in cols[k] for c in vec] for k in _k])   # (n, 12): T, dT, B, dB
for _ in range(COL_SMOOTH):                                         # boundary picks / tangents noisy per column -> stripes; smooth across x
    _A[1:-1] = (_A[:-2] + 2 * _A[1:-1] + _A[2:]) / 4
for k, r in zip(_k, _A):
    cols[k] = (Vector(r[0:3]), Vector(r[3:6]).normalized(), Vector(r[6:9]), Vector(r[9:12]).normalized())


def curve(xi, n=60):
    T, dT, B, dB = cols[xi]; ch = (T - B).length * TAN
    return [herm(T, dT * ch, B, -dB * ch, k / n) for k in range(n + 1)]


c0 = curve(0.0, 10)
print("x0 curve (y,z)", [(round(p.y, 1), round(p.z, 1)) for p in c0])
if APPLY:
    f = fill_loop(bm, L, spacing=0.4, rings=2)
    new = {v for fc in f for v in fc.verts} - lset
    # radial projection in yz from a center behind each column (keeps vertex order -> no folds / quantized stripes)
    xs = np.array(sorted(cols)); C = {}
    for x in xs:
        T, _, B, _ = cols[x]; cy, cz = (T.y + B.y) / 2 + INSET, (T.z + B.z) / 2
        P = np.array([p[:] for p in curve(x, 400)])
        ang = np.arctan2(P[:, 2] - cz, P[:, 1] - cy); rad = np.hypot(P[:, 2] - cz, P[:, 1] - cy)
        o_ = np.argsort(ang); C[x] = (cy, cz, ang[o_], rad[o_])

    def radial(x, y, z):
        i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)); w = (x - xs[i]) / (xs[i + 1] - xs[i])
        out = []
        for c in (C[xs[i]], C[xs[i + 1]]):
            cy, cz, ang, rad = c; a_ = np.arctan2(z - cz, y - cy)
            out.append((cy, cz, a_, np.interp(a_, ang, rad)))
        cy = out[0][0] * (1 - w) + out[1][0] * w; cz = out[0][1] * (1 - w) + out[1][1] * w
        r = out[0][3] * (1 - w) + out[1][3] * w; a_ = np.arctan2(z - cz, y - cy)
        return Vector((x, cy + r * np.cos(a_), cz + r * np.sin(a_)))
    for v in new:
        x = v.co.x
        if abs(x) > xs[-1]: continue
        tgt = radial(x, v.co.y, v.co.z)
        a = min(max((SIDE + SIDE_FADE - abs(x)) / SIDE_FADE, 0.0), 1.0); a = a * a * (3 - 2 * a)
        v.co = v.co.lerp(tgt, a)
    for _ in range(RELAX):
        bmesh.ops.smooth_vert(bm, verts=list(new), factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    band = set(lset); front = set(lset)                             # seam band both sides (user's delete edge was stair-stepped)
    for _ in range(SEAM_RINGS):
        front = {e.other_vert(u) for u in front for e in u.link_edges} - band; band |= front
    for _ in range(SEAM_IT):
        bmesh.ops.smooth_vert(bm, verts=list(band), factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    print("filled", len(f), "boundary", sum(1 for e in bm.edges if e.is_boundary), "non-manifold", sum(1 for e in bm.edges if not e.is_manifold))
    if edit: bmesh.update_edit_mesh(o.data)
    else: bm.to_mesh(o.data); bm.free()
