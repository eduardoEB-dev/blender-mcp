import bpy,bmesh
from mathutils import Vector
for name in ['_SC_Rest','_SC_Piece','_BE_brim','_BE_hat']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);bm.verts.ensure_lookup_table();seen=set();cs=[]
 for v in bm.verts:
  if v in seen:continue
  stack=[v];c=[];seen.add(v)
  while stack:
   q=stack.pop();c.append(q)
   for e in q.link_edges:
    w=e.other_vert(q)
    if w not in seen:seen.add(w);stack.append(w)
  fs=set(f for v in c for f in v.link_faces);bt=bmesh.new();origin=c[0].co;mp={v:bt.verts.new(v.co-origin) for v in c}
  volume=sum((f.verts[0].co-origin).dot((f.verts[i].co-origin).cross(f.verts[i+1].co-origin))/6 for f in fs for i in range(1,len(f.verts)-1))
  cs.append((len(c),abs(volume)));bt.free()
 bm.free();print(name, sorted(cs,reverse=True))

