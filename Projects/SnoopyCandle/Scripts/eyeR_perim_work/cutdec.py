# Decimate the voxel-rebuilt _CUT_EyeR_Join (collapse, ratio R); re-check closure, self-int, deviation vs ORIG, back depth. Keeps voxel version as _CUT_EyeR_Join_VOX (hidden).
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R = globals().get('R', 0.08)
o = bpy.data.objects['_CUT_EyeR_Join']; orig = bpy.data.objects['_CUT_EyeR_Join_ORIG']; M = o.matrix_world.copy()
vox = bpy.data.objects.get('_CUT_EyeR_Join_VOX')
if vox is None:
    vox = o.copy(); vox.data = o.data.copy(); vox.name = '_CUT_EyeR_Join_VOX'
    for c in o.users_collection: c.objects.link(vox)
    vox.hide_set(True)
tmp = bpy.data.objects.new('_tmp_dec', vox.data.copy()); bpy.context.scene.collection.objects.link(tmp); tmp.matrix_world = M
md = tmp.modifiers.new('d', 'DECIMATE'); md.decimate_type = 'COLLAPSE'; md.ratio = R; md.use_collapse_triangulate = True
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
d0 = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(d0)
bm = bmesh.new(); bm.from_mesh(me)
nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary); wn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
vol = bm.calc_volume(signed=True) * M.to_scale()[0] ** 3; bm.free()
vs = [M @ v.co for v in me.vertices]; fl = [tuple(p.vertices) for p in me.polygons]
T = BVHTree.FromPolygons(vs, fl); si = sum(1 for i, j in T.overlap(T) if i < j and not set(fl[i]) & set(fl[j]))
VO = [M @ v.co for v in orig.data.vertices]; TO = BVHTree.FromPolygons(VO, [tuple(p.vertices) for p in orig.data.polygons])
d1 = np.array([TO.find_nearest(v)[3] for v in vs]); d2 = np.array([T.find_nearest(v)[3] for v in VO])
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized()
print('DECIMATE %.3f: faces %d, nonmanifold %d, open %d, winding %d, self-int %d, volume %.1f' % (R, len(me.polygons), nm, op, wn, si, vol))
print('DEVIATION new->orig p99 %.4f max %.4f | orig->new p99 %.4f max %.4f mm' % (np.percentile(d1, 99), d1.max(), np.percentile(d2, 99), d2.max()))
print('BACK depth: orig %.4f new %.4f' % (min((v - C0).dot(AX) for v in VO), min((v - C0).dot(AX) for v in vs)))
if nm == 0 and op == 0 and si == 0 and wn == 0:
    old = o.data; o.data = me; me.name = '_CUT_EyeR_Join'
    if old.users == 0: bpy.data.meshes.remove(old)
    print('APPLIED to _CUT_EyeR_Join')
else:
    bpy.data.meshes.remove(me); print('NOT applied')
print('cutter world matrix == EyeR join:', [list(r) for r in o.matrix_world] == [list(r) for r in bpy.data.objects['_TMP_V5_EyeR_SmoothJoin'].matrix_world])
