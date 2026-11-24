# EyeRimL/R curves -> meshes EyeRimL_m/R_m, minus PlushDog (exact boolean): lid line cuts the bead,
# PlushDog untouched. Curves kept hidden as source. Run after eye_rim.py.
import bpy, bmesh
dog=bpy.data.objects["PlushDog"]
dg=bpy.context.evaluated_depsgraph_get()
for n in ("EyeRimL","EyeRimR"):
    cu=bpy.data.objects[n]; mn=n+"_m"
    if mn in bpy.data.objects:
        old=bpy.data.objects[mn]; me_old=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(me_old)
    me=bpy.data.meshes.new_from_object(cu.evaluated_get(dg))
    ob=bpy.data.objects.new(mn,me); ob.matrix_world=cu.matrix_world.copy()
    bpy.context.scene.collection.objects.link(ob)
    # weld curve seams so the tube is closed before boolean
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.to_mesh(me); bm.free()
    md=ob.modifiers.new("cut","BOOLEAN"); md.operation='DIFFERENCE'; md.object=dog; md.solver='EXACT'; md.use_hole_tolerant=True
    dg=bpy.context.evaluated_depsgraph_get()
    newme=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); ob.data=newme; assert ob.data==newme
    bpy.data.meshes.remove(me)
    cu.hide_set(True); cu.hide_render=True
    bm=bmesh.new(); bm.from_mesh(newme)
    bad=sum(1 for e in bm.edges if not e.is_manifold)
    print(mn,"verts",len(newme.vertices),"nonmanifold edges",bad)
    bm.free()
