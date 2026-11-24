import bpy,bmesh,json
for name in ['head_PRE_GLUE_CLEARANCE_BACKUP','PlushDog']:
 bm=bmesh.new();bm.from_mesh(bpy.data.objects[name].data)
 for v in bm.verts:v.tag=False
 comps=[]
 for v in bm.verts:
  if v.tag:continue
  v.tag=True;stack=[v];seen=[];faces=set()
  while stack:
   a=stack.pop();seen.append(a);faces.update(a.link_faces)
   for e in a.link_edges:
    for b in e.verts:
     if not b.tag:b.tag=True;stack.append(b)
  comps.append((len(seen),len(faces)))
 print(name,'components',len(comps),'large',sorted(comps,reverse=True)[:5],'loose_vertices',sum(a for a,b in comps if b==0))
 bm.free()
