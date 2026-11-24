import bpy, numpy as np
print(bpy.data.filepath)
o=bpy.context.active_object
print('active',o.name if o else None, o.mode if o else None)
for ob in bpy.data.objects:
    if ob.type=='MESH' and ob.visible_get():
        print(ob.name, len(ob.data.vertices), [round(v,1) for v in ob.matrix_world.translation])
