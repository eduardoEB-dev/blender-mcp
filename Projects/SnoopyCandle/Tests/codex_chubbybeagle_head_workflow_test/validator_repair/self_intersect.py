"""self_intersect - find and classify triangle intersections in Blender meshes (mathutils + numpy only).

Added locally 2026-11-22 (not upstream). Verified on Blender 5.1.2.

Classes per triangle pair (world space, evaluated mesh, triangulated via loop_triangles):
  crossing  - the triangles interpenetrate: each passes strictly through the other's plane and the
              overlap is longer than tol. Includes pairs that share ONE vertex (they cross beyond it).
  overlap   - coplanar (within tol) triangles whose interiors overlap: folded / duplicate faces.
  contact   - non-adjacent triangles that only touch (vertex/edge on face, tangent) - not a penetration.
  neighbour - adjacent triangles meeting only at their shared vertex/edge (not counted).
  ambiguous - a pair contains a degenerate triangle or a collapsed weld signature whose
              geometric test did not establish a crossing or overlap.
Pairs sharing an edge are normal neighbours unless they fold onto each other (-> overlap).
Weld IDs use floor-quantized coordinate cells of width `weld`. Close points across a cell boundary can retain distinct IDs.

Modes:
  self (default)           each object against itself
  --against OTHER          objects vs OTHER (mating parts): crossing = interference, contact = touching
Options:
  --center x,y,z --radius r   only triangles with a vertex within r (world units) - for huge meshes
  --tol T                     plane/overlap tolerance; default max(1e-6, 1e-7 * bbox diagonal)
  --weld W                    shared-vertex distance; default = tol
  --new-attr NAME             boolean/int FACE attribute marking new faces -> pairs tagged new-new /
                              new-orig / orig-orig (inherited)
  --max-list N                pairs listed in the JSON (default 50); counts are always complete

CLI:  blender -b f.blend -P self_intersect.py -- --objects Ear [--against Head] [--center ...]
MCP:  import self_intersect; print(self_intersect.run(objects=["Ear"]))

Limits: exact-arithmetic is not used (float64 with tol); results within ~tol of a decision are
classified as contact. Only triangles from loop_triangles are tested (n-gons are triangulated like
Blender does). Speed: Python loop over ~8 candidate pairs per triangle; 14k tris ~10 s - restrict with --center/--radius.
Passing the Teddy Ear.L tests does not prove it correct on every mesh; inspect listed pairs.
"""
import argparse
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

try:
    from _bpyx import argv, emit
except ImportError:  # imported from MCP without sys.path set
    import json

    def argv():
        return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def emit(d):
        print("@@JSON@@" + json.dumps(d, separators=(",", ":"), default=str), flush=True)
        return d


def _mesh_arrays(ob, center=None, radius=None, new_attr=None):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    try:
        me.calc_loop_triangles()
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        M = np.array(ob.matrix_world)
        co = co @ M[:3, :3].T + M[:3, 3]
        nt = len(me.loop_triangles)
        tri = np.empty(nt * 3, dtype=np.int64)
        me.loop_triangles.foreach_get("vertices", tri)
        tri = tri.reshape(-1, 3)
        poly = np.empty(nt, dtype=np.int64)
        me.loop_triangles.foreach_get("polygon_index", poly)
        new = None
        if new_attr:
            a = me.attributes.get(new_attr)
            if a is None or a.domain != "FACE":
                raise ValueError(f"{ob.name}: no FACE attribute '{new_attr}'")
            fv = np.zeros(len(me.polygons), dtype=np.float64)
            a.data.foreach_get("value", fv)
            new = fv[poly] != 0
    finally:
        ev.to_mesh_clear()
    keep = np.ones(len(tri), bool)
    if center is not None:
        near = np.linalg.norm(co - np.asarray(center), axis=1) <= radius
        keep = near[tri].any(1)
    return co, tri[keep], poly[keep], (new[keep] if new is not None else None)


def _weld_ids(co, weld):
    """Map coincident vertices (within weld) to one id."""
    if weld <= 0:
        return np.arange(len(co))
    key = np.floor(co / weld).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    return inv.ravel()


