# Live: local Exact cut. f4 split into local (faces within RLOC of EyeR centre) + rest; local - EyeR cutters (Exact, hole tolerant); rejoin on unchanged boundary verts. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
SRC = '_TMP_Head_V5SmoothEyes_UpperFace'; SEAL = '_TMP_Head_V5SmoothEyes_EyeRSealed'; DUP = '_TMP_Head_V5SmoothEyes_EyeRRecut'
EYES = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
C0 = np.array([479.07, -53.40, 245.14]); RLOC = 26.0
if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
src = bpy.data.objects[SRC]; seal = bpy.data.objects[SEAL]
S = np.load(SD + 'f4.npz'); V = S['V']; lv = S['lv']; F = [lv[s:s + t] for s, t in zip(S['ls'], S['lt'])]
loc = np.array([np.linalg.norm(V[f] - C0, axis=1).max() < RLOC for f in F])
def mk(name, faces):
    used = np.unique(np.concatenate(faces)); rm = -np.ones(len(V), int); rm[used] = np.arange(len(used))
    me = bpy.data.meshes.new(name); me.from_pydata(V[used].tolist(), [], [rm[f].tolist() for f in faces]); me.update(); return me
meL = mk('_tmp_local', [f for f, l in zip(F, loc) if l]); meR = mk('_tmp_rest', [f for f, l in zip(F, loc) if not l])
oL = bpy.data.objects.new('_tmp_local', meL); bpy.context.scene.collection.objects.link(oL)
cut = [bpy.data.objects['_CUT_EyeR_Join'], bpy.data.objects['_CUT_EyeR_Dome']]
for c, s in zip(cut, ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome']):
    assert [list(r) for r in c.matrix_world] == [list(r) for r in bpy.data.objects[s].matrix_world]
for i, c in enumerate(cut):
    md = oL.modifiers.new('cut%d' % i, 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = c; md.use_self = False; md.use_hole_tolerant = True
dg = bpy.context.evaluated_depsgraph_get(); meC = bpy.data.meshes.new_from_object(oL.evaluated_get(dg))
bpy.data.objects.remove(oL); bpy.data.meshes.remove(meL)
# join cut local + rest, weld only along the split boundary
bm = bmesh.new(); bm.from_mesh(meC); nC = len(bm.verts); bm.from_mesh(meR)
bm.verts.ensure_lookup_table()
bnd = [v for v in bm.verts if v.is_boundary]
r = bmesh.ops.remove_doubles(bm, verts=bnd, dist=1e-5)
nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary)
old = bpy.data.objects.get(DUP)
if old: m = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
me = bpy.data.meshes.new(DUP); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(meC); bpy.data.meshes.remove(meR)
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons)); me.update()
dup = bpy.data.objects.new(DUP, me)
for c in seal.users_collection: c.objects.link(dup)
dup.matrix_world = src.matrix_world.copy(); dup.color = src.color
print('RECUT local cut: verts %d faces %d | nonmanifold %d open %d' % (len(me.vertices), len(me.polygons), nm, op))
for o in (seal, src): o.hide_set(True)
for c in cut: c.hide_set(True)
for n in EYES: bpy.data.objects[n].hide_set(False)
dup.hide_set(False)
print('EYE transforms identical:', all([list(r) for r in bpy.data.objects[n].matrix_world] == m for n, m in mw0.items()))
print('NOT SAVED')
