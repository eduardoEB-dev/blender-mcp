import bpy,bmesh,numpy as np,json,os
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
print('active',bpy.context.active_object.name,'mode',bpy.context.mode)
for name,n in [('EyeL_dome',(.25256,.91693,-.30897)),('EyeL_black',(.25256,.91693,-.30897)),('EyeR_dome',(-.25256,.91693,-.30897)),('EyeR_black',(-.25256,.91693,-.30897))]:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.normal_update();w=np.array([(o.matrix_world@v.co)[:] for v in bm.verts]);n=np.array(n);n/=np.linalg.norm(n);d=w@n
 print(name,len(w),'matrix',[list(r) for r in o.matrix_world],'depth',np.percentile(d,[0,10,50,90,100]).tolist(),'bad',sum(not e.is_manifold for e in bm.edges))
 me=o.data;me.calc_loop_triangles()
 np.savez('D:/Blender/blender-mcp/scratch/'+name+'_side_source.npz',w=w,n=n,M=np.array(o.matrix_world),f=np.array([t.vertices[:] for t in me.loop_triangles]),e=np.array([[v.index for v in e.verts] for e in bm.edges]))
 bm.free()

