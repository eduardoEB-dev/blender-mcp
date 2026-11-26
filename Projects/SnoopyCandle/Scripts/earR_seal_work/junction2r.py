PA=0.8; RF=4.0; NIT=400; ROUNDS=3
# Live Blender, on _TMP_Head_V5_EarRSealed only: rebuild top-back junction. Backup mesh kept (_preJunction, fake user).
# 1) poke large new faces (area > PA) within RB mm of the big boundary face, 2) membrane fairing (uniform Laplacian, NIT iters) of new verts
# within RF mm of fold centre; fixed: original (kept) verts, seat-plane verts (z=259.62), verts above ZP. NEVER saves.
import bpy, bmesh, numpy as np, pickle, math
from mathutils import Vector
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
RF = float(globals().get('RF', 3.5)); NIT = int(globals().get('NIT', 200)); PA = float(globals().get('PA', 2.0)); RB = 6.0
C0 = Vector((518.3, 19.8, 257.6)); CB = Vector((520.17, 22.85, 250.26))
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; me = D.data
bk = bpy.data.meshes.get('_TMP_Head_V5_EarRSealed_preJunction')
if bk is None: bk = me.copy(); bk.name = '_TMP_Head_V5_EarRSealed_preJunction'; bk.use_fake_user = True
Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data; ks = KDTree(len(Sx.vertices))
for v in Sx.vertices: ks.insert(v.co, v.index)
ks.balance()
bm = bmesh.new(); bm.from_mesh(bk); bm.verts.ensure_lookup_table()
kept = {v: ks.find(v.co)[2] < 1e-7 for v in bm.verts}
big = [f for f in bm.faces if f.calc_area() > PA and (f.calc_center_median() - CB).length < RB and not all(kept[v] for v in f.verts) or (f.calc_area() > PA and (f.calc_center_median() - CB).length < RB and any(not kept[v] for v in f.verts))]
big = list(set(big))
pv = []
for rnd in range(int(globals().get('ROUNDS', 3))):
    big = [f for f in bm.faces if f.calc_area() > PA and (f.calc_center_median() - CB).length < RB + 1 and any(not kept.get(v, False) for v in f.verts) and all(v.co.z < 259.62 - 1e-4 or abs(v.co.z - 259.62) < 1e-4 for v in f.verts)]
    if not big: break
    rr = bmesh.ops.poke(bm, faces=big)
    for v in rr['verts']: kept[v] = False; pv.append(v)
    # flip new fan edges to improve shape (no vertex moves)
    bmesh.ops.beautify_fill(bm, faces=list(set(f for v in rr['verts'] for f in v.link_faces)), edges=list(set(e for v in rr['verts'] for e in v.link_edges)))
    print('round %d: poked %d faces' % (rnd, len(big)))
r = {'verts': pv}
print('poked %d large new faces (area > %.1f) near the big boundary face' % (len(big), PA))
fixed = lambda v: kept.get(v, False) or abs(v.co.z - 259.62) < 1e-4 or v.co.z > 259.62
free = [v for v in bm.verts if not fixed(v) and (v.co - C0).length < RF] + [v for v in r['verts'] if not fixed(v)]
free = list(set(free)); fs = set(free)
print('free verts %d (within %.1f mm of fold + poke centres)' % (len(free), RF))
orig = {v: v.co.copy() for v in free}
for it in range(NIT):
    newco = {}
    for v in free:
        nb = [e.other_vert(v).co for e in v.link_edges]
        newco[v] = sum(nb, Vector()) / len(nb)
    for v in free: v.co = newco[v]
mv = [(v.co - orig[v]).length for v in free]
print('fairing %d iters: moved p50 %.3f max %.3f mm' % (NIT, float(np.median(mv)), max(mv)))
bm.to_mesh(me); me.update(); bm.free()
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
b2 = bmesh.new(); b2.from_mesh(me)
print('MESH v %d f %d nonmanifold %d open %d winding %d' % (len(me.vertices), len(me.polygons), sum(1 for e in b2.edges if not e.is_manifold), sum(1 for e in b2.edges if e.is_boundary), sum(1 for e in b2.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
b2.free()
