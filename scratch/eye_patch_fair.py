import bpy,numpy as np,json
from mathutils import Vector
obj=bpy.data.objects['_EYE_POSE_Head'];me=obj.data;n=len(me.vertices);a=np.empty(n*3);me.vertices.foreach_get('co',a);a=a.reshape(-1,3);M=np.array(obj.matrix_world);w=a@M[:3,:3].T+M[:3,3];start=w.copy();mask=np.array([x.value for x in me.attributes['eye_seat_patch'].data])>0;ids=np.where(mask)[0]
edges=np.empty(len(me.edges)*2,dtype=np.int32);me.edges.foreach_get('vertices',edges);e=edges.reshape(-1,2);e=e[np.any(mask[e],axis=1)];count=np.bincount(e.ravel(),minlength=n)
for _ in range(75):
 sums=np.zeros((n,3));np.add.at(sums,e[:,0],w[e[:,1]]);np.add.at(sums,e[:,1],w[e[:,0]]);w[ids]+=.45*(sums[ids]/count[ids,None]-w[ids])
inv=np.linalg.inv(M);a[ids]=w[ids]@inv[:3,:3].T+inv[:3,3];me.vertices.foreach_set('co',a.ravel());me.update();print('head patch fair',len(ids),'max move',np.linalg.norm(w-start,axis=1).max())
