# READ-ONLY: user selection on dup (edit or object mode), view, hat transforms
import bpy, bmesh, numpy as np, math
o = bpy.data.objects['_TMP_Head_V5_EarLSealed']; print('mode', bpy.context.mode, 'active', bpy.context.active_object.name if bpy.context.active_object else None)
bm = bmesh.from_edit_mesh(o.data) if o.mode == 'EDIT' else bmesh.new()
if o.mode != 'EDIT': bm.from_mesh(o.data)
sf = [f for f in bm.faces if f.select]; sv = [v for v in bm.verts if v.select]
print('selected faces %d verts %d' % (len(sf), len(sv)))
if sf:
    C = np.array([tuple(f.calc_center_median()) for f in sf]); N = np.array([tuple(f.normal) for f in sf]); A = np.array([f.calc_area() for f in sf])
    print('face centres bb', C.min(0).round(2), C.max(0).round(2), 'area %.2f' % A.sum(), 'mean normal', (N * A[:, None]).sum(0).round(3) / A.sum())
    big = [f for f in sf if f.calc_area() > 1]; print('selected faces >1 mm2:', [(round(f.calc_area(), 2), len(f.verts), tuple(round(x, 2) for x in f.normal)) for f in big][:6])
    np.save(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/sel_junction.npy', C)
for n in ['_TMP_Hat_GreenCurve', 'V5_HatRest', 'V5_Brim', 'V5_HatCuff']:
    h = bpy.data.objects[n]; print(n, 'loc', tuple(round(x, 3) for x in h.matrix_world.translation), 'rot', tuple(round(math.degrees(x), 2) for x in h.matrix_world.to_euler()), 'visible', h.visible_get())
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type == 'VIEW_3D':
            r = a.spaces.active.region_3d; from mathutils import Vector
            print('view loc', tuple(round(x, 2) for x in r.view_location), 'dir', tuple(round(x, 3) for x in (r.view_rotation @ Vector((0, 0, -1)))), 'dist %.1f' % r.view_distance)
