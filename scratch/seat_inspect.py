import bpy,bmesh,json
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
print('ACTIVE',bpy.context.active_object.name,'MODE',bpy.context.mode)
for name in ['PlushDog','EyeL_dome','EyeR_dome','EyeL_black','EyeR_black','PlushNose']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data)
 print(name,len(bm.verts),'bad',sum(not e.is_manifold for e in bm.edges),'mods',[(m.name,m.type) for m in o.modifiers]);bm.free()
