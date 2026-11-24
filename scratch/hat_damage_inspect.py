import bpy,bmesh,ast
from mathutils import Vector
from mathutils.kdtree import KDTree
p=ast.literal_eval(open(r'C:\Users\eduar\.codex/attachments/7014078b-64c9-4cc8-a852-6a2ebfb248fa/Pasted text.txt').read())
print('active',bpy.context.active_object.name,'mode',bpy.context.mode)
print('selection bounds',[(min(q[i] for q in p),max(q[i] for q in p)) for i in range(3)])
for name in ['PlushHat','_SC_Piece','_SC_Rest']:
 o=bpy.data.objects[name]; kd=KDTree(len(o.data.vertices))
 for v in o.data.vertices: kd.insert(o.matrix_world@v.co,v.index)
 kd.balance(); ds=[kd.find(Vector(q))[2] for q in p]
 print(name,'matches',sum(d<.002 for d in ds),'bounds',[(min((o.matrix_world@v.co)[i] for v in o.data.vertices),max((o.matrix_world@v.co)[i] for v in o.data.vertices)) for i in range(3)])
