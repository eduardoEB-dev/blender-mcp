"""Step 12c: shave V5_PlushEarR lip: everything behind the flat back plane (-.005) cut off. -- out.blend"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector,Matrix
o=bpy.data.objects["V5_PlushEarR"]; N=Vector((-.9749,-.00193,-.22264)).normalized(); off=o.matrix_world.translation
m=o.data; m.calc_loop_triangles(); d=[((m.vertices[t.vertices[0]].co+off).dot(N),t.area) for t in m.loop_triangles if t.normal.dot(N)>.99999]; D=sum(a*b for a,b in d)/sum(b for a,b in d); print("[ plane D",round(D,4),"area",round(sum(b for a,b in d),1))
bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); rot=N.to_track_quat("Z","Y").to_matrix().to_4x4(); c=Vector((515,0,228)); c+=N*(D-.005-c.dot(N)+5)
bm.transform(Matrix.Translation(c)@rot@Matrix.Diagonal((200,200,10,1))); cm=bpy.data.meshes.new("c"); bm.to_mesh(cm); bm.free(); co=bpy.data.objects.new("c",cm); bpy.context.scene.collection.objects.link(co)
o.hide_viewport=False; o.hide_set(False); md=o.modifiers.new("b","BOOLEAN"); md.object=co; md.operation="DIFFERENCE"; md.solver="MANIFOLD"; bpy.context.view_layer.update()
me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(md); b=bmesh.new(); b.from_mesh(m); v0=b.calc_volume(); b.free(); b=bmesh.new(); b.from_mesh(me)
p=np.array([(v.co+off).dot(N) for v in b.verts])-D; print("[ faces",len(m.polygons),"->",len(b.faces),"nm",sum(not e.is_manifold for e in b.edges),"proud max",p.max().round(4),"verts on plane",(p>-.006).sum(),"volume",round(v0,1),round(b.calc_volume(),1)); assert abs(v0-b.calc_volume())<60; b.free()
nm=m.name; o.data=me; bpy.data.meshes.remove(m); me.name=nm; bpy.data.objects.remove(co); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
