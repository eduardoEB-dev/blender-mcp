import bpy, bmesh, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src, pinf, out, LMAX = sys.argv[sys.argv.index("--") + 1:][:4]; LMAX = float(LMAX)
d = np.load(src); V = d['V']; F = d['F']; pin = np.load(pinf)
bm = bmesh.new()
for p in V: bm.verts.new(p)
bm.verts.ensure_lookup_table()
for f in F: bm.faces.new([bm.verts[i] for i in f])
lay = bm.verts.layers.int.new("pin")
for v, p in zip(bm.verts, pin): v[lay] = int(p)
tree = BVHTree.FromPolygons(V.tolist(), F[~pin[F].all(1)].tolist())
def faces_free(): return [f for f in bm.faces if not all(v[lay] for v in f.verts)]
def flippable():
    return [e for e in bm.edges if len(e.link_faces) == 2 and not (e.verts[0][lay] and e.verts[1][lay])
            and all(not all(v[lay] for v in f.verts) for f in e.link_faces)]
for rnd in range(4):
    long = [e for e in bm.edges if e.calc_length() > LMAX and not (e.verts[0][lay] and e.verts[1][lay])]
    if long:
        r = bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=False)
        for v in r['geom_inner']:
            if isinstance(v, bmesh.types.BMVert): v[lay] = 0
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    ff = faces_free(); bmesh.ops.beautify_fill(bm, faces=ff, edges=flippable())
    # tangential relax of free verts, reprojected to the original surface
    for it in range(5):
        moves = []
        for v in bm.verts:
            if v[lay] or not v.link_edges: continue
            c = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
            n = v.normal; dv = c - v.co; dv -= n * dv.dot(n); moves.append((v, v.co + dv * 0.5))
        for v, p in moves:
            h = tree.find_nearest(p)
            if h[0] is not None: v.co = h[0]
        bm.normal_update()
    print("round", rnd, "split", len(long), "verts", len(bm.verts))
bm.verts.ensure_lookup_table(); bm.verts.index_update()
Vn = np.array([v.co[:] for v in bm.verts]); Fn = np.array([[v.index for v in f.verts] for f in bm.faces])
pn = np.array([v[lay] for v in bm.verts], bool)
L = np.array([e.calc_length() for e in bm.edges])
print("edges p5 %.3f p50 %.3f p95 %.3f max %.3f bad %d" % (*np.percentile(L, [5, 50, 95]), L.max(), sum(1 for e in bm.edges if not e.is_manifold)))
np.savez(out, V=Vn, F=Fn, pin=pn)
