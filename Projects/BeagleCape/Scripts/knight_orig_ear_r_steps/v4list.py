import bpy
from mathutils import Vector
for o in bpy.data.objects:
    if o.type!='MESH': continue
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    mn=[round(min(b[i] for b in bb),1) for i in range(3)]; mx=[round(max(b[i] for b in bb),1) for i in range(3)]
    print('OBJ',o.name,len(o.data.vertices),'hid',o.hide_get(),mn,mx)
