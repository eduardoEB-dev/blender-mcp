import bpy,numpy as np
print('mode',bpy.context.mode)
for name in ['GlueKey12','GlueKey13','_FIT_CUT_EyeL','_FIT_CUT_EyeR','_FIT_CUT_Nose','_FIT_CUT_GlueKey12','_FIT_CUT_GlueKey13']:
 o=bpy.data.objects.get(name)
 if o:
  w=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);print(name,'center',w.mean(0).tolist(),'bounds',w.min(0).tolist(),w.max(0).tolist())
