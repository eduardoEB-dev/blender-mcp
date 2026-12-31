import bpy,bmesh,numpy as np
print("[",[(o.name,o.type,o.hide_viewport,o.hide_get()) for o in bpy.data.objects])
P=dict(Head="V5_Head",EarL="_TMP_PREVIEW_EarL_Seated",EarR="V5_PlushEarR",Hat="_TMP_Hat_GreenCurve",Brim="V5_Brim",Cuff="V5_HatCuff",K14="V5_GlueKey14",K15="V5_GlueKey15")
for k,n in P.items():
    o=bpy.data.objects[n]; b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); bmesh.ops.triangulate(b,faces=b.faces[:]); b.verts.index_update()
    v=np.array([x.co[:] for x in b.verts]); t=np.array([[x.index for x in f.verts] for f in b.faces]); np.savez(f"raw/{k}.npz",v=v,t=t)
    print("[",k,v.min(0).round(2),v.max(0).round(2),len(t),"nm",sum(not e.is_manifold for e in b.edges),"mods",[m.name for m in o.modifiers],flush=True)
