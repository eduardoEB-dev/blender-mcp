# PlushDog -> reference = state before head rebuild (pre_head_rebuild backup); rebuilt mesh lives in PlushDog_Rebuild
import bpy, bmesh
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend') and bpy.context.mode=='OBJECT'
o=bpy.data.objects['PlushDog']; r=bpy.data.objects['PlushDog_Rebuild']
assert len(r.data.vertices)==len(o.data.vertices)==66163
bk=bpy.data.filepath.replace('.blend','_pre_head_rebuild.blend')
with bpy.data.libraries.load(bk) as (src,dst): dst.objects=['PlushDog']
ob=dst.objects[0]; src_me=ob.data
bm=bmesh.new(); bm.from_mesh(src_me); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.data.objects.remove(ob); assert src_me is not o.data; bpy.data.meshes.remove(src_me)
o.hide_set(True); r.hide_set(False)
print('ref',len(o.data.vertices),'rebuild',len(r.data.vertices),'colls',[c.name for c in r.users_collection])
