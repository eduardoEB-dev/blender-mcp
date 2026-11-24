import bpy,numpy as np,json
obj=bpy.data.objects['_SC_Rest_Rebuild'];assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
bk=bpy.data.objects.get('hat_BEFORE_EDGE_DROP_FIX')
if bk:obj.data=bk.data.copy()
else:
 bk=obj.copy();bk.data=obj.data.copy();bk.name='hat_BEFORE_EDGE_DROP_FIX'
 for c in obj.users_collection:c.objects.link(bk)
 bk.hide_set(True);bk.hide_render=True
n=len(obj.data.vertices);a=np.empty(n*3);obj.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(obj.matrix_world);w=a@m[:3,:3].T+m[:3,3];orig=w.copy();Z=264.98076293945312
# Smooth the folded rebuilt strip using its quad grid, excluding bottom cap diagonals.
edges=set()
for f in obj.data.polygons:
 if len(f.vertices)==4:
  vs=list(f.vertices)
  if np.max(w[vs,2])<268.2:
   for i in range(4):edges.add(tuple(sorted((vs[i],vs[(i+1)%4]))))
e=np.array(list(edges),dtype=int)
d=np.minimum(np.linalg.norm(w[:,:2]-[200.5,-51.5],axis=1)/6,np.linalg.norm(w[:,:2]-[296.5,27.2],axis=1)/7)
wt=np.clip((1-d)/.45,0,1);wt=wt*wt*(3-2*wt);wt*=np.clip((268.0-w[:,2])/1.0,0,1)
e=e[np.any(wt[e]>0,axis=1)];ids=np.unique(e);count=np.bincount(e.ravel(),minlength=n);ids=ids[(count[ids]>0)&(wt[ids]>0)];floor=np.abs(orig[ids,2]-Z)<.001
for step in range(180):
 sums=np.zeros((n,3));np.add.at(sums,e[:,0],w[e[:,1]]);np.add.at(sums,e[:,1],w[e[:,0]])
 w[ids]+=.5*wt[ids,None]*(sums[ids]/count[ids,None]-w[ids]);w[ids[floor],2]=Z;w[ids,2]=np.maximum(w[ids,2],Z)
inv=np.linalg.inv(m);a[ids]=w[ids]@inv[:3,:3].T+inv[:3,3];obj.data.vertices.foreach_set('co',a.ravel());obj.data.update()
print(json.dumps({'changed':len(ids),'max_move':float(np.linalg.norm(w-orig,axis=1).max()),'saved':False}))
