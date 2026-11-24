import bpy, numpy as np, json
from mathutils.kdtree import KDTree
from mathutils import Vector
from pathlib import Path
obj=bpy.data.objects['_SC_Rest_Rebuild']
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
was_edit=obj.mode=='EDIT'
if was_edit:bpy.ops.object.mode_set(mode='OBJECT')
coords=np.array([[288.814208984375,31.772123336791992,309.34344482421875],[288.7518310546875,31.71763801574707,309.5939636230469],[288.6953430175781,31.666555404663086,309.84368896484375],[288.82708740234375,31.6156063079834,309.3435363769531],[288.3166198730469,32.73234939575195,309.3428649902344],[288.27166748046875,32.669960021972656,309.57208251953125],[288.1739501953125,32.66841125488281,309.8442077636719],[288.0724792480469,32.84127426147461,309.843994140625],[289.75189208984375,30.00179672241211,308.9134521484375],[289.2596435546875,30.769453048706055,309.4623718261719],[289.2790222167969,30.971036911010742,309.0927734375],[289.22320556640625,30.887916564941406,309.36474609375],[289.3537292480469,30.635433197021484,309.09259033203125],[289.265380859375,30.640060424804688,309.36505126953125],[289.3474426269531,30.845056533813477,309.0926513671875],[289.2945251464844,30.79938316345215,309.29443359375],[289.86138916015625,30.313339233398438,308.1871032714844],[289.82586669921875,30.27460479736328,308.340087890625],[289.76507568359375,30.210031509399414,308.5902099609375],[289.710693359375,30.133026123046875,308.8341064453125],[289.89080810546875,30.14841651916504,308.34027099609375],[289.8309326171875,30.08386993408203,308.5901794433594],[289.7900695800781,30.04233169555664,308.7455749511719]])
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
