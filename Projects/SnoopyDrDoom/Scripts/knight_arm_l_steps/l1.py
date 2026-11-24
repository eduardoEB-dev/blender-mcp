import time,numpy as np,json
SC='D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_l_circle'
exec(open(SC+'knight_arm_circle.py').read())
t0=time.time()
print(bpy.data.filepath,[(o.name,o.mode) for o in bpy.data.objects if o.mode!='OBJECT'])
a_=bpy.context.active_object
if a_ and a_.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
for x in [o for o in bpy.data.objects if o.name.startswith('_')]: bpy.data.objects.remove(x,do_unlink=True)
lc=bpy.context.view_layer.layer_collection.children['Work'];lc.hide_viewport=False
ref=bpy.data.objects['Ref_DogKnight'];arm=bpy.data.objects['Arm_L'];s=ref.scale[0]
me=ref.data.copy();me.name='_S'
V=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',V);me.vertices.foreach_set('co',V*s);me.update()
S=bpy.data.objects.new('_S',me);bpy.context.scene.collection.objects.link(S);link(S,'Work')
AA=copy_obj(arm,'_AA','Work')
cw,R,r=circle_frame();M=to_world_mat(cw,R)
# fill key pockets on both, then join
ang=math.radians(105);dx,dy=-.5,-1.5;Rz=Matrix.Rotation(ang,4,'Z')
for i,sg in enumerate((-1,1)):
    Mk=M@Matrix.Translation((dx+sg*4.5*math.cos(ang),dy+sg*4.5*math.sin(ang),0))@Rz
    f1=box(f'_f{i}a',Mk,6.3,-4.0,0.0);f2=box(f'_f{i}b',Mk,6.3,0.0,4.0)
    bpy.context.view_layer.update()
    bool_apply(AA,f1,'UNION');bool_apply(S,f2,'UNION')
print(health(S),health(AA),len(islands(S)),len(islands(AA)))
bool_apply(S,AA,'UNION')
isl=islands(S);print('joined',len(S.data.vertices),health(S),[len(i) for i in isl][:8],time.time()-t0)
if len(isl)>1:
    b=bmesh.new();b.from_mesh(S.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for ids in isl[1:] for i in ids],context='VERTS');b.to_mesh(S.data);b.free();S.data.update()
b=bmesh.new();b.from_mesh(S.data);print('vol',round(b.calc_volume(signed=True)));b.free()
b=bmesh.new();b.from_mesh(ref.data);print('ref vol',round(b.calc_volume(signed=True)*s**3));b.free()
b=bmesh.new();b.from_mesh(arm.data);print('arm vol',round(b.calc_volume(signed=True)));b.free()
for n_ in ('_AA','_f0a','_f0b','_f1a','_f1b'): bpy.data.objects.remove(bpy.data.objects[n_],do_unlink=True)
m=S.data;Vv=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',Vv);Vv=Vv.reshape(-1,3)
m.calc_loop_triangles();F=np.zeros(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',F);F=F.reshape(-1,3)
np.savez(SP+'/s_l.npz',V=Vv,F=F)
lc.hide_viewport=True
