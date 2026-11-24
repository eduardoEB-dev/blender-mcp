import bpy
from mathutils import Vector
print('file',bpy.data.filepath)
for o in bpy.data.objects:
 if o.type=='MESH' and (not o.hide_get() or any(k in o.name.lower() for k in ['bowl','dowel','head','hat'])):
  pts=[o.matrix_world@Vector(p) for p in o.bound_box]
  print(o.name,'hide',o.hide_get(),'loc',list(o.location),'bounds',[(round(min(p[i] for p in pts),3),round(max(p[i] for p in pts),3)) for i in range(3)],'mod',[(m.name,m.type) for m in o.modifiers])
