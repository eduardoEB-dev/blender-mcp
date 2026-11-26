import bpy,bmesh,numpy as np
c=np.array([409.5,3.0,94.0])
o=bpy.data.objects['TMP_HoodShell_Wave'];me=o.data
V=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3)
me.calc_loop_triangles();T=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',T);T=T.reshape(-1,3)
k=np.linalg.norm(V[T].mean(1)-c,axis=1)<35
np.savez(r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/h5_reg.npz',V=V,T=T[k])
print(k.sum())
