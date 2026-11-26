import time,numpy as np
SC='G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_r_circle'
exec(open(SC+'knight_arm_circle.py').read())
t0=time.time()
print(bpy.data.filepath,[(o.name,o.mode) for o in bpy.data.objects if o.mode!='OBJECT'])
a_=bpy.context.active_object
if a_ and a_.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
lc=bpy.context.view_layer.layer_collection.children['Work'];lc.hide_viewport=False
A=bpy.data.objects['_A'];B=bpy.data.objects['_B'];Cut=bpy.data.objects['_Cut']
kw=bpy.data.objects['Knight_Work'];ref=bpy.data.objects['Ref_DogKnight']
cw,R,r=circle_frame();M=to_world_mat(cw,R);nv=Vector(R[2])
POCK,KW,OFF=4.0,3.7,3.5
ang=math.radians(135);kc=[(s_*OFF*math.cos(ang),s_*OFF*math.sin(ang)) for s_ in (-1,1)]
Rz=Matrix.Rotation(ang,4,'Z')
cb=[]
for i,(kx,ky) in enumerate(kc):
    Mk=M@Matrix.Translation((kx,ky,0))@Rz
    ca=box(f'_ca{i}',Mk,POCK,-DEPTH,0.5);c2=box(f'_cb{i}',Mk,POCK,-0.5,DEPTH);cb.append(c2)
    bpy.context.view_layer.update()
    bool_apply(A,ca,'DIFFERENCE');bool_apply(B,c2,'DIFFERENCE')
print('pockets',health(A),health(B),len(A.data.vertices),len(B.data.vertices),[len(i) for i in islands(A)][:4],[len(i) for i in islands(B)][:4])
K=copy_obj(kw,'_K','Work');bpy.context.view_layer.update()
m=K.modifiers.new('b','BOOLEAN');m.operation='DIFFERENCE';m.object=Cut;m.solver='EXACT'
bpy.context.view_layer.objects.active=K;bpy.ops.object.modifier_apply(modifier=m.name)
print('knight',len(kw.data.vertices),'->',len(K.data.vertices),health(K),time.time()-t0)
isl=islands(K);print(len(isl))
for ids in isl[:8]:
    P=np.array([list(K.data.vertices[i].co) for i in ids])*K.scale[0];print(' ',len(ids),P.min(0).round(1),P.max(0).round(1))

drop=[]
for ids in isl[1:]:
    P=np.array([list(K.data.vertices[i].co) for i in ids])*K.scale[0]
    if P[:,0].max()<-13 and P[:,2].max()<78 and P[:,2].min()>28: drop+=ids
if drop:
    x=extract(K,drop,'_dr');bpy.data.objects.remove(x,do_unlink=True)
for c2 in cb:
    bpy.context.view_layer.update()
    m=K.modifiers.new('b','BOOLEAN');m.operation='DIFFERENCE';m.object=c2;m.solver='EXACT'
    bpy.context.view_layer.objects.active=K;bpy.ops.object.modifier_apply(modifier=m.name)
print('knight final',len(K.data.vertices),health(K),[len(i) for i in islands(K)][:6],time.time()-t0)
kw.data=K.data;kw.data.name='Knight_Work'
A.name=A.data.name='Arm_R';link(A,'Parts','silver')
s=ref.scale[0]
V=np.zeros(len(B.data.vertices)*3);B.data.vertices.foreach_get('co',V);B.data.vertices.foreach_set('co',V/s);B.data.update()
ref.data=B.data;ref.data.name='Ref_DogKnight'
for i,(kx,ky) in enumerate(kc):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*KW,v.co.y*KW,v.co.z*KEY_L))
    g=mesh_obj(f'GlueKey_Arm_R{i+1}',bm,'Parts','silver');g.matrix_world=M@Matrix.Translation((kx,ky,0))@Rz
bpy.context.view_layer.update()
print(health(ref),health(A),bbox(A),[round(x,1) for x in A.dimensions],ref.hide_get(),kw.hide_get())
for i in (1,2):
    k=bpy.data.objects[f'GlueKey_Arm_R{i}'];cc=k.matrix_world.translation
    h1=A.ray_cast(cc+nv*5,-nv);hb=ref.ray_cast(Vector(cc-nv*5)/s,nv)
    print(i,[round(x,2) for x in cc],[round(x,1) for x in k.dimensions],'arm',round((h1[1]-cc).length,2),'body',round((Vector(hb[1])*s-cc).length,2))
for x in [o for o in bpy.data.objects if o.name.startswith('_') and o is not A]: bpy.data.objects.remove(x,do_unlink=True)
lc.hide_viewport=True
for mm in list(bpy.data.meshes):
    if mm.users==0: bpy.data.meshes.remove(mm)
print([o.name for o in bpy.data.objects if o.name.startswith('_')],[c.name for c in A.users_collection])
sc=bpy.context.scene;k1=bpy.data.objects['GlueKey_Arm_R1'];k2=bpy.data.objects['GlueKey_Arm_R2']
ps=[A,k1,k2];M0={o:o.matrix_world.copy() for o in ps}
col0=tuple(kw.color);kw.color=COL['green']
PREVIEW_NAME='armr3';PREVIEW_TARGET=(-30,10,60);PREVIEW_DIST=300;PREVIEW_ORTHO=100;PREVIEW_VIEWS={};PREVIEW_ONLY='Knight_Work'
exec(open(SC+'preview.py').read())
others=[bpy.data.objects[n_] for n_ in ('Arm_L','GlueKey_Arm_L1','GlueKey_Arm_L2','Leg_R','Leg_L','GlueKey_Leg_R1','GlueKey_Leg_R2','GlueKey_Leg_L1','GlueKey_Leg_L2')]
for ob in bpy.data.objects:
    if ob.type=='MESH': ob.hide_render= ob!=kw and ob not in ps
def shot(nm,az,el,tgt=(-30,10,60),ortho=100):
    cam.data.ortho_scale=ortho;a2,e2=math.radians(az),math.radians(el);t=Vector(tgt)
    cam.location=t+300*Vector((math.sin(a2)*math.cos(e2),-math.cos(a2)*math.cos(e2),math.sin(e2)))
    cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(OUT,f"armr3_{nm}.png");bpy.ops.render.render(write_still=True)
for o,dz in zip(ps,(-20,-8,-8)): o.matrix_world=Matrix.Translation(nv*dz)@M0[o]
shot('exp',-20,-25)
for o in ps: o.matrix_world=M0[o]
for ob in others: ob.hide_render=False
k1.hide_render=k2.hide_render=True
shot('all',0,0,(0,10,80),190)
kw.color=col0
for ob in bpy.data.objects:
    if ob.type=='MESH': ob.hide_render=False
bpy.ops.wm.save_mainfile();print('saved')
