import bpy,json
from mathutils import Vector
print(json.dumps([{'name':o.name,'verts':len(o.data.vertices),'matrix':[list(r) for r in o.matrix_world],'bounds':[[min((o.matrix_world@Vector(v))[i] for v in o.bound_box) for i in range(3)],[max((o.matrix_world@Vector(v))[i] for v in o.bound_box) for i in range(3)]],'hidden':o.hide_get()} for o in bpy.data.objects if o.type=='MESH' and o.name in ['PlushDog2','PlushHat','_SC_Rest','_SC_Rest_Rebuild','PlushDog']]))
