import bpy,bmesh
o=bpy.data.objects['_HatForwardRecessWork'];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
seen=set()
for v in bm.verts:
 if v.index in seen: continue
 stack=[v];c=[];seen.add(v.index)
 while stack:
  q=stack.pop();c.append(q)
  for e in q.link_edges:
   w=e.other_vert(q)
   if w.index not in seen: seen.add(w.index);stack.append(w)
 pts=[o.matrix_world@q.co for q in c]
 print('shell vertices',len(c),'bounds',[(round(min(p[i] for p in pts),5),round(max(p[i] for p in pts),5)) for i in range(3)])
bm.free()
