# Live Blender: sealed-EyeR preview dup from state f2.npz. Source untouched, eyes untouched (only viewport-hidden). NEVER saves.
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
SRC = '_TMP_Head_V5SmoothEyes_UpperFace'; DUP = '_TMP_Head_V5SmoothEyes_EyeRSealed'
EYES = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
src = bpy.data.objects[SRC]
mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
src_hash = (len(src.data.vertices), round(sum(v.co.x + 2 * v.co.y + 3 * v.co.z for v in src.data.vertices), 4))
old = bpy.data.objects.get('_TMP_Head_V5SmoothEyes_EyeRPerim')
if old: m = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m) if m.users == 0 else None; print('removed stale preview _EyeRPerim')
S = np.load(SD + 'f2.npz'); V = S['V']; lv = S['lv']; F = [lv[s:s + t].tolist() for s, t in zip(S['ls'], S['lt'])]
me = bpy.data.meshes.new(DUP); me.from_pydata(V.tolist(), [], F); me.update(); bad = me.validate(verbose=False)
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
if DUP in bpy.data.objects:
    dup = bpy.data.objects[DUP]; o = dup.data; dup.data = me
    if o.users == 0: bpy.data.meshes.remove(o)
else:
    dup = bpy.data.objects.new(DUP, me)
    for c in src.users_collection: c.objects.link(dup)
me.name = DUP; dup.matrix_world = src.matrix_world.copy(); dup.color = src.color
dup.hide_set(False); src.hide_set(True)
for n in ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome']: bpy.data.objects[n].hide_set(True)
for n in ['_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']: bpy.data.objects[n].hide_set(False)
print('DUP', DUP, 'verts', len(me.vertices), 'faces', len(me.polygons), 'validate changed', bad)
C0 = Vector((479.07, -53.40, 245.14))
def bvh(o):
    M = o.matrix_world; vs = [M @ v.co for v in o.data.vertices]; return BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons]), vs
TA, VA = bvh(src); TB, VB = bvh(dup)
for n in ['_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']:
    T, EV = bvh(bpy.data.objects[n])
    def st(vs):
        cont = set(); pen = 0
        for v in vs:
            if (v - C0).length > 40: continue
            co, nr, i, d = T.find_nearest(v, 1.0)
            if co is None: continue
            if d < 0.05: cont.add(tuple(round(x, 4) for x in v))
            if (v - co).dot(nr) < 0 and d > 1e-5: pen += 1
        return cont, pen
    ca, pa = st(VA); cb, pb = st(VB)
    print('EyeL %-26s contacts source %d repair %d (lost %d, new %d) | head verts inside: source %d repair %d' % (n, len(ca), len(cb), len(ca - cb), len(cb - ca), pa, pb))
def mq(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous))
    bm.free(); return r
print('MESH dup nonmanifold %d open %d inconsistent-winding %d' % mq(dup))
print('EYE transforms identical:', all([list(r) for r in bpy.data.objects[n].matrix_world] == m for n, m in mw0.items()))
print('SOURCE unchanged:', src_hash == (len(src.data.vertices), round(sum(v.co.x + 2 * v.co.y + 3 * v.co.z for v in src.data.vertices), 4)))
print('NOT SAVED')
