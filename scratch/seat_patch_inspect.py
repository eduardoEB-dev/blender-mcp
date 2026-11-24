import bpy,bmesh,numpy as np,json
from mathutils import Vector
x=bpy.data.objects['PlushDog'];src=bpy.data.objects['head_PRE_SEAT_SMOOTH_BACKUP']
x.data=src.data.copy()
bm=bmesh.new();bm.from_mesh(src.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
w=np.array([(x.matrix_world@v.co)[:] for v in bm.verts]);xx,yy,zz=w.T;mid=242.86794281
qL=((xx-225.279)/15.5)**2+((zz-245.9)/15)**2;qR=((xx-260.457)/15.5)**2+((zz-245.9)/15)**2;qn=((xx-mid)/14.8)**2+((zz-223.24)/10.2)**2
inside=(((np.minimum(qL,qR)<2.12)&(yy<-32)&(zz>223)&(zz<264))|((qn<2.40)&(yy<-59)))
band=(abs(xx-mid)<=7.44)&(zz<=213.36)&(zz>=180)&(yy<-35)
inside&=~band
fs={f for f in bm.faces if all(inside[v.index] for v in f.verts)}
bd=[e for e in bm.edges if sum(f in fs for f in e.link_faces)==1]
from collections import Counter
cnt=Counter(v.index for e in bd for v in e.verts)
print('REMOVAL faces',len(fs),'boundary',len(bd),'branch',dict(Counter(cnt.values())))
# Boundary connected components.
remaining=set(v for e in bd for v in e.verts);ad={v:[] for v in remaining}
for e in bd:
 a,b=e.verts;ad[a].append(b);ad[b].append(a)
comps=[]
while remaining:
 seed=next(iter(remaining));seen={seed};stack=[seed]
 while stack:
  for v in ad[stack.pop()]:
   if v not in seen:seen.add(v);stack.append(v)
 remaining-=seen;comps.append(seen)
print('BOUNDARY components',[(len(c),[np.min(w[[v.index for v in c]],axis=0).round(2).tolist(),np.max(w[[v.index for v in c]],axis=0).round(2).tolist()]) for c in comps])
np.savez(r'D:\Blender\blender-mcp\scratch\seat_patch_source.npz',w=w,inside=inside,faces=np.array([f.index for f in fs]),bd=np.array([[v.index for v in e.verts] for e in bd]))
bm.free()
