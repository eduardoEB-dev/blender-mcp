import bpy
print(bpy.data.filepath)
for o in bpy.data.objects:
    if o.type=='MESH' and o.visible_get():
        bb=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]
        mn=[round(min(v[i] for v in bb),1) for i in range(3)];mx=[round(max(v[i] for v in bb),1) for i in range(3)]
        print(o.name,o.mode,len(o.data.vertices),mn,mx)
