import bpy,bmesh,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
W=Path(r'G:\Blender\blender-mcp\scratch\head_cluster_work');assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
h=bpy.data.objects['PlushDog']
if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
assert not bpy.data.objects.get('head_PRE_FOLDED_CLUSTER_BACKUP'),'Cleanup backup already exists'
b=h.copy();b.data=h.data.copy();b.name='head_PRE_FOLDED_CLUSTER_BACKUP';bpy.context.scene.collection.objects.link(b);b.hide_set(True);b.hide_render=True
bm=bmesh.new();bm.from_mesh(b.data);bm.verts.ensure_lookup_table();bm.normal_update();M=h.matrix_world;N=M.to_3x3().inverted().transposed();world=np.array([(M@v.co)[:] for v in bm.verts]);norm=np.array([(N@v.normal).normalized()[:] for v in bm.verts]);kd=KDTree(len(world))
for i,p in enumerate(world):kd.insert(Vector(p),i)
kd.balance();np.savez(W/'source.npz',w=world,normals=norm,M=np.array(M))
for label,coords in json.load(open(W/'config.json')).items():
 pts=np.array(coords);hits=[kd.find(Vector(p)) for p in pts];assert max(x[2] for x in hits)<.001
 ids=np.array([x[1] for x in hits]);n=np.median(norm[ids],axis=0);n/=np.linalg.norm(n);origin=pts.mean(0);local=np.where(np.linalg.norm(world-origin,axis=1)<9)[0]
 np.savez(W/(label+'_seed.npz'),pts=pts,ids=ids,n=n,origin=origin,local=local)
 print(label,'matched',len(ids),'normal',n.round(4).tolist(),'local vertices',len(local))
bm.free();print('backup',b.name,'source vertices',len(world))
