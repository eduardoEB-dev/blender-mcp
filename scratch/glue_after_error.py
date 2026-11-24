import bpy,json
head=bpy.data.objects['PlushDog'];print('head',len(head.data.vertices),'backup',len(bpy.data.objects['head_PRE_GLUE_CLEARANCE_BACKUP'].data.vertices))
print('candidate',bpy.data.objects.get('_head_clearance_candidate'))
for name in ['_FIT_CUT_EyeL','_FIT_CUT_EyeR','_FIT_CUT_Nose','_FIT_CUT_GlueKey12','_FIT_CUT_GlueKey13','EyeL_black','PlushNose']:
 o=bpy.data.objects.get(name);print(name,len(o.data.vertices) if o else None,'hidden',o.hide_get() if o else None,'translation',list(o.matrix_world.translation) if o else None)
