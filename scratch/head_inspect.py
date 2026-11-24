import bpy,json
from mathutils import Vector
print('FILE',bpy.data.filepath,'MODE',bpy.context.mode,'ACTIVE',bpy.context.active_object.name if bpy.context.active_object else None)
for o in bpy.context.scene.objects:
 if o.type=='MESH' and (not o.hide_get() or o.name=='head_BACKUP'):
  vs=[o.matrix_world@Vector(c) for c in o.bound_box]
  print(o.name,len(o.data.vertices),'bounds',[[round(min(v[i] for v in vs),3),round(max(v[i] for v in vs),3)] for i in range(3)])
print('FILTER',[(p.identifier,p.type) for p in bpy.ops.sculpt.mesh_filter.get_rna_type().properties])
