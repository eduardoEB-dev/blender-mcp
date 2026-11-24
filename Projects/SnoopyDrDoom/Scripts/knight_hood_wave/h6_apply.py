import bpy,bmesh
assert bpy.data.filepath.endswith('DoomSnoopy.blend')
fx=bpy.data.objects['TMP_HoodShell_Fixed'];wv=bpy.data.objects['TMP_HoodShell_Wave']
assert fx.mode=='OBJECT' and wv.mode=='OBJECT' and len(fx.data.vertices)==291296 and len(wv.data.vertices)==294956
print('wave matrix identity',wv.matrix_world.is_identity if hasattr(wv.matrix_world,'is_identity') else wv.matrix_world)
new=wv.data.copy();new.transform(fx.matrix_world.inverted()@wv.matrix_world)
new.materials.clear()
for m in fx.data.materials:new.materials.append(m)
old=fx.data
bk=bpy.data.objects.new('TMP_HoodShell_Fixed_preWave',old);fx.users_collection[0].objects.link(bk);bk.matrix_world=fx.matrix_world.copy();bk.hide_set(True);bk.hide_render=True
fx.data=new;assert fx.data==new and len(fx.data.vertices)==294956
old.name='TMP_HoodShell_Fixed_preWave';new.name='TMP_HoodShell_Fixed'
wv.hide_set(True)
bm=bmesh.new();bm.from_mesh(fx.data)
print('Fixed',len(bm.verts),'open',sum(e.is_boundary for e in bm.edges),'>2',sum(len(e.link_faces)>2 for e in bm.edges))
bm.free()
bpy.ops.wm.save_mainfile()
print('saved',bpy.data.filepath)
