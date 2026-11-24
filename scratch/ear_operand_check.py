import bpy,bmesh,json
from mathutils import Vector
report=[]
for name in ['PlushEarL','PlushEarR']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);report.append({'ear':name,'bad_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume()*o.matrix_world.determinant(),'z_bounds':[min((o.matrix_world@Vector(v)).z for v in o.bound_box),max((o.matrix_world@Vector(v)).z for v in o.bound_box)]});bm.free()
print(json.dumps(report))
