# Decimate Original_DogKnight (Collapse, ratio 0.1), same as Knight_Work's original 1.97M -> 197k step.
# Restore full res: reimport STL/Example STL/medieval dog knight 3d model - original.stl
import bpy, time
RATIO = globals().get('RATIO', 0.1)
EXPECT = globals().get('EXPECT', 986165)
assert 'DoomSnoopy' in bpy.data.filepath, bpy.data.filepath
O = bpy.data.objects['Original_DogKnight']
if O.mode == 'EDIT':  # user may leave Edit Mode on; assigning obj.data there is silently ignored
    import bmesh
    assert len(bmesh.from_edit_mesh(O.data).verts) == EXPECT
    assert bpy.context.view_layer.objects.active is O
    bpy.ops.object.mode_set(mode='OBJECT')
assert O.mode == 'OBJECT', O.mode
assert len(O.data.vertices) == EXPECT, ('Original changed', len(O.data.vertices))
assert O.data.users == 1 and not O.modifiers
was_hidden = (O.hide_get(), O.hide_viewport)
O.hide_set(False); O.hide_viewport = False
others = {n: len(bpy.data.objects[n].data.vertices) for n in ('Knight_Work', 'Ref_DogKnight')}
t = time.time()
M = O.modifiers.new('dec', 'DECIMATE'); M.decimate_type = 'COLLAPSE'; M.ratio = RATIO
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
new = bpy.data.meshes.new_from_object(O.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
O.modifiers.remove(M)
assert 0 < len(new.polygons) < 0.2 * 1972389, ('decimate no effect', len(new.polygons))
old = O.data; n = old.name; O.data = new
assert O.data is new and len(O.data.vertices) == len(new.vertices)
bpy.data.meshes.remove(old); new.name = n
O.hide_set(was_hidden[0]); O.hide_viewport = was_hidden[1]
for k, v in others.items():
    assert len(bpy.data.objects[k].data.vertices) == v, ('other chat changed', k)
print('Original', len(O.data.vertices), 'v', len(O.data.polygons), 'f', 'secs', round(time.time() - t, 1), 'others', others)
bpy.ops.wm.save_mainfile()
print('saved', bpy.data.filepath, 'dirty', bpy.data.is_dirty)
