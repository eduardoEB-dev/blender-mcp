import bpy,bmesh,numpy as np
from collections import Counter
for name in ['EyeL_dome','EyeL_black','EyeR_dome','EyeR_black']:
 s=np.load('G:/Blender/blender-mcp/scratch/'+name+'_side_source.npz');w=s['w'];n=s['n'];d=w@n;plane=d.max();bm=bmesh.new();bm.from_mesh(bpy.data.objects[name].data);bm.verts.ensure_lookup_table()
 planar={f for f in bm.faces if all(d[v.index]>plane-.003 for v in f.verts)}
 ed=[e for e in bm.edges if sum(f in planar for f in e.link_faces)==1];ad={}
 for e in ed:
  a,b=[v.index for v in e.verts];ad.setdefault(a,[]).append(b);ad.setdefault(b,[]).append(a)
 print(name,'plane faces',len(planar),'boundary',len(ed),'degrees',dict(Counter(map(len,ad.values()))))
 assert all(len(v)==2 for v in ad.values())
 loops=[];remaining=set(ad)
 while remaining:
  seed=next(iter(remaining));loop=[seed];prev=-1
  while True:
   nxt=next(v for v in ad[loop[-1]] if v!=prev)
   if nxt==seed:break
   prev=loop[-1];loop.append(nxt)
  remaining-=set(loop);loops.append(loop)
 print('loops',[(len(l),np.ptp(w[l],axis=0).round(3).tolist()) for l in loops])
 np.savez('G:/Blender/blender-mcp/scratch/'+name+'_side_loops.npz',**{'loop'+str(i):l for i,l in enumerate(loops)});bm.free()