def _plane(t):
    n = np.cross(t[1] - t[0], t[2] - t[0])
    ln = np.linalg.norm(n)
    return (n / ln, t[0]) if ln > 0 else (None, None)


def _interval(t, d, L, P0):
    """Segment of triangle t (signed dists d to the other plane) on line P0 + s*L."""
    pts = []
    for i in range(3):
        j = (i + 1) % 3
        if d[i] == 0:
            pts.append(t[i])
        if (d[i] > 0 and d[j] < 0) or (d[i] < 0 and d[j] > 0):
            pts.append(t[i] + (t[j] - t[i]) * (d[i] / (d[i] - d[j])))
    if not pts:
        return None
    s = [float(np.dot(p - P0, L)) for p in pts]
    return min(s), max(s)


def _tri2d_overlap(a, b, n, tol):
    """Coplanar triangles: interiors overlap by more than tol? (separating axis in 2D)"""
    u = a[1] - a[0]
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    A = np.c_[(a - a[0]) @ u, (a - a[0]) @ v]
    B = np.c_[(b - a[0]) @ u, (b - a[0]) @ v]
    for P in (A, B):
        for i in range(3):
            e = P[(i + 1) % 3] - P[i]
            ax = np.array([-e[1], e[0]])
            ln = np.linalg.norm(ax)
            if ln == 0:
                continue
            ax /= ln
            pa, pb = A @ ax, B @ ax
            if min(pa.max(), pb.max()) - max(pa.min(), pb.min()) <= tol:
                return False
    return True


def classify(a, b, sa, sb, tol):
    collapsed = len(set(sa)) < 3 or len(set(sb)) < 3
    if collapsed:
        # Repeated IDs do not define a vertex-to-vertex correspondence. Test the
        # original coordinates without snapping those vertices to either plane.
        c = _classify(a, b, np.arange(3), np.arange(3, 6), tol)
        return c if c in ("crossing", "overlap") else "ambiguous"
    c = _classify(a, b, sa, sb, tol)
    if c == "contact" and len(set(sa.tolist()) & set(sb.tolist())):
        return "neighbour"  # meet only at their shared vertex
    return c


def _classify(a, b, sa, sb, tol):
    """a, b: (3,3) triangles; sa, sb: welded vertex ids. Returns crossing|overlap|contact|neighbour|none."""
    shared = set(sa.tolist()) & set(sb.tolist())
    k = len(shared)
    na, pa = _plane(a)
    nb, pb = _plane(b)
    if na is None or nb is None:
        return "ambiguous"
    da = (a - pb) @ nb  # a's vertices vs plane b
    db = (b - pa) @ na
    if k == 3:
        if np.any(np.abs(da) > tol) or np.any(np.abs(db) > tol):
            return "ambiguous"
        return "overlap" if _tri2d_overlap(a, b, na, tol) else "ambiguous"
    for i, s in enumerate(sa):
        if s in shared:
            da[i] = 0.0
    for i, s in enumerate(sb):
        if s in shared:
            db[i] = 0.0
    da[np.abs(da) <= tol] = 0.0
    db[np.abs(db) <= tol] = 0.0
    coplanar = not da.any() and not db.any()
    if coplanar:
        if k == 2:  # fold: opposite vertices on the same side of the shared edge
            i = [s for s in shared]
            e0 = a[list(sa).index(i[0])]
            e1 = a[list(sa).index(i[1])]
            ca = a[[j for j in range(3) if sa[j] not in shared][0]]
            cb = b[[j for j in range(3) if sb[j] not in shared][0]]
            ax = np.cross(na, e1 - e0)
            return "overlap" if np.dot(ca - e0, ax) * np.dot(cb - e0, ax) > tol * tol else "neighbour"
        if k == 1:
            v = a[list(sa).index(next(iter(shared)))]
            # shrink both toward the shared vertex's far side: test overlap away from v
            return "overlap" if _tri2d_overlap(a, b, na, tol) and _wedge_overlap(a, b, sa, sb, v, na, tol) else "contact"
        return "overlap" if _tri2d_overlap(a, b, na, tol) else "none"
    if k == 2:
        return "neighbour"  # non-coplanar triangles sharing an edge meet only on that edge
    # strict straddle needed on both sides for penetration
    a_str = (da > 0).any() and (da < 0).any()
    b_str = (db > 0).any() and (db < 0).any()
    if (da > 0).all() or (da < 0).all() or (db > 0).all() or (db < 0).all():
        return "none"
    L = np.cross(na, nb)
    ln = np.linalg.norm(L)
    if ln < 1e-12:
        return "none"
    L /= ln
    if k == 1:
        P0 = a[list(sa).index(next(iter(shared)))]
    else:
        # a point on both planes
        P0 = np.linalg.lstsq(np.array([na, nb, L]), np.array([na @ pa, nb @ pb, 0.0]), rcond=None)[0]
    ia = _interval(a, da, L, P0)
    ib = _interval(b, db, L, P0)
    if ia is None or ib is None:
        return "none"
    if k == 1:  # both intervals contain 0 (the shared vertex); measure overlap away from it
        ia = (min(ia[0], 0.0), max(ia[1], 0.0))
        ib = (min(ib[0], 0.0), max(ib[1], 0.0))
    ov = min(ia[1], ib[1]) - max(ia[0], ib[0])
    if ov <= tol:
        return "contact" if ov >= -tol else "none"
    return "crossing" if (a_str and b_str) else "contact"


