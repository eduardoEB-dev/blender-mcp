import bpy,bmesh,numpy as np,json
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
head=bpy.data.objects['PlushDog'];print('FILE',bpy.data.filepath,'MODE',bpy.context.mode,'HEAD',len(head.data.vertices))
for name in ['EyeL_black','EyeR_black','EyeL_dome','EyeR_dome','PlushNose','GlueKey12','GlueKey13']:
 o=bpy.data.objects[name];print(name,'vertices',len(o.data.vertices),'translation',o.matrix_world.translation[:],'hidden',o.hide_get())
 if name not in ['GlueKey12','GlueKey13']:
  np.savez('G:/Blender/blender-mcp/scratch/'+name+'_approved_assembly.npz',co=np.array([v.co[:] for v in o.data.vertices]),parked_M=np.array(o.matrix_world),fitted_M=np.array(head.matrix_world))
print('head matrix',[list(r) for r in head.matrix_world]);print('already backed',bool(bpy.data.objects.get('head_PRE_GLUE_CLEARANCE_BACKUP')))
