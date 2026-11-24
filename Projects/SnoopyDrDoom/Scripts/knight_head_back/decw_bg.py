import bpy, numpy as np, sys
from mathutils.kdtree import KDTree
a=sys.argv[sys.argv.index('--')+1:]; src,dst,target,protect,R=a[0],a[1],int(a[2]),a[3],float(a[4])
d=np.load(src); v,t=d['v'],d['t']; P=np.load(protect)['v']
me=bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel().astype(np.float32))
me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32)); me.update()
o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o)
kd=KDTree(len(P)); [kd.insert(p,i) for i,p in enumerate(P)]; kd.balance()
vg=o.vertex_groups.new(name='keep')
idx=[i for i,p in enumerate(v) if kd.find(p)[2]<R]; vg.add(idx,1.0,'REPLACE')
print('protected verts',len(idx))
m=o.modifiers.new('d','DECIMATE'); m.ratio=target/len(t); m.vertex_group='keep'; m.invert_vertex_group=True; m.vertex_group_factor=1000.0; m.use_collapse_triangulate=True
dg=bpy.context.evaluated_depsgraph_get(); em=o.evaluated_get(dg).to_mesh(); em.calc_loop_triangles()
V=np.zeros(len(em.vertices)*3); em.vertices.foreach_get('co',V); T=np.zeros(len(em.loop_triangles)*3,np.int32); em.loop_triangles.foreach_get('vertices',T)
np.savez(dst,v=V.reshape(-1,3),t=T.reshape(-1,3)); print('decimated',len(T)//3)
