# biharmonic fairing of zone (interior verts), uniform graph Laplacian, rest + boundary fixed. Backup to PREV_Shoulder_R3_prefair
import bpy, bmesh, numpy as np
P=globals().get('PRM',{}); Bc=np.array(P.get('zc',(187.5,25.5,79.5))); RAD=P.get('rad',11.0); DZ=P.get('dz',4.0)
o=bpy.data.objects['PREV_Shoulder_R3']
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
if 'PREV_Shoulder_R3_prefair' not in bpy.data.objects:
    b=o.copy(); b.data=o.data.copy(); b.name='PREV_Shoulder_R3_prefair'; bpy.context.scene.collection.objects.link(b); b.hide_set(True); b.hide_render=True
bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
X=np.array([v.co for v in bm.verts]); N=len(X)
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
free=[v.index for v in bm.verts if not v.is_boundary and np.linalg.norm(X[v.index]-Bc)<RAD and (X[v.index]-c)@n>DZ]
fs=set(free); nb={v.index:[e.other_vert(v).index for e in v.link_edges] for v in bm.verts}
rows=set(free)
for i in free:
    for j in nb[i]:
        if not bm.verts[j].is_boundary: rows.add(j)
rows=sorted(rows); fi={k:t for t,k in enumerate(free)}
A=np.zeros((len(rows),len(free))); Bm=np.zeros((len(rows),3))
for r,i in enumerate(rows):
    coef={i:1.0}; d=len(nb[i])
    for j in nb[i]: coef[j]=coef.get(j,0)-1.0/d
    # L row of Laplacian applied to Laplacian: L(Lx)_i approx -> use E=sum |Lx|^2 over rows (first-order biharmonic LSQ)
    for j,w in coef.items():
        if j in fi: A[r,fi[j]]+=w
        else: Bm[r]-=w*X[j]
sol,*_=np.linalg.lstsq(A,Bm,rcond=None)
mv=np.linalg.norm(sol-X[free],axis=1)
for k,i in enumerate(free): bm.verts[i].co=sol[k]
bm.to_mesh(o.data); o.data.update(); bm.free()
print('free',len(free),'rows',len(rows),'move max',round(mv.max(),2),'mean',round(mv.mean(),2))
