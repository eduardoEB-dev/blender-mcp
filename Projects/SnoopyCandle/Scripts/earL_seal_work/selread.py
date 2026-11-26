# READ-ONLY: user selection on recut dup (edit-mode aware)
import bpy, bmesh, numpy as np
o = bpy.data.objects['_TMP_Head_V5_EarLSealed']; print('mode', bpy.context.mode, 'active', bpy.context.active_object.name if bpy.context.active_object else None)
if o.mode == 'EDIT': bm = bmesh.from_edit_mesh(o.data)
else: bm = bmesh.new(); bm.from_mesh(o.data)
M = o.matrix_world
sv = [M @ v.co for v in bm.verts if v.select]; sf = [f for f in bm.faces if f.select]
P = np.array([tuple(p) for p in sv]); print('sel verts', len(sv), 'faces', len(sf))
if len(P): print('bb', P.min(0).round(2), P.max(0).round(2), 'mean', P.mean(0).round(2))
fc = np.array([tuple(M @ f.calc_center_median()) for f in sf]); fn = np.array([tuple(f.normal) for f in sf])
if len(fc): print('face normal mean', fn.mean(0).round(3), 'area %.1f' % sum(f.calc_area() for f in sf))
np.save(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/sel_recut.npy', P)
for r3 in bpy.context.window_manager.windows[0].screen.areas:
    if r3.type == 'VIEW_3D': rv = r3.spaces.active.region_3d; print('view loc', tuple(round(x, 1) for x in rv.view_location), 'view dir', tuple(round(x, 3) for x in (rv.view_rotation @ __import__('mathutils').Vector((0, 0, -1)))), 'dist %.0f' % rv.view_distance)