def _wedge_overlap(a, b, sa, sb, v, n, tol):
    """Coplanar triangles sharing vertex v: do their angular wedges at v overlap?"""
    def wedge(t, s, sh):
        o = [t[j] for j in range(3) if s[j] != sh]
        u = o[0] - v
        u /= np.linalg.norm(u)
        w = np.cross(n, u)
        ang = [np.arctan2((p - v) @ w, (p - v) @ u) for p in o]
        lo, hi = sorted(ang)
        return lo, hi
    sh = [s for s in sa if s in set(sb.tolist())][0]
    la, ha = wedge(a, sa, sh)
    u0 = [a[j] for j in range(3) if sa[j] != sh][0] - v
    u0 /= np.linalg.norm(u0)
    w0 = np.cross(n, u0)
    angs = sorted(np.arctan2((p - v) @ w0, (p - v) @ u0) for p in [b[j] for j in range(3) if sb[j] != sh])
    lb, hb = angs
    if hb - lb > np.pi:  # wedge b wraps across the u0 axis
        lb, hb = hb, lb + 2 * np.pi
    best = 0.0
    for off in (-2 * np.pi, 0.0, 2 * np.pi):
        best = max(best, min(ha, hb + off) - max(la, lb + off))
    return best > 1e-9


def _check(coA, triA, idA, polyA, newA, coB, triB, idB, polyB, newB, same, tol, max_list):
    if same:
        coB, triB, idB, polyB, newB = coA, triA, idA, polyA, newA
    # Candidates: every B triangle within the bounding radius of each A triangle (a superset of all
    # intersecting pairs). BVHTree.overlap() is NOT used: on one tree it skips pairs sharing a vertex,
    # and its own triangle test missed 5 of 10 shared-vertex crossings on the Teddy Ear.L baseline.
    tB = BVHTree.FromPolygons([tuple(p) for p in coB], triB.tolist(), all_triangles=True)
    points_a = coA[triA]
    points_b = points_a if same else coB[triB]
    lo_b, hi_b = points_b.min(axis=1), points_b.max(axis=1)
    pairs = []
    candidate_count = 0
    for i, P in enumerate(points_a):
        cen = P.mean(0)
        r = float(np.linalg.norm(P - cen, axis=1).max()) + 2 * tol
        candidates = [j for _, _, j, _ in tB.find_nearest_range(Vector(cen.tolist()), r)
                      if not same or j > i]
        candidate_count += len(candidates)
        if candidates:
            js = np.asarray(candidates)
            close = ((hi_b[js] + tol >= P.min(axis=0)) &
                     (lo_b[js] - tol <= P.max(axis=0))).all(axis=1)
            pairs.extend((i, int(j)) for j in js[close])
    counts = {"crossing": 0, "overlap": 0, "contact": 0, "ambiguous": 0}
    tags = {}
    listed = []
    for i, j in pairs:
        sa = idA[triA[i]]
        sb = idB[triB[j]]
        if not same:
            sb = sb + (idA.max() + 1)  # different objects never share vertices
        c = classify(coA[triA[i]], coB[triB[j]], sa, sb, tol)
        if c not in counts:
            continue
        counts[c] += 1
        if c == "contact":
            continue
        tag = None
        if newA is not None:
            nb_ = (newA if same else newB)
            x = int(bool(newA[i])) + (int(bool(nb_[j])) if nb_ is not None else 0)
            tag = ("orig-orig", "new-orig", "new-new")[x]
            tags.setdefault(c, {}).setdefault(tag, 0)
            tags[c][tag] += 1
        if len(listed) < max_list:
            shared = len(set(sa.tolist()) & set(sb.tolist()))
            listed.append({"class": c, "tri": [int(i), int(j)], "poly": [int(polyA[i]), int((polyA if same else polyB)[j])],
                           "shared_verts": shared, "at": np.round(coA[triA[i]].mean(0), 4).tolist(),
                           **({"tag": tag} if tag else {})})
    def degenerate_count(points):
        normals = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
        return int(np.count_nonzero(~normals.any(axis=1)))

    def collapsed_count(ids, triangles):
        welded = np.sort(ids[triangles], axis=1)
        return int(np.count_nonzero((welded[:, 1:] == welded[:, :-1]).any(axis=1)))

    degenerate = degenerate_count(points_a)
    collapsed = collapsed_count(idA, triA)
    if not same:
        degenerate += degenerate_count(points_b)
        collapsed += collapsed_count(idB, triB)
    return {"candidate_pairs": candidate_count, "classified_pairs": len(pairs), **counts,
            "degenerate_triangles": degenerate, "weld_collapsed_triangles": collapsed,
            **({"by_tag": tags} if tags else {}), "pairs": listed}


