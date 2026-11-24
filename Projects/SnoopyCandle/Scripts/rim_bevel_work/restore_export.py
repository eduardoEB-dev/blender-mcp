import bpy, bmesh, numpy as np
P='D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/rim_bevel_work/'
o=bpy.data.objects['_SC_Rest']; me=o.data; n=len(me.vertices)
M=np.array(o.matrix_world); Mi=np.linalg.inv(M)
W0=np.load(P+'hat_w.npy'); me.vertices.foreach_set('co',(W0@Mi[:3,:3].T+Mi[:3,3]).ravel()); me.update()
me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,np.int64); me.loop_triangles.foreach_get('vertices',T)
np.savez(P+'hat_orig.npz',V=W0,F=T.reshape(-1,3)); print(n,len(T)//3)
