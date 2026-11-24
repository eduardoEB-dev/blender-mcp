import bpy,bmesh,numpy as np
from mathutils import Vector
from collections import Counter
n=np.array([.01191,.91359,-.40647]);n/=np.linalg.norm(n)
o=bpy.data.objects['PlushNose'];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();w=np.array([(o.matrix_world@v.co)[:] for v in bm.verts]);d=w@n;plane=d.max()
planar={f for f in bm.faces if all(d[v.index]>plane-.003 for v in f.verts)}
ed=[e for e in bm.edges if sum(f in planar for f in e.link_faces)==1]
ad={}
for e in ed:
 a,b=[v.index for v in e.verts];ad.setdefault(a,[]).append(b);ad.setdefault(b,[]).append(a)
print('plane',len(planar),'boundary',len(ed),'degrees',Counter(map(len,ad.values())))
loops=[];remaining=set(ad)
while remaining:
 seed=next(iter(remaining));loop=[seed];prev=-1
 while True:
  nxt=next(v for v in ad[loop[-1]] if v!=prev)
  if nxt==seed:break
  prev=loop[-1];loop.append(nxt)
 remaining-=set(loop);loops.append(loop)
print('loops',[(len(l),w[l].min(0).tolist(),w[l].max(0).tolist()) for l in loops])
np.savez(r'D:\Blender\blender-mcp\scratch\nose_outline_loops.npz',**{'loop'+str(i):l for i,l in enumerate(loops)})
bm.free()