def run(objects=None, against=None, center=None, radius=None, tol=None, weld=None, new_attr=None, max_list=50):
    obs = [bpy.data.objects[n] for n in (objects or [])] or [o for o in bpy.context.selected_objects if o.type == "MESH"]
    if not obs:
        return emit({"ok": False, "error": "no mesh objects given/selected"})
    res = {"ok": True, "tool": "self_intersect", "blender": bpy.app.version_string, "results": {}}
    other = None
    if against:
        other = _mesh_arrays(bpy.data.objects[against], center, radius, new_attr)
    for ob in obs:
        co, tri, poly, new = _mesh_arrays(ob, center, radius, new_attr)
        if len(tri) == 0:
            res["results"][ob.name] = {"triangles": 0}
            continue
        diag = float(np.linalg.norm(co.max(0) - co.min(0)))
        t = tol if tol is not None else max(1e-6, 1e-7 * diag)
        w = weld if weld is not None else t
        ids = _weld_ids(co, w)
        if other is None:
            r = _check(co, tri, ids, poly, new, None, None, None, None, None, True, t, max_list)
            key = ob.name
        else:
            co2, tri2, poly2, new2 = other
            r = _check(co, tri, ids, poly, new, co2, tri2, _weld_ids(co2, w), poly2, new2, False, t, max_list)
            key = f"{ob.name} vs {against}"
        defects = r["crossing"] or r["overlap"]
        uncertain = r["ambiguous"] or r["degenerate_triangles"] or r["weld_collapsed_triangles"]
        status = "FAIL" if defects else "UNVERIFIED" if uncertain else "PASS"
        r.update({"triangles": int(len(tri)), "tol": t, "weld": w,
                  "status": status, "pass": status == "PASS"})
        res["results"][key] = r
    res["pass"] = all(v.get("pass", True) for v in res["results"].values())
    return emit(res)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--objects", nargs="*")
    p.add_argument("--against")
    p.add_argument("--center")
    p.add_argument("--radius", type=float)
    p.add_argument("--tol", type=float)
    p.add_argument("--weld", type=float)
    p.add_argument("--new-attr")
    p.add_argument("--max-list", type=int, default=50)
    a = p.parse_args(argv())
    c = [float(x) for x in a.center.split(",")] if a.center else None
    run(a.objects, a.against, c, a.radius, a.tol, a.weld, a.new_attr, a.max_list)


if __name__ == "__main__":
    main()
