# Live: _TMP_Head_V5SmoothEyes_EyeRRecut = state f4 (sealed + feather + lower-rim match) minus EyeR cutters (Exact Difference). NEVER saves.
import bpy, bmesh, numpy as np
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
SRC = '_TMP_Head_V5SmoothEyes_UpperFace'; SEAL = '_TMP_Head_V5SmoothEyes_EyeRSealed'; DUP = '_TMP_Head_V5SmoothEyes_EyeRRecut'
EYES = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
src = bpy.data.objects[SRC]; seal = bpy.data.objects[SEAL]
S = np.load(SD + 'f4.npz'); V = S['V']; lv = S['lv']; F = [lv[s:s + t].tolist() for s, t in zip(S['ls'], S['lt'])]
me = bpy.data.meshes.new(DUP); me.from_pydata(V.tolist(), [], F); me.update(); me.validate(verbose=False)
old = bpy.data.objects.get(DUP)
if old: m = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
dup = bpy.data.objects.new(DUP, me)
for c in seal.users_collection: c.objects.link(dup)
dup.matrix_world = src.matrix_world.copy(); dup.color = src.color
cut = [bpy.data.objects['_CUT_EyeR_Join'], bpy.data.objects['_CUT_EyeR_Dome']]
for c, s in zip(cut, ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome']):
    assert [list(r) for r in c.matrix_world] == [list(r) for r in bpy.data.objects[s].matrix_world]
nv0 = len(me.vertices)
for i, c in enumerate(cut):
    md = dup.modifiers.new('EyeRCut%d' % i, 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = c
    md.use_self = USE_SELF; md.use_hole_tolerant = HOLE_TOL
dg = bpy.context.evaluated_depsgraph_get(); ev = dup.evaluated_get(dg)
nm = bpy.data.meshes.new_from_object(ev); old = dup.data; dup.modifiers.clear(); dup.data = nm; bpy.data.meshes.remove(old); nm.name = DUP
nm.polygons.foreach_set('use_smooth', [False] * len(nm.polygons)); nm.update()
print('RECUT verts %d -> %d, faces %d' % (nv0, len(nm.vertices), len(nm.polygons)))
# visibility: recut shown, sealed + source hidden, cutters hidden, both eyes shown
for o in (seal, src): o.hide_set(True)
for c in cut: c.hide_set(True)
for n in EYES: bpy.data.objects[n].hide_set(False)
dup.hide_set(False)
for o in bpy.context.selected_objects: o.select_set(False)
print('EYE transforms identical:', all([list(r) for r in bpy.data.objects[n].matrix_world] == m for n, m in mw0.items()))
print('NOT SAVED')
