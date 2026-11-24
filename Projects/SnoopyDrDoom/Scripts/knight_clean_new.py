# Clean restart: Knight_Clean = whole copy of Original_DogKnight at x 0. Every piece is cut from it into collection Clean; nothing reused from old cuts.
# Replaces any earlier Knight_Clean.
import bpy
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
assert bpy.context.mode == 'OBJECT', bpy.context.mode
O = bpy.data.objects['Original_DogKnight']; K = bpy.data.objects['Knight_Work']
assert len(O.data.vertices) == 98589, len(O.data.vertices)
old = bpy.data.objects.get('Knight_Clean')
if old:
    assert len(old.data.vertices) == 94103, len(old.data.vertices)   # only the first leg cut, nothing else lost
    m = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
col = bpy.data.collections.get('Clean') or bpy.data.collections.new('Clean')
if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
C = bpy.data.objects.new('Knight_Clean', O.data.copy()); C.data.name = 'Knight_Clean'
C.matrix_world = K.matrix_world.copy(); col.objects.link(C)
bpy.context.view_layer.update()
print('Knight_Clean', len(C.data.vertices), len(C.data.polygons), [c.name for c in C.users_collection])
