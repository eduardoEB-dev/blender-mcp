# Live Blender, in memory: RIGHT-ear cutter (adapted from earL_seal_work/cutter7.py; seat = head floor h=552.388, shallow level 552.54 cut to floor -> 0.15 glue gap). Seated-ear cutter (_TMP_CUT_EarL) cropped to head region (z < ZP+1, x > 383) -> voxel remesh (no
# self-intersections) -> keep main shell -> wall clearance offset on the dense mesh: per vertex, target gap = median gap of ORIGINAL socket wall
# faces within 0.8 mm (only where > 0.05), smoothed over the mesh, applied along the seated-ear face normal -> decimate -> dissolve degenerate ->
# exact seat (bisect h=322.20, cap, extrude to 322.369) -> drop specks. V5_PlushEarL untouched. NEVER saves.
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
N0 = -Vector((0.97491, 0.00208, 0.22257)).normalized(); ZP = 259.62; HS = -552.388; H0 = -552.56  # N0 points INTO head (right ear)
NAME = globals().get('NAME', '_TMP_CUT_EarR_v1'); VOX = float(globals().get('VOX', 0.08)); DEC = float(globals().get('DEC', 0.16)); XMAX = float(globals().get('XMAX', 538.5))
E = bpy.data.objects['V5_PlushEarR']; O = bpy.data.objects['_TMP_Head_V5_EarLSealed']; coll = bpy.data.objects['_TMP_Head_V5_EarRSealed'].users_collection[0]
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
sock = np.load(SD + 's0.npz')['sock']
wc = []; wg = []
for p in O.data.polygons:
    if not sock[p.index] or p.normal.dot(N0) < -0.995: continue
    c = O.matrix_world @ p.center; h = TE.find_nearest(c, 1.0)
    if h[0] is None: continue
    wc.append(c); wg.append(max(0.0, (c - h[0]).dot(h[1])))
kw = KDTree(len(wc))
for i, c in enumerate(wc): kw.insert(c, i)
kw.balance(); wg = np.array(wg)
def shells(bm):
    out = []; seen = set()
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); comp = [v]
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y); comp.append(y)
        out.append(comp)
    return sorted(out, key=len, reverse=True)
def evalmods(bm, mods):
    me = bpy.data.meshes.new('_TMP_c5'); bm.to_mesh(me); t = bpy.data.objects.new('_TMP_c5', me); coll.objects.link(t)
    for kind, kw_ in mods:
        m = t.modifiers.new(kind, kind)
        for k_, v_ in kw_.items(): setattr(m, k_, v_)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); out = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
    bpy.data.objects.remove(t); bpy.data.meshes.remove(me); b = bmesh.new(); b.from_mesh(out); bpy.data.meshes.remove(out); return b
bm = bmesh.new(); bm.from_mesh(E.data); bm.transform(M)
for co, no in [(Vector((0, 0, ZP + 1.0)), Vector((0, 0, 1))), (Vector((XMAX, 0, 0)), Vector((1, 0, 0)))]:
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
b2 = evalmods(bm, [('REMESH', dict(mode='VOXEL', voxel_size=VOX, adaptivity=0.0))]); bm.free(); bm = b2
sh = shells(bm); bmesh.ops.delete(bm, geom=[v for c in sh[1:] for v in c], context='VERTS'); print('remesh: faces %d, dropped %d shells' % (len(bm.faces), len(sh) - 1))
# offset field
bm.verts.ensure_lookup_table(); g = np.zeros(len(bm.verts)); nrm = [None] * len(bm.verts)
for v in bm.verts:
    if v.co.dot(N0) >= H0 - 0.02 or v.co.z > ZP: continue
    nr = kw.find_range(v.co, 0.8)
    if not nr: continue
    gg = float(np.median([wg[i] for (_, i, _) in nr]))
    if gg > 0.05:
        h = TE.find_nearest(v.co, 1.0)
        if h[0] is not None: g[v.index] = min(gg, 0.25); nrm[v.index] = h[1].copy()
nbr = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
act = np.nonzero(g > 0)[0]; ring = set(act.tolist())
for k in range(6): ring |= set(j for i in list(ring) for j in nbr[i])
ring = np.array(sorted(ring)); gs = g.copy()
for it in range(8):
    ng = gs.copy()
    for i in ring: ng[i] = 0.5 * gs[i] + 0.5 * np.mean(gs[nbr[i]])
    gs = ng
gs = np.maximum(gs, g * 0.98)                       # keep full clearance inside the spots, ramp outside
moved = 0
for i in ring:
    if gs[i] <= 1e-4: continue
    v = bm.verts[i]
    if v.co.dot(N0) >= H0 - 0.02 or v.co.z > ZP: continue
    n = nrm[i]
    if n is None:
        h = TE.find_nearest(v.co, 1.5); n = h[1] if h[0] is not None else v.normal
    v.co = v.co + n * gs[i]; moved += 1
print('offset: spots-verts %d, ramp verts moved %d, offset p50 %.3f max %.3f' % (len(act), moved, np.median(gs[ring][gs[ring] > 1e-4]), gs.max()))
b2 = evalmods(bm, [('REMESH', dict(mode='VOXEL', voxel_size=VOX, adaptivity=0.0))]); bm.free(); bm = b2
sh = shells(bm); bmesh.ops.delete(bm, geom=[v for c in sh[1:] for v in c], context='VERTS'); print('re-remesh after offset: faces %d, dropped %d shells' % (len(bm.faces), len(sh) - 1))
if DEC < 1.0:
    b2 = evalmods(bm, [('DECIMATE', dict(decimate_type='COLLAPSE', ratio=DEC, use_collapse_triangulate=True))]); bm.free(); bm = b2
