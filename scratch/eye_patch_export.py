import bpy,numpy as np
for name in ['PlushDog','head_PRE_GLUE_CLEARANCE_BACKUP']:
 o=bpy.data.objects[name];M=bpy.data.objects['PlushDog'].matrix_world;w=np.array([tuple(M@v.co) for v in o.data.vertices]);o.data.calc_loop_triangles();f=np.array([tuple(t.vertices) for t in o.data.loop_triangles]);np.savez('D:/Blender/blender-mcp/scratch/eye_patch_'+name+'.npz',w=w,f=f)
