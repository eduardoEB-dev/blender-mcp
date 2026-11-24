# Put the leg cut on Original_DogKnight itself (x +200). Knight_Clean was the same mesh at x 0, so body mesh swaps in, pieces shift +200 and join RefOriginal.
# Hidden whole backup kept: Original_DogKnight_whole.
import bpy
from mathutils import Matrix
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
O = bpy.data.objects['Original_DogKnight']; C = bpy.data.objects['Knight_Clean']
assert O.mode == 'OBJECT'; assert len(O.data.vertices) == 98589, len(O.data.vertices); assert len(C.data.vertices) == 94103, len(C.data.vertices)
rc = bpy.data.collections['RefOriginal']; cl = bpy.data.collections['Clean']
b = O.copy(); b.data = O.data.copy(); b.name = 'Original_DogKnight_whole'; b.data.name = b.name
rc.objects.link(b); b.hide_set(True); b.hide_render = True
new = C.data; bpy.data.objects.remove(C); old = O.data; O.data = new; new.name = 'Original_DogKnight'; bpy.data.meshes.remove(old)
assert len(O.data.vertices) == 94103, 'swap failed'
T = Matrix.Translation((200, 0, 0))
pieces = ['Clean_Leg_R', 'GlueKey_Clean_Leg_R1', 'GlueKey_Clean_Leg_R2']
for n in pieces:
    p = bpy.data.objects[n]; p.matrix_world = T @ p.matrix_world
    cl.objects.unlink(p); rc.objects.link(p)
assert not cl.objects; bpy.data.collections.remove(cl)
vl = bpy.context.view_layer; vl.update()
for o in bpy.context.selected_objects: o.select_set(False)
L = bpy.data.objects['Clean_Leg_R']; vl.objects.active = L; L.select_set(True); vl.update()
print('Original', len(O.data.vertices), O.location[:], [round(x, 1) for x in O.dimensions])
print('Leg', [round((L.matrix_world @ __import__('mathutils').Vector(c))[0], 1) for c in (L.bound_box[0], L.bound_box[6])], [c.name for c in L.users_collection])
print('visible', [o.name for o in vl.objects if o.visible_get() and o.type == 'MESH'])
print('backup', len(b.data.vertices), b.hide_get(), 'Knight_Clean gone', 'Knight_Clean' not in bpy.data.objects)
bpy.ops.wm.save_mainfile(); print('saved')
