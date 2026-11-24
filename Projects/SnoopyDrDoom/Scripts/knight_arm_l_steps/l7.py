import time,numpy as np,json
SC='D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_l_circle'
exec(open(SC+'knight_arm_circle.py').read())
t0=time.time()
print(bpy.data.filepath,[(o.name,o.mode) for o in bpy.data.objects if o.mode!='OBJECT'])
a_=bpy.context.active_object
if a_ and a_.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
lc=bpy.context.view_layer.layer_collection.children['Work'];lc.hide_viewport=False
A=bpy.data.objects['_A'];B=bpy.data.objects['_B'];T=bpy.data.objects['_T']
kw=bpy.data.objects['Knight_Work'];ref=bpy.data.objects['Ref_DogKnight']
cw,R,r=circle_frame();M=to_world_mat(cw,R)
P2=np.array(json.load(open(SCRIPTS+'knight_cut_picks.json'))['arm_l_seam']);c2=P2.mean(0);n2=np.linalg.svd(P2-c2)[2][2];n2=n2 if n2@(-c2*[1,1,0])>0 else -n2
pa=np.load(SP+'/pa.npy');x0=pa[0]+1;y0=pa[1]-1;ang=math.radians(150);POCK,KW,OFF=4.0,3.7,3.5
dirw=R.T@np.array([math.cos(ang),math.sin(ang),0]);xk=dirw-n2*(dirw@n2);xk/=np.linalg.norm(xk);yk=np.cross(n2,xk)
Rk=Matrix(np.stack([xk,yk,n2]).T.tolist()).to_4x4()
kc=[M@Vector((x0+s_*OFF*math.cos(ang),y0+s_*OFF*math.sin(ang),0)) for s_ in (-1,1)]
# knight first: restore cape from final body, then socket
oldp=prism('_op',M,r+.15,-30.0,0.05)
W=copy_obj(B,'_Wc','Work');bpy.context.view_layer.update();bool_apply(W,oldp,'INTERSECT')
print('wedge',len(W.data.vertices),health(W),[len(i) for i in islands(W)][:5])
K=copy_obj(kw,'_K','Work');bpy.context.view_layer.update()
for ob,op in ((W,'UNION'),(T,'DIFFERENCE')):
    m=K.modifiers.new('b','BOOLEAN');m.operation=op;m.object=ob;m.solver='EXACT'
    bpy.context.view_layer.objects.active=K;bpy.ops.object.modifier_apply(modifier=m.name)
    print('knight',op,len(K.data.vertices),health(K),[len(i) for i in islands(K)][:5],time.time()-t0)
cb=[]
for i,pw in enumerate(kc):
    Mk=Matrix.Translation(pw)@Rk
    ca=box(f'_ca{i}',Mk,POCK,-DEPTH,2.0);c3=box(f'_cb{i}',Mk,POCK,-2.0,DEPTH);cb.append(c3)
    bpy.context.view_layer.update()
    bool_apply(A,ca,'DIFFERENCE');bool_apply(B,c3,'DIFFERENCE')
    m=K.modifiers.new('b','BOOLEAN');m.operation='DIFFERENCE';m.object=c3;m.solver='EXACT'
    bpy.context.view_layer.objects.active=K;bpy.ops.object.modifier_apply(modifier=m.name)
print('pockets',health(A),health(B),[len(i) for i in islands(A)][:4],[len(i) for i in islands(B)][:4],health(K))
kw.data=K.data;kw.data.name='Knight_Work'
for n_ in ('Arm_L','GlueKey_Arm_L1','GlueKey_Arm_L2'):
    x=bpy.data.objects.get(n_)
    if x: bpy.data.objects.remove(x,do_unlink=True)
A.name=A.data.name='Arm_L';link(A,'Parts','silver')
s=ref.scale[0]
V=np.zeros(len(B.data.vertices)*3);B.data.vertices.foreach_get('co',V);B.data.vertices.foreach_set('co',V/s);B.data.update()
ref.data=B.data;ref.data.name='Ref_DogKnight'
for i,pw in enumerate(kc):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*KW,v.co.y*KW,v.co.z*KEY_L))
    g=mesh_obj(f'GlueKey_Arm_L{i+1}',bm,'Parts','silver');g.matrix_world=Matrix.Translation(pw)@Rk
bpy.context.view_layer.update()
nv=Vector(n2)
print(health(ref),health(A),bbox(A),[round(x,1) for x in A.dimensions],ref.hide_get())
for i in (1,2):
    k=bpy.data.objects[f'GlueKey_Arm_L{i}'];cc=k.matrix_world.translation
    h1=A.ray_cast(cc+nv*2,-nv);hb=ref.ray_cast(Vector(cc-nv*2)/s,nv)
    print(i,[round(x,2) for x in cc],[round(x,1) for x in k.dimensions],'arm',round((h1[1]-cc).length,2),'body',round((Vector(hb[1])*s-cc).length,2))
for x in [o for o in bpy.data.objects if o.name.startswith('_') and o is not A]: bpy.data.objects.remove(x,do_unlink=True)
lc.hide_viewport=True
for mm in list(bpy.data.meshes):
    if mm.users==0: bpy.data.meshes.remove(mm)
sc=bpy.context.scene;k1=bpy.data.objects['GlueKey_Arm_L1'];k2=bpy.data.objects['GlueKey_Arm_L2']
ps=[A,k1,k2];M0={o:o.matrix_world.copy() for o in ps}
col0=tuple(kw.color);kw.color=COL['green']
PREVIEW_NAME='al3';PREVIEW_TARGET=(30,-8,85);PREVIEW_DIST=300;PREVIEW_ORTHO=110;PREVIEW_VIEWS={};PREVIEW_ONLY='Knight_Work'
exec(open(SC+'preview.py').read())
for ob in bpy.data.objects:
    if ob.type=='MESH': ob.hide_render= ob!=kw and ob not in ps
def shot(nm,az,el,tgt=(30,-8,85),ortho=110):
    cam.data.ortho_scale=ortho;a2,e2=math.radians(az),math.radians(el);t=Vector(tgt)
    cam.location=t+300*Vector((math.sin(a2)*math.cos(e2),-math.cos(a2)*math.cos(e2),math.sin(e2)))
    cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(OUT,f"al3_{nm}.png");bpy.ops.render.render(write_still=True)
for o,dz in zip(ps,(-26,-11,-11)): o.matrix_world=Matrix.Translation(nv*dz)@M0[o]
shot('exp',50,10)
for o in ps: o.matrix_world=M0[o]
k1.hide_render=k2.hide_render=True
shot('asm_fr',15,5);shot('asm_top',60,45)
kw.color=col0
for ob in bpy.data.objects:
    if ob.type=='MESH': ob.hide_render=False
print([o.name for o in bpy.data.objects if o.name.startswith('_')])
bpy.ops.wm.save_mainfile();print('saved',time.time()-t0)
