import bpy
o=bpy.data.objects["V5_Hat_Rebuild"]
f=bpy.data.objects.get("V5_Hat_Rebuild_FULLRES")
if f: m=f.data; bpy.data.objects.remove(f); bpy.data.meshes.remove(m) if m.users==0 else None
f=bpy.data.objects.new("V5_Hat_Rebuild_FULLRES",o.data.copy()); f.matrix_world=o.matrix_world
for c in o.users_collection: c.objects.link(f)
f.hide_set(True); f.hide_render=True
d=o.modifiers.new("d","DECIMATE"); d.ratio=0.08
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.remove(d)
old=o.data; o.data=me; assert o.data==me; bpy.data.meshes.remove(old); me.name="V5_Hat_Rebuild"
print("decimated",len(me.vertices))
