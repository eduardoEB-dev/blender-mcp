# Rebuild _CUT_EyeR_Join from _CUT_EyeR_Join_ORIG by voxel remesh (world-scale voxel VS), keep same world matrix. Check closure, self-int, deviation, back depth.
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
VS = globals().get('VS', 0.05)
orig = bpy.data.objects['_CUT_EyeR_Join_ORIG']; o = bpy.data.objects['_CUT_EyeR_Join']; M = orig.matrix_world.copy()
EYES = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
tmp = bpy.data.objects.new('_tmp_vox', orig.data.copy()); bpy.context.scene.collection.objects.link(tmp); tmp.matrix_world = M
md = tmp.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = VS / M.to_scale()[0]; md.adaptivity = 0; md.use_smooth_shade = False
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
d0 = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(d0)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:])
nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary)
vol = bm.calc_volume(signed=True) * M.to_scale()[0] ** 3
bm.to_mesh(me); bm.free()
vs = [M @ v.co for v in me.vertices]; fl = [tuple(p.vertices) for p in me.polygons]
T = BVHTree.FromPolygons(vs, fl); si = sum(1 for i, j in T.overlap(T) if i < j and not set(fl[i]) & set(fl[j]))
VO = [M @ v.co for v in orig.data.vertices]; TO = BVHTree.FromPolygons(VO, [tuple(p.vertices) for p in orig.data.polygons])
d1 = np.array([TO.find_nearest(v)[3] for v in vs[::5]]); d2 = np.array([T.find_nearest(v)[3] for v in VO])
bmo = bmesh.new(); bmo.from_mesh(orig.data); vol0 = bmo.calc_volume(signed=True) * M.to_scale()[0] ** 3; bmo.free()
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized()
print('VOXEL %.3f: faces %d, nonmanifold %d, open %d, self-int pairs %d, volume %.1f (orig %.1f)' % (VS, len(me.polygons), nm, op, si, vol, vol0))
print('DEVIATION new->orig p99 %.4f max %.4f | orig->new p99 %.4f max %.4f mm' % (np.percentile(d1, 99), d1.max(), np.percentile(d2, 99), d2.max()))
print('BACK depth: orig %.4f new %.4f' % (min((v - C0).dot(AX) for v in VO), min((v - C0).dot(AX) for v in vs)))
# where orig->new deviation is large (likely at the self-crossing folds)
big = [VO[i] for i in np.nonzero(d2 > 0.05)[0]]
print('orig verts >0.05 off: %d' % len(big))
old = o.data; o.data = me; me.name = '_CUT_EyeR_Join'
if old.users == 0: bpy.data.meshes.remove(old)
o.matrix_world = M
print('cutter world matrix == EyeR join:', [list(r) for r in o.matrix_world] == [list(r) for r in bpy.data.objects['_TMP_V5_EyeR_SmoothJoin'].matrix_world])
print('EYE transforms identical:', all([list(r) for r in bpy.data.objects[n].matrix_world] == m for n, m in mw0.items()))
