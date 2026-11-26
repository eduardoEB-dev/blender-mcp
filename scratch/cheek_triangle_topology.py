import bpy,bmesh,numpy as np
h=bpy.data.objects['PlushDog'];s=np.load(r'G:\Blender\blender-mcp\scratch\cheek_triangle_source.npz');bm=bmesh.new();bm.from_mesh(bpy.data.objects['head_CHEEK_BACKUP'].data);bm.verts.ensure_lookup_table();bm.normal_update();local=set(int(i) for i in s['local']);seed=set(int(i) for i in s['ids'])
for v in bm.verts:v.tag=False
for v in bm.verts:
 if v.tag:continue
 v.tag=True;stack=[v];seen=[]
 while stack:
  q=stack.pop();seen.append(q)
  for e in q.link_edges:
   for x in e.verts:
    if not x.tag:x.tag=True;stack.append(x)
 ids={v.index for v in seen}
 if ids&local:print('component',len(seen),'local vertices',sorted(ids&local),'target vertices',sorted(ids&seed))
# Inspect incident geometry of the most anomalous selected vertex.
v=bm.verts[9102];print('vertex9102 degree',len(v.link_edges),'faces',[(f.index,len(f.verts),f.calc_area()*347.499176**2,[x.index for x in f.verts]) for f in v.link_faces]);bm.free()
