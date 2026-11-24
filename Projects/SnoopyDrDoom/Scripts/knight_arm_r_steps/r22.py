import time,numpy as np
SC='D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_r_circle'
exec(open(SC+'knight_arm_circle.py').read())
t0=time.time()
for n_ in ('_A','_B','_C','_D','_T','_W','_Cut'):
    x=bpy.data.objects.get(n_)
    if x: bpy.data.objects.remove(x,do_unlink=True)
print([(o.name,o.mode) for o in bpy.data.objects if o.mode!='OBJECT'])
lc=bpy.context.view_layer.layer_collection.children['Work'];lc.hide_viewport=False
S=bpy.data.objects['_S'];print(health(S),len(S.data.vertices))
cw,R,r=circle_frame();M=to_world_mat(cw,R)
z=np.load(SP+'/cut.npz');V=z['V'];F=z['F'].astype(int)
me=bpy.data.meshes.new('_Cut');n=len(F)
me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(n*3);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n)*3);me.update(calc_edges=True)
Cut=bpy.data.objects.new('_Cut',me);bpy.context.scene.collection.objects.link(Cut);link(Cut,'Work')
b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);print('vol',b.calc_volume(signed=True));b.to_mesh(me);b.free();me.update()
print('cut health',health(Cut),len(islands(Cut)))
isl=islands(Cut)
print([len(i) for i in isl[:8]])
if len(isl)>1:
    b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for ids in isl[1:] for i in ids],context='VERTS');b.to_mesh(me);b.free();me.update()
P=prism('_P',M,r,-2.0,0.0);bpy.context.view_layer.update()
bool_apply(Cut,P,'UNION');print('union',len(Cut.data.vertices),health(Cut),len(islands(Cut)))
B=copy_obj(S,'_B','Work');A=copy_obj(S,'_A','Work');bpy.context.view_layer.update()
bool_apply(B,Cut,'DIFFERENCE');bool_apply(A,Cut,'INTERSECT')
print(len(B.data.vertices),len(A.data.vertices),health(B),health(A),time.time()-t0)
for nm,o in (('B',B),('A',A)):
    isl=islands(o);print(nm,len(isl))
    for ids in isl[:10]:
        Q=np.array([list(o.data.vertices[i].co) for i in ids]);print(' ',len(ids),Q.min(0).round(1),Q.max(0).round(1))
    b=bmesh.new();b.from_mesh(o.data);print(' vol',round(b.calc_volume(signed=True)));b.free()
lc.hide_viewport=True