if DEC < 1.0: bmesh.ops.dissolve_degenerate(bm, dist=0.002, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
print('decimated (DEC=%.2f): faces %d' % (DEC, len(bm.faces)))
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=N0 * H0, plane_no=N0, clear_outer=True)
for it in range(3):
    sl = [e for e in bm.edges if e.is_boundary and e.calc_length() < 0.01]
    if not sl: break
    bmesh.ops.collapse(bm, edges=sl, uvs=False)
for v in bm.verts:
    if any(e.is_boundary for e in v.link_edges): v.co = v.co + N0 * (H0 - v.co.dot(N0))       # exact plane
bnd = [e for e in bm.edges if e.is_boundary]
ex = bmesh.ops.extrude_edge_only(bm, edges=bnd)
for v in [x for x in ex['geom'] if isinstance(x, bmesh.types.BMVert)]: v.co = v.co + N0 * (HS - v.co.dot(N0))
# fill top loop(s) with constrained Delaunay + interior grid (no fan slivers)
from mathutils.geometry import delaunay_2d_cdt
U_ = N0.orthogonal().normalized(); V_ = N0.cross(U_)
top = [e for e in bm.edges if e.is_boundary]
adj = {}
for e in top:
    for v in e.verts: adj.setdefault(v, []).append(e.other_vert(v))
loops = []; used = set()
for v0 in adj:
    if v0 in used: continue
    lp = [v0]; used.add(v0); prev = None; cur = v0
    while True:
        nx = [w for w in adj[cur] if w is not prev and (w not in used or (w is v0 and len(lp) > 2))]
        if not nx or nx[0] is v0: break
        prev, cur = cur, nx[0]; lp.append(cur); used.add(cur)
    loops.append(lp)
small = [l for l in loops if len(l) < 10]
for l in small:
    try: bm.faces.new(l)
    except ValueError: pass
loops = [l for l in loops if len(l) >= 10]
print('seat top loops', [len(l) for l in loops], 'small loops closed directly', len(small))
allv = [v for l in loops for v in l]; uv = [Vector((v.co.dot(U_), v.co.dot(V_))) for v in allv]
edges = []; o = 0
for l in loops:
    edges += [(o + i, o + (i + 1) % len(l)) for i in range(len(l))]; o += len(l)
xs = [p.x for p in uv]; ys = [p.y for p in uv]; G = 0.25
from mathutils.kdtree import KDTree as _KD
kb = _KD(len(uv))
for i, p in enumerate(uv): kb.insert((p.x, p.y, 0), i)
kb.balance()
pts = []
for i, y in enumerate(np.arange(min(ys), max(ys), G * 0.866)):
    for x in np.arange(min(xs) + (i % 2) * G / 2, max(xs), G):
        if kb.find((x, y, 0))[2] > 0.6 * G: pts.append(Vector((x, y)))
out = delaunay_2d_cdt(uv + pts, edges, [list(range(o0, o0 + len(l))) for o0, l in zip(np.cumsum([0] + [len(l) for l in loops[:-1]]), loops)], 1, 1e-7)
ov, oe, of, ovo = out[0], out[1], out[2], out[3]
vm = {}
for k, p in enumerate(ov):
    src = ovo[k][0] if ovo[k] else None
    if src is not None and src < len(allv): vm[k] = allv[src]
    else: vm[k] = bm.verts.new(N0 * HS + U_ * p.x + V_ * p.y)
nf = 0
for tri in of:
    try: bm.faces.new([vm[k] for k in tri]); nf += 1
    except ValueError: pass
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
print('seat cap: CDT tris %d (grid %d pts, added verts %d)' % (nf, len(pts), len(ov) - len(uv) - len(pts)))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
for it in range(4):
    sl = [e for e in bm.edges if e.calc_length() < 2e-4]
    if not sl: break
    bmesh.ops.collapse(bm, edges=sl, uvs=False)
bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
nm = [e for e in bm.edges if not e.is_manifold]; print('post-clean nonmanifold edges', len(nm), [tuple(round(x, 2) for x in e.verts[0].co) for e in nm[:4]])
sh = shells(bm); bmesh.ops.delete(bm, geom=[v for c in sh[1:] for v in c], context='VERTS'); print('post-seat shells %d (dropped specks %d verts)' % (len(sh), sum(len(c) for c in sh[1:])))
me = bpy.data.meshes.get(NAME) or bpy.data.meshes.new(NAME); bm.to_mesh(me)
print(NAME + ': faces %d nonmanifold %d open %d winding %d vol %.1f' % (len(bm.faces), sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True)))
bm.free()
o = bpy.data.objects.get(NAME) or bpy.data.objects.new(NAME, me); o.data = me
if o.name not in coll.objects: coll.objects.link(o)
o.matrix_world = Matrix.Identity(4); o.display_type = 'WIRE'; o.hide_set(True)
print('EAR untouched: loc', tuple(E.matrix_world.translation), 'verts', len(E.data.vertices))
