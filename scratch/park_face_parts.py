import bpy,json
from mathutils import Matrix,Vector
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
names=['EyeL_dome','EyeL_black','EyeR_dome','EyeR_black','PlushNose']
assert bpy.context.mode=='OBJECT','Please leave current edit operation before moving assemblies'
parts=[bpy.data.objects[n] for n in names]
key='face_seat_original_world_matrix'
assert not any(key in o for o in parts),'Parts already parked; refusing to move again'
# Snapshot all world matrices first, so parent relationships cannot double the translation.
original={o.name:o.matrix_world.copy() for o in parts}
for o in parts:
 o[key]=[float(original[o.name][r][c]) for r in range(4) for c in range(4)]
 o['face_seat_park_offset']=[400.0,0.0,0.0]
for o in sorted(parts,key=lambda o:len(o.parent_recursive)):
 o.matrix_world=Matrix.Translation(Vector((400,0,0)))@original[o.name]
bpy.context.view_layer.update()
for o in parts:
 expect=Matrix.Translation(Vector((400,0,0)))@original[o.name]
 assert max(abs(o.matrix_world[r][c]-expect[r][c]) for r in range(4) for c in range(4))<0.0001
for o in bpy.context.selected_objects:o.select_set(False)
head=bpy.data.objects['PlushDog'];head.select_set(True);bpy.context.view_layer.objects.active=head
print(json.dumps({'moved':names,'offset_world':[400,0,0],'original_positions_stored':True,'active':head.name,'mode':head.mode,'head_mesh_unchanged':True}))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
