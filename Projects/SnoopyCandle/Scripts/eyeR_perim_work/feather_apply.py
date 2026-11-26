# Live: write feathered coords (f3.npz) into _TMP_Head_V5SmoothEyes_EyeRSealed (edit-mode safe), show planned EyeR cutter as wireframe dups. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector, Quaternion
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
o = bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRSealed']
w = bpy.context.window_manager.windows[0]; area = max([a for a in w.screen.areas if a.type == 'VIEW_3D'], key=lambda a: a.width * a.height); r3 = area.spaces[0].region_3d
view = (r3.view_location.copy(), r3.view_rotation.copy(), r3.view_distance, r3.view_perspective)
EYES = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
F0 = np.load(SD + 'f2.npz')['V']; F3 = np.load(SD + 'f3.npz')['V']
mv = np.nonzero(np.linalg.norm(F3 - F0, axis=1) > 1e-9)[0]
Mi = o.matrix_world.inverted()
if o.mode == 'EDIT':
    bm = bmesh.from_edit_mesh(o.data); bm.verts.ensure_lookup_table(); assert len(bm.verts) == len(F0)
    for i in mv:
        assert (o.matrix_world @ bm.verts[i].co - Vector(F0[i])).length < 1e-4
        bm.verts[i].co = Mi @ Vector(F3[i])
    bmesh.update_edit_mesh(o.data)
else:
    for i in mv: o.data.vertices[i].co = Mi @ Vector(F3[i])
    o.data.update()
print('feathered verts written', len(mv))
# planned cutter: duplicates of the fitted EyeR parts, same world transform, wireframe display
for src_n, cut_n in [('_TMP_V5_EyeR_SmoothJoin', '_CUT_EyeR_Join'), ('V5_EyeR_dome', '_CUT_EyeR_Dome')]:
    s = bpy.data.objects[src_n]
    c = bpy.data.objects.get(cut_n)
    if c is None:
        c = s.copy(); c.data = s.data.copy(); c.name = cut_n; c.data.name = cut_n
        for col in o.users_collection: col.objects.link(c)
    c.matrix_world = s.matrix_world.copy()
    c.display_type = 'WIRE'; c.hide_render = True; c.hide_set(False); c.select_set(False)
    print(cut_n, 'world matrix identical to', src_n, [list(r) for r in c.matrix_world] == [list(r) for r in s.matrix_world])
print('EYE transforms identical:', all([list(r) for r in bpy.data.objects[n].matrix_world] == m for n, m in mw0.items()))
print('EyeR hidden:', bpy.data.objects['_TMP_V5_EyeR_SmoothJoin'].hide_get(), bpy.data.objects['V5_EyeR_dome'].hide_get(), '| source hidden:', bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace'].hide_get())
r3.view_location, r3.view_rotation, r3.view_distance, r3.view_perspective = view
print('view restored', tuple(r3.view_location), 'NOT SAVED')
