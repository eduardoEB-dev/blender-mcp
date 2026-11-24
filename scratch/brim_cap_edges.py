import bpy,bmesh
from mathutils import Vector
u=Vector((85.9,33.8,0)).normalized();nf=Vector((u.y,-u.x,0));base=Vector((200.942952,-52.8,0))
o=bpy.data.objects['_SC_Piece'];bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);bm.normal_update()
fs=set(f for f in bm.faces if f.normal.dot(-nf)>.99999 and all(abs((v.co-base).dot(nf))<.0002 for v in f.verts))
ed=[e for e in bm.edges if sum(f in fs for f in e.link_faces)==1]
vs=set(v for e in ed for v in e.verts)
print('faces',len(fs),'boundary edges',len(ed),'verts',len(vs),'degree counts',sorted(set(sum(e in ed for e in v.link_edges) for v in vs)))
seen=set();counts=[]
for v in vs:
 if v in seen:continue
 stack=[v];seen.add(v);c=0
 while stack:
  q=stack.pop();c+=1
  for e in q.link_edges:
   if e not in ed:continue
   w=e.other_vert(q)
   if w not in seen:seen.add(w);stack.append(w)
 counts.append(c)
print('boundary components',counts)
bm.free()

