import bpy,numpy as np
B=r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/'
f=np.load(B+'faired.npz');Y=f['Y'];Tm=f['Tm']
d=np.load(B+'shell.npz');lens=d['lens'];flat=d['flat']
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend')
fx=bpy.data.objects['TMP_HoodShell_Fixed']
for nm in ('TMP_HoodShell_Wave',):
    o=bpy.data.objects.get(nm)
    if o: bpy.data.objects.remove(o)
me=bpy.data.meshes.new('TMP_HoodShell_Wave')
nl=len(flat)+3*len(Tm)
me.vertices.add(len(Y));me.vertices.foreach_set('co',Y.ravel())
me.loops.add(nl);me.loops.foreach_set('vertex_index',np.r_[flat,Tm.ravel()].astype(np.int32))
L=np.r_[lens,np.full(len(Tm),3)].astype(np.int32);S=np.r_[0,np.cumsum(L)[:-1]].astype(np.int32)
me.polygons.add(len(L));me.polygons.foreach_set('loop_start',S);me.polygons.foreach_set('loop_total',L)
me.update(calc_edges=True);me.validate(verbose=False)
o=bpy.data.objects.new('TMP_HoodShell_Wave',me)
fx.users_collection[0].objects.link(o)
w=bpy.data.objects.get('TMP_HoodWave')
if w: w.hide_set(True);w.hide_render=True
print('verts',len(me.vertices),'faces',len(me.polygons))
