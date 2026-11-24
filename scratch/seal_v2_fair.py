import bpy,numpy as np,json
obj=bpy.data.objects['hat_seal_v2_candidate'];n=len(obj.data.vertices);a=np.empty(n*3);obj.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(obj.matrix_world);w=a@m[:3,:3].T+m[:3,3];orig=w.copy();Z=264.98076293945312
edges=np.empty(len(obj.data.edges)*2,dtype=np.int32);obj.data.edges.foreach_get('vertices',edges);edges=edges.reshape(-1,2)
d=np.minimum(np.linalg.norm(w[:,:2]-[201,-51.5],axis=1)/7,np.linalg.norm(w[:,:2]-[297,27],axis=1)/7)
wt=np.clip((1-d)/.5,0,1);wt=wt*wt*(3-2*wt);wt*=np.clip((269-w[:,2])/1.5,0,1);wt[w[:,2]<Z+.0001]=0
# Ignore cap diagonals and fixed far edges.
edges=edges[np.any(wt[edges]>0,axis=1)];cnt=np.bincount(edges.ravel(),minlength=n);ids=np.where((wt>0)&(cnt>0))[0]
for _ in range(140):
 sums=np.zeros((n,3));np.add.at(sums,edges[:,0],w[edges[:,1]]);np.add.at(sums,edges[:,1],w[edges[:,0]])
 w[ids]+=.4*wt[ids,None]*(sums[ids]/cnt[ids,None]-w[ids]);w[ids,2]=np.maximum(w[ids,2],Z)
inv=np.linalg.inv(m);a[ids]=w[ids]@inv[:3,:3].T+inv[:3,3];obj.data.vertices.foreach_set('co',a.ravel());obj.data.update();print('corner fairing max mm',np.linalg.norm(w-orig,axis=1).max())
