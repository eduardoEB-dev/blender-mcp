import bpy,bmesh,numpy as np,json
from pathlib import Path
from collections import Counter
W=Path(r'G:\Blender\blender-mcp\scratch\head_cluster_work');o=bpy.data.objects['head_PRE_FOLDED_CLUSTER_BACKUP'];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();face_sets=[]
for label in json.load(open(W/'config.json')):
 a=np.load(W/(label+'_fit.npz'));allowed=set(int(i) for i in a['allowed']);fs={f for f in bm.faces if any(v.index in allowed for v in f.verts)};edges=[e for e in bm.edges if sum(f in fs for f in e.link_faces)==1];ad={}
 for e in edges:
  i,j=[v.index for v in e.verts];ad.setdefault(i,[]).append(j);ad.setdefault(j,[]).append(i)
 print(label,'faces',len(fs),'boundary',len(edges),'degrees',dict(Counter(map(len,ad.values()))));assert all(len(v)==2 for v in ad.values())
 loop=[next(iter(ad))];prev=-1
 while True:
  nxt=next(v for v in ad[loop[-1]] if v!=prev)
  if nxt==loop[0]:break
  prev=loop[-1];loop.append(nxt)
 assert len(loop)==len(ad),'Multiple boundary loops'
 assert not any(fs&other for other in face_sets),'Patch overlap';face_sets.append(fs)
 np.savez(W/(label+'_patch_source.npz'),faces=np.array([f.index for f in fs]),loop=loop)
bm.free()
