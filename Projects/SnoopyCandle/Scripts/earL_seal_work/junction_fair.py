# Live Blender on _TMP_Head_V5_EarLSealed (sealed preview): fair the under-brim junction near P0 (hat-contact verts now allowed to move).
# Region = verts within R of P0. Fixed: outer ring (verts with a neighbour outside R), flat-top verts (z >= 264.97), crease branch/end verts.
# Crease path verts: 1D chain smoothing, move cap CCAP. Then collapse edges < LMIN (interior), then harmonic relax of free verts.
# Pre-step mesh kept in memory (_prejunction). NEVER saves.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
P0 = Vector((424.5, -40.0, 264.6)); R = float(globals().get('R', 2.0)); CCAP = float(globals().get('CCAP', 0.35)); LMIN = float(globals().get('LMIN', 0.03)); ZT = 264.97
CH = pickle.load(open(SD + 'crease_hub.pkl', 'rb')); crest = set(CH['crest'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']
bk = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_prejunction')
if bk is None: bk = D.data.copy(); bk.name = '_TMP_Head_V5_EarLSealed_prejunction'
bm = bmesh.new(); bm.from_mesh(bk); L = bm.verts.layers.int['oid']
def region(): return set(v for v in bm.verts if (v.co - P0).length < R)
def minang(f):
    p = [v.co for v in f.verts]; return min(math.degrees((p[(k + 1) % len(p)] - p[k]).angle(p[k - 1] - p[k], 0)) for k in range(len(p)))
def stats(tag):
    rg = region(); fs = set(f for v in rg for f in v.link_faces)
    dh = [math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) for f in fs for e in f.edges if len(e.link_faces) == 2]
    ma = [minang(f) for f in fs]
    print('%-7s faces %d | min angle <5 deg %d (min %.2f) | dihedral p95 %.1f max %.1f, edges >100 deg %d' % (tag, len(fs), sum(1 for a in ma if a < 5), min(ma), np.percentile(dh, 95), max(dh), sum(1 for d in dh if d > 100)))
stats('before')
X0 = {v: v.co.copy() for v in bm.verts if (v.co - P0).length < R + 1}
rg = region()
ring = set(v for v in rg if any((e.other_vert(v).co - P0).length >= R for e in v.link_edges))
top = set(v for v in rg if v.co.z >= ZT)
cv = set(v for v in rg if v[L] in crest)
cadj = {v: [e.other_vert(v) for e in v.link_edges if e.other_vert(v)[L] in crest and len(e.link_faces) == 2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) > 20] for v in cv}
path = [v for v in cv if len(cadj[v]) == 2 and v not in ring and v not in top]
for it in range(60):
    nw = {}
    for v in path:
        m = (cadj[v][0].co + cadj[v][1].co) / 2; p = v.co + 0.5 * (m - v.co); d = p - X0[v]
        if d.length > CCAP: p = X0[v] + d * (CCAP / d.length)
        nw[v] = p
    for v, p in nw.items(): v.co = p
cmove = max([(v.co - X0[v]).length for v in path] or [0])
# collapse short interior edges (not touching ring/top)
for it in range(4):
    rg = region(); es = [e for e in bm.edges if e.verts[0] in rg and e.verts[1] in rg and e.calc_length() < LMIN and not any(v in ring or v in top for v in e.verts)]
    if not es: break
    bmesh.ops.collapse(bm, edges=es, uvs=False)
bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=[e for e in bm.edges if (e.verts[0].co - P0).length < R])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3 and (f.calc_center_median() - P0).length < R + 0.5])
# harmonic relax of free (non crease-path, non ring, non top) verts; crease path verts keep their faired positions
rg = region(); ring = set(v for v in rg if any((e.other_vert(v).co - P0).length >= R for e in v.link_edges)); top = set(v for v in rg if v.co.z >= ZT)
cv = set(v for v in rg if v[L] in crest)
free = [v for v in rg if v not in ring and v not in top and v not in cv]
for it in range(400):
    for v in free:
        nb = [e.other_vert(v).co for e in v.link_edges]; v.co = sum(nb, Vector()) / len(nb)
stats('after')
mv = [(v.co - X0[v]).length for v in region() if v in X0]
print('crease path verts %d, crease max move %.3f; region verts moved p95 %.3f max %.3f' % (len(path), cmove, np.percentile(mv, 95), max(mv)))
print('MESH nonmanifold %d open %d winding %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
# local crossings
rgF = [f for f in bm.faces if (f.calc_center_median() - P0).length < R + 1.5]
bmesh.ops.triangulate(bm, faces=[f for f in rgF if f.is_valid and len(f.verts) > 3])
rgF = [f for f in bm.faces if (f.calc_center_median() - P0).length < R + 1.5]
Tb = BVHTree.FromPolygons([v.co for f in rgF for v in f.verts], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(rgF))]); nx = 0
for i, j in Tb.overlap(Tb):
    if i >= j or set(rgF[i].verts) & set(rgF[j].verts): continue
    tb = [v.co for v in rgF[j].verts]; va = [v.co for v in rgF[i].verts]
    for k in range(3):
        a, b = va[k], va[(k + 1) % 3]; dd = b - a; Ln = dd.length
        if Ln < 1e-9: continue
        q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / Ln, a, True)
        if q is not None and 1e-6 < (q - a).length < Ln - 1e-6 and min((q - t).length for t in tb) > 1e-5: nx += 1; break
print('local crossings (within %.1f mm): %d' % (R + 1.5, nx))
me = bpy.data.meshes.new('_TMP_j'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
old = D.data; D.data = me; me.name = '_TMP_Head_V5_EarLSealed'
if old is not bk and old.users == 0: bpy.data.meshes.remove(old)
