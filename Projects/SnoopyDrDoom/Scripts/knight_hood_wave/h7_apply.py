import bpy,bmesh
from mathutils import Matrix
assert bpy.data.filepath.endswith('DoomSnoopy.blend')
fx=bpy.data.objects['TMP_HoodShell_Fixed'];bk=bpy.data.objects['TMP_HoodShell_Fixed_preWave'];wv=bpy.data.objects['TMP_HoodShell_Wave'];og=bpy.data.objects['Original_DogKnight']
assert all(o.mode=='OBJECT' for o in (fx,bk,wv,og))
# 1 undo Fixed
cur=fx.data;old=bk.data;assert len(old.vertices)==291296
bpy.data.objects.remove(bk);fx.data=old;assert fx.data==old
bpy.data.meshes.remove(cur);old.name='TMP_HoodShell_Fixed';wv.hide_set(False)
print('Fixed restored',len(fx.data.vertices))
# 2 apply to Original
assert len(og.data.vertices)==196422 and len(wv.data.vertices)==294956
new=wv.data.copy();new.transform(og.matrix_world.inverted()@Matrix.Translation((-200,0,0))@wv.matrix_world)
new.materials.clear()
for m in og.data.materials:new.materials.append(m)
oo=og.data
b2=bpy.data.objects.new('Original_DogKnight_preHood',oo);og.users_collection[0].objects.link(b2);b2.matrix_world=og.matrix_world.copy();b2.hide_set(True);b2.hide_render=True
og.data=new;assert og.data==new
oo.name='Original_DogKnight_preHood';new.name='Original_DogKnight'
bm=bmesh.new();bm.from_mesh(og.data)
print('Original',len(bm.verts),'open',sum(e.is_boundary for e in bm.edges),'>2',sum(len(e.link_faces)>2 for e in bm.edges));bm.free()
bpy.ops.wm.save_mainfile();print('saved')
