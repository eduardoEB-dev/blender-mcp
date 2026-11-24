import bpy, numpy as np, json
from mathutils.kdtree import KDTree
from mathutils import Vector
from pathlib import Path
obj=bpy.data.objects['_SC_Rest_Rebuild']
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
was_edit=obj.mode=='EDIT'
if was_edit:bpy.ops.object.mode_set(mode='OBJECT')
coords=np.array([[290.5774841308594,29.265607833862305,307.272705078125],[290.5110168457031,29.177841186523438,307.5508117675781],[290.67291259765625,29.1536865234375,307.1150207519531],[290.5986022949219,29.08224868774414,307.3800354003906],[290.5617980957031,29.048900604248047,307.52825927734375],[291.02447509765625,28.258161544799805,306.9089050292969],[290.9801940917969,28.210554122924805,307.0911560058594],[291.0372619628906,28.08490562438965,307.09124755859375]])
n=len(obj.data.vertices)
a=np.empty(n*3,dtype=np.float64);obj.data.vertices.foreach_get('co',a);a=a.reshape(-1,3)
m=np.array(obj.matrix_world);world=a@m[:3,:3].T+m[:3,3]
k=KDTree(len(coords))
for i,p in enumerate(coords):k.insert(Vector(p),i)
k.balance()
candidate=np.where(np.all((world>=coords.min(axis=0)-2)&(world<=coords.max(axis=0)+2),axis=1))[0]
d=np.full(n,100.)
for i in candidate:d[i]=k.find(Vector(world[i]))[2]
assert d.min()<0.5, 'Reference points do not match current hat; no change applied'
w=np.clip(1-d/2,0,1);w=w*w*(3-2*w)
ids=np.where(w>0)[0]
backup=obj.copy();backup.data=obj.data.copy();backup.name='hat_COORD_SMOOTH_BACKUP';bpy.context.collection.objects.link(backup);backup.hide_set(True);backup.hide_render=True
edges=np.empty(len(obj.data.edges)*2,dtype=np.int32);obj.data.edges.foreach_get('vertices',edges);edges=edges.reshape(-1,2)
edges=edges[np.any(w[edges]>0,axis=1)]
count=np.bincount(edges.ravel(),minlength=n)
original=world.copy()
for step in range(24):
 sums=np.zeros((n,3))
 np.add.at(sums,edges[:,0],world[edges[:,1]])
 np.add.at(sums,edges[:,1],world[edges[:,0]])
 delta=(sums[ids]/count[ids,None]-world[ids])* (0.45*w[ids,None])
 world[ids]+=delta
 offset=world[ids]-original[ids];length=np.linalg.norm(offset,axis=1)
 world[ids]=original[ids]+offset*np.minimum(1,0.45/np.maximum(length,1e-12))[:,None]
inv=np.linalg.inv(m);local=world[ids]@inv[:3,:3].T+inv[:3,3]
a[ids]=local
obj.data.vertices.foreach_set('co',a.ravel());obj.data.update()
print(json.dumps({'affected_vertices':len(ids),'max_move_mm':float(np.linalg.norm(world-original,axis=1).max()),'backup':backup.name,'saved':False}))

if was_edit:bpy.ops.object.mode_set(mode='EDIT')
