import bpy,bmesh,numpy as np
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
for k,nm in(("H","V5_Head"),("EL","_TMP_PREVIEW_EarL_Seated"),("ER","V5_PlushEarR"),("G","_TMP_Hat_GreenCurve"),("BR","V5_Brim"),("C","V5_HatCuff")):
    o=bpy.data.objects[nm]; m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); np.savez(f"ear/{k}.npz",c=co,t=t.reshape(-1,3))
    if k[0]=="E":
        b=bmesh.new(); b.from_mesh(m); print("[",nm,"faces",len(b.faces),"nonman",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(),1),"mods",[x.type for x in o.modifiers]); b.free()
print("[ ears/keys:",[(o.name,o.visible_get()) for o in bpy.data.objects if "Ear" in o.name or "Key" in o.name])
