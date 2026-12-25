"""Step 13 (3/3): load new points. mid.blend -- out.blend"""
import bpy,bmesh,sys,numpy as np
for n in("V5_PlushTail","V5_Body","V5_PlushFeet"):
    o=bpy.data.objects[n]; m=o.data; b=bmesh.new(); b.from_mesh(m); v0=b.calc_volume(); q=np.load(f"n_{n}.npz")["p"]-np.array(o.matrix_world.translation); b.verts.ensure_lookup_table(); assert len(q)==len(b.verts)
    for v,c in zip(b.verts,q): v.co=c
    b.normal_update(); print("[",n,"volume",round(v0,1),"->",round(b.calc_volume(),1),"nm",sum(not e.is_manifold for e in b.edges),"sharp folds",sum(e.calc_face_angle(0)>2.6 for e in b.edges)); b.to_mesh(m); b.free()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
