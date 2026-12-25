import bpy, numpy as np
P=np.array(eval(bpy.context.window_manager.clipboard)); P[:,1]+=150   # preview -150 Y -> seated
np.save("G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/chubbybeagle_arm_work/armL_top_picks.npy",P)
print(len(P),P.min(0).round(1),P.max(0).round(1))
c=P.mean(0); u,s,vt=np.linalg.svd(P-c); print('centroid',c.round(1),'sv',s.round(1),'normal',vt[2].round(3),'resid max',np.abs((P-c)@vt[2]).max().round(2))
a=bpy.data.objects['PlushArmL']; v=np.array([a.matrix_world@x.co for x in a.data.vertices]); print('armL bbox',v.min(0).round(1),v.max(0).round(1))
a=bpy.data.objects['PlushArmR']; v=np.array([a.matrix_world@x.co for x in a.data.vertices]); print('armR bbox',v.min(0).round(1),v.max(0).round(1))
