import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
o=bpy.data.objects['HatCuff']
for ob in bpy.context.view_layer.objects: ob.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o
md=o.modifiers.new('dc','DECIMATE'); md.ratio=120000/len(o.data.polygons)
with bpy.context.temp_override(active_object=o, object=o):
    bpy.ops.object.modifier_apply(modifier='dc')
me=o.data; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
bm=bmesh.new(); bm.from_mesh(me); nm=sum(1 for e in bm.edges if not e.is_manifold)
M=np.array(o.matrix_world); n=len(me.vertices); v=np.empty(n*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
d=np.load('C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/4f83fb8d-4c15-40a8-bf3b-ae762dd7d0ea/scratchpad/hat/cuff_post_smooth.npz'); bvh=BVHTree.FromPolygons(d['v'].tolist(),d['f'].tolist())
dist=np.array([bvh.find_nearest(p)[3] for p in v[::5]])
print('faces',len(me.polygons),'verts',n,'nonmanifold',nm,'dev p50 %.3f p99 %.3f max %.3f'%(np.median(dist),np.percentile(dist,99),dist.max()))
