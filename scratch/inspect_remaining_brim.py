import bpy,ast,json,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
P=ast.literal_eval(Path(r'C:\Users\eduar\.codex/attachments/d5b3e4d9-8573-4704-8877-324ef1dade6f/Pasted text.txt').read_text())
print('file',bpy.data.filepath,'mode',bpy.context.mode,'active',bpy.context.active_object.name)
print('pick count',len(P),'bounds',[(min(p[i] for p in P),max(p[i] for p in P)) for i in range(3)])
front=Vector((33.8,-85.9,0)).normalized();u=Vector((-front.y,front.x,0));base=Vector((200.942952,-52.8,0))
print('pick back depths',min(-(Vector(p)-base).dot(front) for p in P),max(-(Vector(p)-base).dot(front) for p in P))
print('pick u limits',min((Vector(p)-base).dot(u) for p in P),max((Vector(p)-base).dot(u) for p in P))
for name in ['_SC_Rest','_SC_Piece','PlushHat']:
 o=bpy.data.objects[name];kd=KDTree(len(o.data.vertices))
 for v in o.data.vertices:kd.insert(o.matrix_world@v.co,v.index)
 kd.balance();ds=[kd.find(Vector(p))[2] for p in P]
 print(name,'matches',sum(d<.002 for d in ds),'max vertex distance',max(ds),'props',dict(o.items()))
Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\brim_remaining_picks.json').write_text(json.dumps(P,indent=2))
