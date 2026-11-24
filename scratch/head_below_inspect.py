import bpy,json,bmesh
x=bpy.data.objects['PlushDog']
print('FILE',bpy.data.filepath,'ACTIVE',bpy.context.active_object.name,'MODE',bpy.context.mode,'VERTS',len(x.data.vertices))
print('report',x.get('wrinkle_smoothing_report'))
if x.mode=='EDIT':
 bm=bmesh.from_edit_mesh(x.data);sel=[list(x.matrix_world@v.co) for v in bm.verts if v.select];print('SELECTED',len(sel),sel[:20])
