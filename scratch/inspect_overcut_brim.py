import bpy,ast,json,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
p=ast.literal_eval(Path(r'C:\Users\eduar\.codex/attachments/0d1b3b15-fe49-43c6-8d94-af57188dd992/Pasted text.txt').read_text())
front=Vector((33.8,-85.9,0)).normalized();u=Vector((-front.y,front.x,0));base=Vector((200.942952,-52.8,0))
print('file',bpy.data.filepath,'mode',bpy.context.mode,'active',bpy.context.active_object.name)
print('picks',len(p),'bounds',[(min(q[i] for q in p),max(q[i] for q in p)) for i in range(3)])
print('depth range',min(-(Vector(q)-base).dot(front) for q in p),max(-(Vector(q)-base).dot(front) for q in p))
print('u range',min((Vector(q)-base).dot(u) for q in p),max((Vector(q)-base).dot(u) for q in p))
for name in ['_SC_Piece','_SC_Rest','PlushHat']:
 o=bpy.data.objects[name];kd=KDTree(len(o.data.vertices))
 for v in o.data.vertices:kd.insert(o.matrix_world@v.co,v.index)
 kd.balance();ds=[kd.find(Vector(q))[2] for q in p]
 print(name,'matches',sum(d<.002 for d in ds),'max distance',max(ds))
Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\brim_overcut_picks.json').write_text(json.dumps(p,indent=2))
for i,q in enumerate(p):
 if i<20:print(q)
