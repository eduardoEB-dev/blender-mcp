import bpy,sys,numpy as np
W,dst=sys.argv[-2:]
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
with bpy.data.libraries.load(W+"/tongue_parts.blend") as (a,b): b.objects=["LongTongue","TongueCut"]
L,C=b.objects; T=bpy.data.objects["V5_PlushTongue"]; mats=[m for m in T.data.materials]; loc=np.array(T.location); assert tuple(T.rotation_euler)==(0,0,0) and tuple(T.scale)==(1,1,1)
for o in(L,C):
    me=o.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=(co.reshape(-1,3)-loc).ravel(); me.vertices.foreach_set('co',co); me.materials.clear(); [me.materials.append(m) for m in mats]; me.update()
T.data=C.data; assert T.data==C.data; T.data.name="V5_PlushTongue"; bpy.data.objects.remove(C); T.hide_viewport=False; T.hide_set(False)
L.name="_TMP_V5_PlushTongue_Long"; L.location=T.location; T.users_collection[0].objects.link(L); L.hide_set(True); L.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=dst,check_existing=False,compress=False); print("[ saved",len(T.data.polygons),T.location[:])
