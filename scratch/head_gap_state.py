import bpy, bmesh
print(bpy.context.mode,bpy.context.object)
for name in ['V5_PlushDog_Rebuild','_TMP_Hat_GreenCurve','_TMP_HatFS3','V5_HatRest']:
 o=bpy.data.objects.get(name)
 if o: print(name,len(o.data.vertices),o.hide_get(),tuple(o.location),o.data.is_editmode)
o=bpy.context.object
if o and o.mode=='EDIT':
 b=bmesh.from_edit_mesh(o.data)
 s=[v for v in b.verts if v.select]
 print('selected',len(s),[(v.index,tuple(o.matrix_world@v.co),len(v.link_faces)) for v in s[:10]])
