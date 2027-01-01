# scalar biharmonic fairing of radial distance rho from dome centre CC; verts move along own ray only. restores from _prefair first
import bpy, bmesh, numpy as np
P=globals().get('PRM',{}); Bc=np.array(P.get('zc',(187.5,25.5,79.5))); RAD=P.get('rad',11.0); DZ=P.get('dz',4.0)
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
CC=np.array(P.get('cc',tuple(c+4*n)))
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
o=bpy.data.objects['PREV_Shoulder_R3']; src=bpy.data.objects['PREV_Shoulder_R3_prefair']
o.data=src.data.copy(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
X=np.array([v.co for v in bm.verts]); D=X-CC; rho=np.linalg.norm(D,axis=1); U=D/rho[:,None]
free=[v.index for v in bm.verts if not v.is_boundary and np.linalg.norm(X[v.index]-Bc)<RAD and (X[v.index]-c)@n>DZ]
nb={v.index:[e.other_vert(v).index for e in v.link_edges] for v in bm.verts}
# cotan-free: inverse-distance weights (less bias on uneven grid)
rows=set(free)
for i in free:
    for j in nb[i]:
        if not bm.verts[j].is_boundary: rows.add(j)
rows=sorted(rows); fi={k:t for t,k in enumerate(free)}
A=np.zeros((len(rows),len(free))); b=np.zeros(len(rows))
for r,i in enumerate(rows):
    ws=np.array([1/max(np.linalg.norm(X[j]-X[i]),1e-6) for j in nb[i]]); ws/=ws.sum()
    coef={i:1.0}
    for j,wj in zip(nb[i],ws): coef[j]=coef.get(j,0)-wj
    for j,w in coef.items():
        if j in fi: A[r,fi[j]]+=w
        else: b[r]-=w*rho[j]
sol,*_=np.linalg.lstsq(A,b,rcond=None)
mv=sol-rho[free]
for k,i in enumerate(free): bm.verts[i].co=CC+U[i]*sol[k]
bm.to_mesh(o.data); o.data.update(); bm.free()
print('free',len(free),'move in/out max',round(mv.min(),2),round(mv.max(),2),'mean abs',round(np.abs(mv).mean(),2))
