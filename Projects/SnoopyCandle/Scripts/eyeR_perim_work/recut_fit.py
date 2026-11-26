# Grown-cutter variant of recut_cap.py -> _EyeRFit. Live: capped closed local section of f4 - EyeR cutters (Exact, self-intersection on). Cap removed, stitched to the rest on the original boundary verts (unmoved). NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
SRC = '_TMP_Head_V5SmoothEyes_UpperFace'; SEAL = '_TMP_Head_V5SmoothEyes_EyeRSealed'; DUP = '_TMP_Head_V5SmoothEyes_EyeRFit'
EYES = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
src = bpy.data.objects[SRC]; seal = bpy.data.objects[SEAL]
C = np.load(SD + 'capsec.npz'); CV = C['V']; lt = C['lt']; lv = C['lv']; ls = np.r_[0, np.cumsum(lt)[:-1]]
CF = [lv[s:s + t].tolist() for s, t in zip(ls, lt)]; apex = Vector(CV[-1])
meL = bpy.data.meshes.new('_tmp_sec'); meL.from_pydata(CV.tolist(), [], CF); meL.update()
oL = bpy.data.objects.new('_tmp_sec', meL); bpy.context.scene.collection.objects.link(oL)
bmq = bmesh.new(); bmq.from_mesh(meL); print('closed section: nonmanifold %d open %d' % (sum(1 for e in bmq.edges if not e.is_manifold), sum(1 for e in bmq.edges if e.is_boundary))); bmq.free()
cut = [bpy.data.objects['_CUT_EyeR_JoinG'], bpy.data.objects['_CUT_EyeR_DomeG']]
for c, s in zip(cut, ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome']):
    assert [list(r) for r in c.matrix_world] == [list(r) for r in bpy.data.objects[s].matrix_world]
for i, c in enumerate(cut):
    md = oL.modifiers.new('cut%d' % i, 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = c; md.use_self = False; md.use_hole_tolerant = False
dg = bpy.context.evaluated_depsgraph_get(); meC = bpy.data.meshes.new_from_object(oL.evaluated_get(dg))
bpy.data.objects.remove(oL); bpy.data.meshes.remove(meL)
bm = bmesh.new(); bm.from_mesh(meC)
print('cut section (capped): verts %d nonmanifold %d open %d' % (len(bm.verts), sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary)))
# remove cap
av = [v for v in bm.verts if (v.co - apex).length < 1e-4]; assert len(av) == 1
capf = list(av[0].link_faces); bmesh.ops.delete(bm, geom=capf, context='FACES')
loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
# boundary verts must be exactly the original loop verts
S = np.load(SD + 'f4.npz'); V = S['V']; lvv = S['lv']; F = [lvv[s:s + t] for s, t in zip(S['ls'], S['lt'])]; loc = C['loc']
bnd = [v for v in bm.verts if v.is_boundary]
from mathutils.kdtree import KDTree
kd = KDTree(len(V))
for i, p in enumerate(V): kd.insert(Vector(p), i)
kd.balance()
dev = max(kd.find(v.co)[2] for v in bnd)
print('section boundary verts %d, max deviation from original %.2e' % (len(bnd), dev))
# rest of head (unchanged) + weld exactly on boundary
rest = [f for f, l in zip(F, loc) if not l]; used = np.unique(np.concatenate(rest)); rm = -np.ones(len(V), int); rm[used] = np.arange(len(used))
meR = bpy.data.meshes.new('_tmp_rest'); meR.from_pydata(V[used].tolist(), [], [rm[f].tolist() for f in rest]); meR.update()
bm.from_mesh(meR); bnd = [v for v in bm.verts if v.is_boundary]
nb0 = len(bnd); bmesh.ops.remove_doubles(bm, verts=bnd, dist=1e-6)
nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary)
wn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
old = bpy.data.objects.get(DUP)
if old: m = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
me = bpy.data.meshes.new(DUP); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(meC); bpy.data.meshes.remove(meR)
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons)); me.update()
dup = bpy.data.objects.new(DUP, me)
for c in seal.users_collection: c.objects.link(dup)
dup.matrix_world = src.matrix_world.copy(); dup.color = src.color
print('RECUT stitched: verts %d faces %d | nonmanifold %d open %d inconsistent-winding %d (boundary verts welded from %d)' % (len(me.vertices), len(me.polygons), nm, op, wn, nb0))
for o in (seal, src, bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRRecut']): o.hide_set(True)
for c in cut: c.hide_set(True)
u = bpy.data.objects.get('_CUT_EyeR_Union')
if u: u.hide_set(True)
for n in EYES: bpy.data.objects[n].hide_set(False)
dup.hide_set(False)
print('EYE transforms identical:', all([list(r) for r in bpy.data.objects[n].matrix_world] == m for n, m in mw0.items()))
print('NOT SAVED')
