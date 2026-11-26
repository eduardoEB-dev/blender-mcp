# In memory: hidden object _TMP_SEALREF = copy of _TMP_Head_V5_EarRSealed with faces near the cutter refined (edges > LMAX split in
# place, no smoothing -> surface unchanged; affected ngons triangulated). Sealed preview untouched. NEVER saves.
import bpy, bmesh, numpy as np, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
LMAX = float(globals().get('LMAX', 1.0)); NEAR = float(globals().get('NEAR', 3.0))
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; K = bpy.data.objects['_TMP_CUT_EarR_v1']
BK = BVHTree.FromPolygons([v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
bm = bmesh.new(); bm.from_mesh(D.data)
from mathutils.kdtree import KDTree
Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data; KS = KDTree(len(Sx.vertices))
for v in Sx.vertices: KS.insert(v.co, v.index)
KS.balance()
orig = set(v for v in bm.verts if KS.find(v.co)[2] < 1e-7)
isnew = lambda f: any(v not in orig for v in f.verts) and len(f.verts) == 3 or getattr(f, 'tag', False)
def nearcut(f):
    c = f.calc_center_median(); r = max((v.co - c).length for v in f.verts)
    return BK.find_nearest(c, NEAR + r)[0] is not None
total = 0
for it in range(8):
    fs = [f for f in bm.faces if f.tag or (495 < f.calc_center_median().x < 545 and any(v not in orig for v in f.verts) and nearcut(f))]
    for f in fs: f.tag = True
    eds = list(set(e for f in fs for e in f.edges if e.calc_length() > LMAX))
    if not eds: break
    eds = [e for e in eds if all(f.tag for f in e.link_faces) or any(v not in orig for v in e.verts)]
    if not eds: break
    r = bmesh.ops.subdivide_edges(bm, edges=eds, cuts=1, use_grid_fill=False)
    for g in r['geom']:
        if isinstance(g, bmesh.types.BMFace): g.tag = True
    total += len(eds); print('pass %d: split %d edges' % (it, len(eds)))
fs = [f for f in bm.faces if len(f.verts) > 3 and f.tag and all(v not in orig or True for v in f.verts) and sum(1 for v in f.verts if v in orig) <= 3 and any(v not in orig for v in f.verts)]
print('kept original faces touched by splits (left as in-line ngons): %d' % sum(1 for f in bm.faces if len(f.verts) > 3 and not f.tag))
bmesh.ops.poke(bm, faces=fs)
nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary); wd = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
old = bpy.data.objects.get('_TMP_SEALREF')
if old: om = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(om)
me = bpy.data.meshes.new('_TMP_SEALREF'); bm.to_mesh(me)
o = bpy.data.objects.new('_TMP_SEALREF', me); D.users_collection[0].objects.link(o); o.matrix_world = Matrix.Identity(4); o.hide_set(True); o.hide_render = True
print('_TMP_SEALREF v %d f %d (split %d edges, triangulated %d ngons) | nonmanifold %d open %d winding %d | vol %.1f vs sealed' % (len(me.vertices), len(me.polygons), total, len(fs), nm, op, wd, bm.calc_volume(signed=True)))
bm.free()
b2 = bmesh.new(); b2.from_mesh(D.data); print('   sealed vol %.1f' % b2.calc_volume(signed=True)); b2.free()
