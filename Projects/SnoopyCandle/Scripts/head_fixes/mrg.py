import bpy,sys
for n,f in(("V5_Head","fix/h3.blend"),("V5_Body","fix/b3.blend"),("V5_Brim","fix/br4.blend"),("_TMP_Hat_GreenCurve","fix/ht5.blend")):
    with bpy.data.libraries.load(bpy.path.abspath("//../"+f)) as (a,b): b.meshes=a.meshes
    o=bpy.data.objects[n]; old=o.data; nm=old.name; mats=list(old.materials); o.data=b.meshes[0]; old.name="_old"; o.data.name=nm; print("[",n,len(o.data.polygons),"mats",[m and m.name for m in o.data.materials],[m and m.name for m in mats])
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
