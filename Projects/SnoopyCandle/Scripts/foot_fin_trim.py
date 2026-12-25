# Trim ragged fin left on PlushDog between feet (x~241-247, z 7.4-25) after foot_chubbybeagle_cut.py.
# Ref body (ChubbyBeagle 3MF id 4) has nothing below ZR -> body -= box z<ZR over crotch region. Fin volume reported, dropped.
import bpy, bmesh, numpy as np
ZR=24.357  # ref body (id 4) zmin, world
D=bpy.data.objects['PlushDog']; M=D.matrix_world; sc=bpy.context.scene.collection; s3=M.to_scale()[0]**3
def vol(o):
    bm=bmesh.new(); bm.from_mesh(o.data); b=sum(not e.is_manifold for e in bm.edges); v=abs(bm.calc_volume())*s3; bm.free(); return round(v,1),b
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_cube_add(size=1,location=(244.4,-27,ZR-50)); box=bpy.context.object; box.scale=(40,60,100)
bpy.context.view_layer.update()
fin=bpy.data.objects.new('_fin',D.data.copy()); sc.objects.link(fin); fin.matrix_world=M
def b(o,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=box; m.operation=op; m.solver='MANIFOLD'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
b(fin,'INTERSECT'); print('fin vol,bad',vol(fin))
print('dog before',vol(D)); b(D,'DIFFERENCE'); print('dog after',vol(D),'v',len(D.data.vertices))
for o in (fin,box): me=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(me)
v=np.array([M@x.co for x in D.data.vertices]); print('dog zmin',v[:,2].min().round(2))
bpy.ops.wm.save_mainfile(); print('saved')
