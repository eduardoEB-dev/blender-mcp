import bpy,numpy as np
for name in ['_EYE_POSE_Head']:
 o=bpy.data.objects[name];np.save('D:/Blender/blender-mcp/scratch/eye_pose_candidate_world.npy',[tuple(o.matrix_world@v.co) for v in o.data.vertices])
