import bpy, numpy as np, shutil
P='G:/Blender/blender-mcp/Projects/SnoopyCandle/'
bpy.ops.wm.save_as_mainfile(filepath=P+'Blender/SnoopyCandle_V4_pre_rim_bevel.blend', copy=True)
o=bpy.data.objects['_SC_Rest']; me=o.data; n=len(me.vertices)
idx=np.load(P+'Scripts/rim_bevel_work/fillet_idx.npy'); new=np.load(P+'Scripts/rim_bevel_work/fillet_new.npy')
co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
M=np.array(o.matrix_world); Mi=np.linalg.inv(M)
co[idx]=new@Mi[:3,:3].T+Mi[:3,3]
me.vertices.foreach_set('co',co.ravel()); me.update()
import bmesh; bm=bmesh.new(); bm.from_mesh(me)
bad=sum(1 for e in bm.edges if not e.is_manifold); print('verts',n,'nonmanifold',bad,'vol mm3',bm.calc_volume()*347.49918**3); bm.free()
