import bpy,numpy as np
me=bpy.data.objects['PlushDog'].data;me.calc_loop_triangles();np.save('G:/Blender/blender-mcp/scratch/eye_patch_poly_map.npy',[t.polygon_index for t in me.loop_triangles])
