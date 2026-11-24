import bpy, numpy as np, sys
a=sys.argv[sys.argv.index('--')+1:]; src,dst,target=a[0],a[1],int(a[2])
d=np.load(src); v,t=d['v'],d['t']
me=bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel().astype(np.float32))
me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32)); me.update()
o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o
m=o.modifiers.new('d','DECIMATE'); m.ratio=target/len(t); m.use_collapse_triangulate=True
dg=bpy.context.evaluated_depsgraph_get(); em=o.evaluated_get(dg).to_mesh(); em.calc_loop_triangles()
V=np.zeros(len(em.vertices)*3); em.vertices.foreach_get('co',V); T=np.zeros(len(em.loop_triangles)*3,np.int32); em.loop_triangles.foreach_get('vertices',T)
np.savez(dst,v=V.reshape(-1,3),t=T.reshape(-1,3)); print('decimated',len(T)//3)
